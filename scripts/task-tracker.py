#!/usr/bin/env python3
"""
任务结果追踪器
用法：
  python3 task-tracker.py log --agent xiaoye-ppt --task "设备贴码流程v20" --result ok --note "封面样式修复"
  python3 task-tracker.py log --agent developer --task "升级追踪器" --result ok --task-type dev --owner subagent --duration-min 10
  python3 task-tracker.py list [--date 2026-03-24] [--agent xiaoye-ppt]
  python3 task-tracker.py stats [--days 7]
  python3 task-tracker.py daily_review [--date 2026-04-04]
  python3 task-tracker.py weekly_review [--weeks 1]
"""

import sys
import json
import argparse
from pathlib import Path
from datetime import datetime, timedelta
from collections import Counter

LOG_FILE = Path.home() / ".openclaw/workspace/agent-results/task-log.jsonl"

TASK_TYPE_LABELS = {
    "content": "内容创作",
    "info": "信息收集",
    "dev": "开发",
    "ppt": "演示文稿",
    "ops": "运维",
    "other": "其他",
}

ROOT_CAUSE_SUGGESTIONS = {
    "需求不清": "在任务开始前与康康对齐需求，确认验收标准",
    "工具失败": "增加工具调用的错误处理和重试逻辑",
    "上下文丢失": "任务开始时先读取相关 TASK.md 和历史记录",
    "格式错误": "输出前做格式校验，参考已有成功案例",
    "权限问题": "提前检查所需权限，遇到 403/401 立即上报",
    "超时": "拆分大任务为更小粒度，单次 ≤ 10 分钟",
    "重复返工": "记录返工原因，下次任务前检查是否有相同风险",
}


def log_task(agent, task, result, note="", score=None, skill_used=None,
             task_type="other", owner="subagent", duration_min=None,
             user_feedback="none", root_cause=None):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "ts": datetime.now().isoformat(),
        "date": datetime.now().strftime("%Y-%m-%d"),
        "agent": agent,
        "task": task,
        "result": result,        # ok | rework | fail
        "score": score,          # 1-5, optional
        "skill_used": skill_used,
        "note": note,
        # 新增字段
        "task_type": task_type,       # content / info / dev / ppt / ops / other
        "owner": owner,               # kk / subagent
        "duration_min": duration_min, # int, optional
        "user_feedback": user_feedback,  # ok / rework / none
        "root_cause": root_cause,     # string, optional
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(f"✅ 已记录：{agent} / {task} / {result}")
    check_skill_improvement(agent)


def check_skill_improvement(agent_id):
    """检查某个 agent 近期失败率，超过阈值则写入改进信号"""
    if not LOG_FILE.exists():
        return
    entries = [json.loads(l) for l in LOG_FILE.read_text().splitlines() if l.strip()]
    recent = [e for e in entries if e.get("agent") == agent_id][-10:]
    if len(recent) < 3:
        return
    fail_count = sum(1 for e in recent if e.get("result") in ("rework", "fail"))
    fail_rate = fail_count / len(recent)
    if fail_rate < 0.3:
        return
    signal_dir = Path.home() / ".openclaw/workspace/evolution/improve-signals"
    signal_dir.mkdir(parents=True, exist_ok=True)
    signal = {
        "agent": agent_id,
        "fail_rate": round(fail_rate, 2),
        "sample_size": len(recent),
        "triggered_at": datetime.now().isoformat(),
        "recent_failures": [
            {"task": e["task"], "result": e["result"], "note": e.get("note", ""), "root_cause": e.get("root_cause", "")}
            for e in recent if e.get("result") in ("rework", "fail")
        ]
    }
    signal_path = signal_dir / f"{agent_id}.json"
    with open(signal_path, "w", encoding="utf-8") as f:
        json.dump(signal, f, ensure_ascii=False, indent=2)
    print(f"⚠️  技能改进信号已写入：{signal_path}（失败率 {fail_rate:.0%}）")


def list_tasks(date=None, agent=None):
    if not LOG_FILE.exists():
        print("暂无记录")
        return
    entries = [json.loads(l) for l in LOG_FILE.read_text().splitlines() if l.strip()]
    if date:
        entries = [e for e in entries if e.get("date") == date]
    if agent:
        entries = [e for e in entries if e.get("agent") == agent]
    for e in entries:
        score_str = f" ⭐{e['score']}" if e.get("score") else ""
        note_str = f" — {e['note']}" if e.get("note") else ""
        type_str = f" [{e.get('task_type', '')}]" if e.get("task_type") else ""
        print(f"[{e['date']}] {e['agent']}{type_str} | {e['task']} | {e['result']}{score_str}{note_str}")


