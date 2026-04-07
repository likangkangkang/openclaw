#!/usr/bin/env python3
"""
技能自动生成脚本 - 按 agent 分组统计，对高频任务生成技能草稿
用法：
  python3 skill-generator.py [--dry-run]
"""

import os
import json
import argparse
from pathlib import Path
from datetime import datetime
from collections import defaultdict

LOG_FILE = Path.home() / ".openclaw/workspace/agent-results/task-log.jsonl"
OUTPUT_DIR = Path.home() / ".openclaw/workspace/skills/auto-generated"

THRESHOLD = 3  # 出现 ≥3 次才生成技能草稿


def load_all_tasks():
    if not LOG_FILE.exists():
        print(f"⚠️  日志文件不存在：{LOG_FILE}")
        return []
    lines = LOG_FILE.read_text(encoding="utf-8").splitlines()
    entries = []
    for l in lines:
        if not l.strip():
            continue
        try:
            entries.append(json.loads(l))
        except json.JSONDecodeError:
            continue
    return entries


def group_by_agent(entries):
    """按 agent_id 分组，再按任务类型（task 前缀）统计频率"""
    # agent -> task_key -> [entries]
    groups = defaultdict(lambda: defaultdict(list))
    for e in entries:
        agent = e.get("agent", "unknown")
        task = e.get("task", "")
        # 取前 20 字作为任务类型 key
        task_key = task[:20].strip()
        groups[agent][task_key].append(e)
    return groups


def to_slug(text):
    slug = text.lower()
    for ch in " /\\:：。，、（）()[]【】":
        slug = slug.replace(ch, "-")
    return slug.strip("-")[:40]


def generate_skill_draft(agent, task_key, samples):
    ok = sum(1 for e in samples if e.get("result") == "ok")
    rework = sum(1 for e in samples if e.get("result") == "rework")
    fail = sum(1 for e in samples if e.get("result") == "fail")
    notes = [e["note"] for e in samples if e.get("note")]
    skill_used = list({e["skill_used"] for e in samples if e.get("skill_used")})

    sample_lines = "\n".join(
        f"- [{e.get('date','')}] {e.get('task','')} → {e.get('result','')}"
        + (f" — {e['note']}" if e.get("note") else "")
        for e in samples
    )

    notes_section = "\n".join(f"- {n}" for n in notes) if notes else "- 暂无历史备注"
    skills_section = ", ".join(skill_used) if skill_used else "未记录"

    return f"""# {agent} / {task_key} - 自动生成技能草稿

> ⚠️ 此文件由 `skill-generator.py` 自动生成，需人工审核后移入正式技能目录。

## 技能名
`{agent}-{to_slug(task_key)}`

## 描述
由 Agent `{agent}` 执行的高频任务类型，共出现 **{len(samples)}** 次（成功 {ok}，返工 {rework}，失败 {fail}）。

## 触发条件
- 任务关键词包含：`{task_key}`
- 执行 Agent：`{agent}`

## 执行步骤
1. 确认任务目标和输入参数
2. 参考历史成功案例（见下方样本）
3. 执行任务，注意历史备注中的常见问题
4. 完成后用 task-tracker 记录结果

## 历史样本（共 {len(samples)} 条）
{sample_lines}

## 注意事项（来自历史备注）
{notes_section}

## 曾使用的技能
{skills_section}

_生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}，阈值：≥{THRESHOLD} 次_
"""


def ensure_readme():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    readme = OUTPUT_DIR / "README.md"
    readme.write_text(
        "# auto-generated skills\n\n"
        "> 此目录由 `skill-extractor.py` / `skill-generator.py` **自动生成**。\n"
        "> 内容为草稿，需人工审核后移入正式技能目录（`~/.openclaw/workspace/skills/`）。\n\n"
        "## 使用流程\n"
        "1. 查看各子目录的 `SKILL.md`\n"
        "2. 确认内容准确、步骤可用、触发条件合理\n"
        "3. 移动到正式目录并在 `AGENTS.md` 中注册\n\n"
        "## 生成规则\n"
        f"- 同一 agent 同类任务出现 ≥{THRESHOLD} 次 → 自动生成草稿\n"
        "- 每次运行会覆盖已有草稿（保持最新）\n\n"
        f"_最后更新：{datetime.now().strftime('%Y-%m-%d %H:%M')}_\n",
        encoding="utf-8",
    )


def run(dry_run=False):
    entries = load_all_tasks()
    if not entries:
        print("没有任务记录，退出。")
        return

    print(f"📖 共读取 {len(entries)} 条任务记录")
    groups = group_by_agent(entries)

    generated = []
    for agent, task_map in groups.items():
        for task_key, samples in task_map.items():
            if len(samples) >= THRESHOLD:
                generated.append((agent, task_key, samples))

    if not generated:
        print(f"未发现高频任务（需同类任务 ≥{THRESHOLD} 次）")
        return

    print(f"🔍 发现 {len(generated)} 个高频任务类型：")
    for agent, task_key, samples in generated:
        print(f"  - [{agent}] {task_key}（{len(samples)} 次）")

    if dry_run:
        print("\n[dry-run] 不写文件，仅预览。")
        return

    ensure_readme()

    for agent, task_key, samples in generated:
        slug = to_slug(task_key)
        skill_dir = OUTPUT_DIR / f"{agent}-{slug}"
        skill_dir.mkdir(parents=True, exist_ok=True)
        skill_file = skill_dir / "SKILL.md"
        content = generate_skill_draft(agent, task_key, samples)
        skill_file.write_text(content, encoding="utf-8")
        print(f"✅ 写入：{skill_file}")

    print(f"\n🎉 完成，共生成 {len(generated)} 个技能草稿 → {OUTPUT_DIR}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="按 agent 统计高频任务，自动生成技能草稿")
    parser.add_argument("--dry-run", action="store_true", help="只打印不写文件")
    args = parser.parse_args()
    run(dry_run=args.dry_run)
