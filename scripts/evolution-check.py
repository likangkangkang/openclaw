#!/usr/bin/env python3
"""
进化机制验证脚本
每两周自动运行，检查实验效果并生成报告
用法：
  python3 evolution-check.py                  # 两周深度复盘（默认）
  python3 evolution-check.py --mode daily     # 轻量级每日进化迭代
"""

import json
import re
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from collections import Counter

WORKSPACE = Path.home() / ".openclaw/workspace"
TASK_LOG = WORKSPACE / "agent-results/task-log.jsonl"
EXPERIMENTS_FILE = WORKSPACE / "evolution/experiments.md"
RESULTS_FILE = WORKSPACE / "evolution/results.md"
CACHE_DIR = WORKSPACE / "evolution/cache"


# ─── 共用工具 ────────────────────────────────────────────────────────────────

def load_task_log(days=7):
    """加载最近 N 天的任务记录"""
    if not TASK_LOG.exists():
        return []
    cutoff = datetime.now() - timedelta(days=days)
    records = []
    with open(TASK_LOG) as f:
        for line in f:
            try:
                r = json.loads(line.strip())
                ts = datetime.fromisoformat(r.get("ts", ""))
                if ts >= cutoff:
                    records.append(r)
            except Exception:
                continue
    return records


def calc_stats(records):
    """计算关键指标"""
    if not records:
        return {"total": 0, "ok": 0, "rework": 0, "fail": 0, "rework_rate": 0}
    total = len(records)
    ok = sum(1 for r in records if r.get("result") == "ok")
    rework = sum(1 for r in records if r.get("result") == "rework")
    fail = sum(1 for r in records if r.get("result") == "fail")
    rework_rate = round((rework + fail) / total * 100, 1) if total > 0 else 0
    return {"total": total, "ok": ok, "rework": rework, "fail": fail, "rework_rate": rework_rate}


# ─── 两周深度复盘 ─────────────────────────────────────────────────────────────

def generate_report():
    """生成深度复盘报告（7天窗口）"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    records_7d = load_task_log(days=7)
    records_30d = load_task_log(days=30)

    stats_7d = calc_stats(records_7d)
    stats_30d = calc_stats(records_30d)

    by_type = {}
    for r in records_7d:
        t = r.get("task_type", "other")
        by_type.setdefault(t, []).append(r)

    type_stats = {t: calc_stats(recs) for t, recs in by_type.items()}

    report = f"""
## 验证报告 - {now}

### 近 7 天整体指标
- 总任务数：{stats_7d['total']}
- 成功：{stats_7d['ok']} | 返工：{stats_7d['rework']} | 失败：{stats_7d['fail']}
- **返工率：{stats_7d['rework_rate']}%**（目标：< 15%）

### 近 30 天对比
- 返工率：{stats_30d['rework_rate']}%

### 按任务类型分布（近 7 天）
"""
    for t, s in type_stats.items():
        report += f"- {t}：{s['total']} 个，返工率 {s['rework_rate']}%\n"

    report += f"""
### 实验状态评估
- E001（反惰性验证）：{'需要更多数据' if stats_7d['total'] < 5 else '数据充足，请人工判断'}
- E002（反直觉约束）：{'需要更多数据' if stats_7d['total'] < 5 else '数据充足，请人工判断'}
- E003（记忆存储边界）：需人工抽查 MEMORY.md 新增条目质量