def stats(days=7):
    if not LOG_FILE.exists():
        print("暂无记录")
        return
    cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    entries = [json.loads(l) for l in LOG_FILE.read_text().splitlines() if l.strip()]
    entries = [e for e in entries if e.get("date", "") >= cutoff]

    total = len(entries)
    rework = sum(1 for e in entries if e.get("result") == "rework")
    fail = sum(1 for e in entries if e.get("result") == "fail")
    scores = [e["score"] for e in entries if e.get("score")]
    avg_score = sum(scores) / len(scores) if scores else None

    by_agent = {}
    for e in entries:
        a = e.get("agent", "unknown")
        by_agent.setdefault(a, {"total": 0, "rework": 0, "fail": 0})
        by_agent[a]["total"] += 1
        if e.get("result") == "rework":
            by_agent[a]["rework"] += 1
        if e.get("result") == "fail":
            by_agent[a]["fail"] += 1

    print(f"\n📊 最近 {days} 天统计（共 {total} 条）")
    print(f"  返工率：{rework}/{total} ({rework*100//total if total else 0}%)")
    print(f"  失败率：{fail}/{total} ({fail*100//total if total else 0}%)")
    if avg_score:
        print(f"  平均评分：{avg_score:.1f}/5")
    print("\n按 Agent 分组：")
    for agent, s in sorted(by_agent.items()):
        print(f"  {agent}: {s['total']} 任务，返工 {s['rework']}，失败 {s['fail']}")


def _load_entries_for_dates(start_date_str, end_date_str=None):
    """加载指定日期范围内的记录"""
    if not LOG_FILE.exists():
        return []
    entries = [json.loads(l) for l in LOG_FILE.read_text().splitlines() if l.strip()]
    if end_date_str:
        entries = [e for e in entries if start_date_str <= e.get("date", "") <= end_date_str]
    else:
        entries = [e for e in entries if e.get("date", "") == start_date_str]
    return entries


def _generate_suggestions(root_causes):
    """根据 root_cause 生成改进建议"""
    suggestions = []
    for cause in root_causes:
        for keyword, suggestion in ROOT_CAUSE_SUGGESTIONS.items():
            if keyword in cause:
                suggestions.append(suggestion)
                break
        else:
            suggestions.append(f"针对「{cause}」建立标准处理流程，避免重复发生")
    return list(dict.fromkeys(suggestions))  # 去重保序


def daily_review(date=None):
    target_date = date or datetime.now().strftime("%Y-%m-%d")
    entries = _load_entries_for_dates(target_date)

    total = len(entries)
    ok_count = sum(1 for e in entries if e.get("result") == "ok")
    rework_count = sum(1 for e in entries if e.get("result") == "rework")
    fail_count = sum(1 for e in entries if e.get("result") == "fail")
    rework_rate = (rework_count + fail_count) * 100 // total if total else 0

    print(f"\n📊 {target_date} 任务复盘")
    print(f"总计：{total} 个任务 | ✅ ok: {ok_count} | 🔄 rework: {rework_count} | ❌ fail: {fail_count}")
    print(f"返工率：{rework_rate}%")

    # 按类型分布
    print("\n按类型分布：")
    by_type = {}
    for e in entries:
        t = e.get("task_type", "other")
        by_type.setdefault(t, {"total": 0, "rework": 0})
        by_type[t]["total"] += 1
        if e.get("result") in ("rework", "fail"):
            by_type[t]["rework"] += 1

    for ttype, s in sorted(by_type.items()):
        label = TASK_TYPE_LABELS.get(ttype, ttype)
        print(f"  {label}({ttype}): {s['total']} 个，返工 {s['rework']} 个")

    # 高频问题
    problem_entries = [e for e in entries if e.get("result") in ("rework", "fail") and e.get("root_cause")]
    root_causes = [e["root_cause"] for e in problem_entries]
    cause_counter = Counter(root_causes)

    print("\n高频问题（rework/fail 的 root_cause 汇总）：")
    if cause_counter:
        for cause, cnt in cause_counter.most_common():
            print(f"  - {cause}（出现 {cnt} 次）")
    else:
        print("  （无）")

    # 改进建议
    unique_causes = list(cause_counter.keys())
    suggestions = _generate_suggestions(unique_causes)
    print("\n待改进 action：")
    if suggestions:
        for s in suggestions:
            print(f"  - {s}")
    else:
        print("  - 继续保持，无明显问题")

    if total == 0:
        print("\n（当日无任务记录）")

    return rework_rate, fail_count, suggestions


def weekly_review(weeks=1):
    end_date = datetime.now()
    start_date = end_date - timedelta(weeks=weeks)
    start_str = start_date.strftime("%Y-%m-%d")
    end_str = end_date.strftime("%Y-%m-%d")

    entries = _load_entries_for_dates(start_str, end_str)

    total = len(entries)
    ok_count = sum(1 for e in entries if e.get("result") == "ok")
    rework_count = sum(1 for e in entries if e.get("result") == "rework")
    fail_count = sum(1 for e in entries if e.get("result") == "fail")
    rework_rate = (rework_count + fail_count) * 100 // total if total else 0

    print(f"\n📊 周度复盘（{start_str} ~ {end_str}，共 {weeks} 周）")
    print(f"总计：{total} 个任务 | ✅ ok: {ok_count} | 🔄 rework: {rework_count} | ❌ fail: {fail_count}")
    print(f"整体返工率：{rework_rate}%")

    # 按类型分布
    print("\n按类型分布：")
    by_type = {}
    for e in entries:
        t = e.get("task_type", "other")
        by_type.setdefault(t, {"total": 0, "rework": 0, "fail": 0})
        by_type[t]["total"] += 1
        if e.get("result") == "rework":
            by_type[t]["rework"] += 1
        if e.get("result") == "fail":
            by_type[t]["fail"] += 1

    for ttype, s in sorted(by_type.items()):
        label = TASK_TYPE_LABELS.get(ttype, ttype)
        print(f"  {label}({ttype}): {s['total']} 个，返工 {s['rework']}，失败 {s['fail']}")

    # 按 agent 分布
    print("\n按 Agent 分布：")
    by_agent = {}
    for e in entries:
        a = e.get("agent", "unknown")
        by_agent.setdefault(a, {"total": 0, "rework": 0, "fail": 0})
        by_agent[a]["total"] += 1
        if e.get("result") == "rework":
            by_agent[a]["rework"] += 1
        if e.get("result") == "fail":
            by_agent[a]["fail"] += 1

    for agent, s in sorted(by_agent.items()):
        print(f"  {agent}: {s['total']} 任务，返工 {s['rework']}，失败 {s['fail']}")

    # 重复失败模式（同类 root_cause ≥ 2 次）
    problem_entries = [e for e in entries if e.get("result") in ("rework", "fail") and e.get("root_cause")]
    root_causes = [e["root_cause"] for e in problem_entries]
    cause_counter = Counter(root_causes)
    repeat_failures = {c: n for c, n in cause_counter.items() if n >= 2}

    print("\n🔁 重复失败模式（root_cause 出现 ≥2 次）：")
    if repeat_failures:
        for cause, cnt in sorted(repeat_failures.items(), key=lambda x: -x[1]):
            print(f"  - {cause}（出现 {cnt} 次）⚠️ 需要系统性改进")
    else:
        print("  （无重复失败模式，保持良好）")

    # 改进建议
    unique_causes = list(cause_counter.keys())
    suggestions = _generate_suggestions(unique_causes)
    print("\n本周改进 action：")
    if suggestions:
        for s in suggestions:
            print(f"  - {s}")
    else:
        print("  - 本周表现良好，继续保持")

    # 每日趋势
    print("\n每日任务量趋势：")
    by_date = {}
    for e in entries:
        d = e.get("date", "unknown")
        by_date.setdefault(d, {"total": 0, "rework": 0})
        by_date[d]["total"] += 1
        if e.get("result") in ("rework", "fail"):
            by_date[d]["rework"] += 1

    for d in sorted(by_date.keys()):
        s = by_date[d]
        bar = "█" * s["total"]
        print(f"  {d}: {bar} ({s['total']} 任务，返工 {s['rework']})")

    if total == 0:
        print("\n（本周无任务记录）")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="任务结果追踪器")
    sub = parser.add_subparsers(dest="cmd")

    # log 子命令
    p_log = sub.add_parser("log", help="记录一条任务结果")
    p_log.add_argument("--agent", required=True)
    p_log.add_argument("--task", required=True)
    p_log.add_argument("--result", choices=["ok", "rework", "fail"], default="ok")
    p_log.add_argument("--note", default="")
    p_log.add_argument("--score", type=int, choices=[1, 2, 3, 4, 5])
    p_log.add_argument("--skill", dest="skill_used", default=None)
    p_log.add_argument("--task-type", dest="task_type",
                       choices=["content", "info", "dev", "ppt", "ops", "other"], default="other")
    p_log.add_argument("--owner", choices=["kk", "subagent"], default="subagent")
    p_log.add_argument("--duration-min", dest="duration_min", type=int, default=None)
    p_log.add_argument("--user-feedback", dest="user_feedback",
                       choices=["ok", "rework", "none"], default="none")
    p_log.add_argument("--root-cause", dest="root_cause", default=None)

    # list 子命令
    p_list = sub.add_parser("list", help="列出任务记录")
    p_list.add_argument("--date")
    p_list.add_argument("--agent")

    # stats 子命令
    p_stats = sub.add_parser("stats", help="统计近 N 天数据")
    p_stats.add_argument("--days", type=int, default=7)

    # daily_review 子命令
    p_daily = sub.add_parser("daily_review", help="每日任务复盘")
    p_daily.add_argument("--date", default=None, help="指定日期 YYYY-MM-DD，默认今天")

    # weekly_review 子命令
    p_weekly = sub.add_parser("weekly_review", help="周度任务复盘")
    p_weekly.add_argument("--weeks", type=int, default=1, help="回顾周数，默认1周")

    args = parser.parse_args()

    if args.cmd == "log":
        log_task(
            args.agent, args.task, args.result, args.note,
            args.score, args.skill_used,
            args.task_type, args.owner, args.duration_min,
            args.user_feedback, args.root_cause
        )
    elif args.cmd == "list":
        list_tasks(args.date, args.agent)
    elif args.cmd == "stats":
        stats(args.days)
    elif args.cmd == "daily_review":
        daily_review(args.date)
    elif args.cmd == "weekly_review":
        weekly_review(args.weeks)
    else:
        parser.print_help()