### 建议
{'⚠️ 数据量不足（< 5 条），建议继续收集' if stats_7d['total'] < 5 else '✅ 数据量充足，可进行实验评估'}
"""
    return report


# ─── 每日轻量进化迭代 ─────────────────────────────────────────────────────────

def load_today_tasks(date_str):
    """加载今日任务记录"""
    if not TASK_LOG.exists():
        return []
    entries = []
    with open(TASK_LOG) as f:
        for line in f:
            try:
                r = json.loads(line.strip())
                if r.get("date") == date_str:
                    entries.append(r)
            except Exception:
                continue
    return entries


def find_existing_experiment(experiments_text, keyword):
    """检查 experiments.md 中是否已有包含 keyword 的实验，返回行号"""
    for i, line in enumerate(experiments_text.splitlines()):
        if keyword in line and line.startswith("### "):
            return i
    return -1


def daily_evolution():
    """轻量级每日进化迭代（< 30 秒）"""
    today = datetime.now().strftime("%Y-%m-%d")
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    # 1. 读取今日任务数据
    entries = load_today_tasks(today)

    # 3. 分析问题维度
    total = len(entries)
    rework_entries = [e for e in entries if e.get("result") in ("rework", "fail")]

    rework_by_type = Counter(e.get("task_type", "other") for e in rework_entries)
    rework_by_agent = Counter(e.get("agent", "unknown") for e in rework_entries)
    root_causes = [e["root_cause"] for e in rework_entries if e.get("root_cause")]
    cause_counter = Counter(root_causes)

    # 4. 生成根因假设
    type_labels = {
        "content": "内容创作", "info": "信息收集", "dev": "开发",
        "ppt": "演示文稿", "ops": "运维", "other": "其他"
    }
    hypotheses = []

    for ttype, cnt in rework_by_type.most_common():
        if cnt >= 1:
            label = type_labels.get(ttype, ttype)
            hypotheses.append({
                "keyword": f"{label}类任务返工",
                "hypothesis": f"{label}类任务今日返工 {cnt} 次，根因可能是任务拆分粒度过大或验收标准不明确",
                "intervention": f"对 {ttype} 类任务强制要求开始前确认验收标准，单次粒度 ≤ 10 分钟"
            })

    for cause, cnt in cause_counter.most_common():
        if cnt >= 1:
            hypotheses.append({
                "keyword": f"root_cause:{cause}",
                "hypothesis": f"「{cause}」今日出现 {cnt} 次，可能是系统性问题而非偶发",
                "intervention": f"在对应 agent 的 TASK.md 中增加针对「{cause}」的前置检查步骤"
            })

    for agent, cnt in rework_by_agent.most_common():
        if cnt >= 2:
            hypotheses.append({
                "keyword": f"agent:{agent}频繁返工",
                "hypothesis": f"{agent} 今日返工 {cnt} 次，可能是该 agent 的 TASK.md 规范不足或任务描述模板有缺陷",
                "intervention": f"审查 {agent} 的 TASK.md，补充常见失败场景的处理规范"
            })

    # 写入 experiments.md
    new_experiments = []
    updated_experiments = []

    if hypotheses:
        experiments_text = EXPERIMENTS_FILE.read_text(encoding="utf-8") if EXPERIMENTS_FILE.exists() else "# 实验记录\n\n## 进行中的实验\n\n## 已完成实验\n\n（暂无）\n"
        exp_lines = experiments_text.splitlines()

        # 找"已完成实验"前的插入点
        insert_before = next(
            (i for i, l in enumerate(exp_lines) if l.startswith("## 已完成实验")),
            -1
        )

        for h in hypotheses:
            existing_idx = find_existing_experiment("\n".join(exp_lines), h["keyword"])
            if existing_idx >= 0:
                # 已有实验 → 在该块末尾追加进展
                updated_experiments.append(h["keyword"])
                progress_note = f"- **{today} 进展：** {h['hypothesis']}"
                block_end = existing_idx + 1
                while block_end < len(exp_lines):
                    if exp_lines[block_end].startswith("###") or exp_lines[block_end].startswith("## "):
                        break
                    block_end += 1
                exp_lines.insert(block_end, progress_note)
                if insert_before > existing_idx:
                    insert_before += 1
            else:
                # 新实验
                exp_id = f"E{today.replace('-', '')}-{len(new_experiments)+1:02d}"
                verify_date = (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")
                new_block = (
                    f"\n### {exp_id} - {h['keyword']}\n"
                    f"- **假设：** {h['hypothesis']}\n"
                    f"- **干预：** {h['intervention']}\n"
                    f"- **开始：** {today}\n"
                    f"- **验证时间：** {verify_date}\n"
                    f"- **预期结果：** 相关返工率降低 ≥ 30%\n"
                    f"- **来源：** daily-evolution 自动生成"
                )
                new_experiments.append(exp_id)
                if insert_before >= 0:
                    exp_lines.insert(insert_before, new_block)
                    insert_before += new_block.count("\n") + 1
                else:
                    exp_lines.append(new_block)

        EXPERIMENTS_FILE.write_text("\n".join(exp_lines), encoding="utf-8")

    # 5. 检查活跃实验是否到期可结论
    entries_14d = load_task_log(days=14)
    ready_to_verify = []

    if EXPERIMENTS_FILE.exists():
        experiments_text = EXPERIMENTS_FILE.read_text(encoding="utf-8")
        active_exp_pattern = re.compile(r"### (E[\w-]+) - ")
        verify_pattern = re.compile(r"- \*\*验证时间：\*\* (\d{4}-\d{2}-\d{2})(?!\（)")

        for block in re.split(r"(?=### E)", experiments_text):
            m_id = active_exp_pattern.search(block)
            m_verify = verify_pattern.search(block)
            if m_id and m_verify:
                exp_id = m_id.group(1)
                verify_date = m_verify.group(1)
                if verify_date <= today and len(entries_14d) >= 5:
                    ready_to_verify.append(exp_id)
                    experiments_text = experiments_text.replace(
                        f"- **验证时间：** {verify_date}",
                        f"- **验证时间：** {verify_date}（⏰ 待验证）",
                        1
                    )

        if ready_to_verify:
            EXPERIMENTS_FILE.write_text(experiments_text, encoding="utf-8")

    # 6. 输出简短报告（< 100 字）
    parts = []
    if total == 0:
        parts.append("今日无任务记录")
    else:
        rework_rate = len(rework_entries) * 100 // total
        parts.append(f"今日 {total} 任务，返工率 {rework_rate}%")
    if new_experiments:
        parts.append(f"新增实验 {','.join(new_experiments)}")
    if updated_experiments:
        parts.append(f"更新实验 {len(updated_experiments)} 个")
    if ready_to_verify:
        parts.append(f"{','.join(ready_to_verify)} 已到期待验证")
    if not new_experiments and not updated_experiments and not ready_to_verify:
        parts.append("无新实验")

    report = "【daily-evolution】" + "；".join(parts)
    print(report)
    return report


# ─── 入口 ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["daily"], default=None,
                        help="运行模式：daily=每日轻量迭代")
    args = parser.parse_args()

    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    if args.mode == "daily":
        daily_evolution()
        return

    # 默认：两周深度复盘
    report = generate_report()
    print(report)

    timestamp = datetime.now().strftime("%Y-%m-%d")
    with open(RESULTS_FILE, "a") as f:
        f.write(f"\n---\n{report}\n")

    cache_file = CACHE_DIR / f"check-{timestamp}.txt"
    with open(cache_file, "w") as f:
        f.write(report)

    print(f"\n✅ 报告已写入 evolution/results.md 和 {cache_file}")


if __name__ == "__main__":
    main()
