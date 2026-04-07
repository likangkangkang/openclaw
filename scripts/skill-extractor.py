#!/usr/bin/env python3
"""
学习闭环脚本 - 从任务日志中提取可复用技能草稿
用法：
  python3 skill-extractor.py [--limit 20] [--dry-run]
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime
from collections import defaultdict

LOG_FILE = Path.home() / ".openclaw/workspace/agent-results/task-log.jsonl"
OUTPUT_DIR = Path.home() / ".openclaw/workspace/skills/auto-generated"


def load_recent_tasks(limit=20):
    if not LOG_FILE.exists():
        print(f"⚠️  日志文件不存在：{LOG_FILE}")
        return []
    lines = LOG_FILE.read_text(encoding="utf-8").splitlines()
    lines = [l for l in lines if l.strip()]
    recent = lines[-limit:]
    entries = []
    for l in recent:
        try:
            entries.append(json.loads(l))
        except json.JSONDecodeError:
            continue
    return entries


def extract_candidates(entries):
    """按 agent_id 分组，出现 ≥2 次的任务类型为候选技能"""
    # 用 agent + task 关键词做分组（取 task 前 10 字作为类型 key）
    groups = defaultdict(list)
    for e in entries:
        agent = e.get("agent", "unknown")
        task = e.get("task", "")
        # 简单归类：agent + task 前缀（去掉版本号等）
        task_key = task[:20].strip()
        key = f"{agent}::{task_key}"
        groups[key].append(e)

    candidates = {k: v for k, v in groups.items() if len(v) >= 2}
    return candidates


def skill_name_from_key(key):
    agent, task_prefix = key.split("::", 1)
    # 转成 slug
    slug = task_prefix.lower()
    for ch in " /\\:：。，、（）()[]【】":
        slug = slug.replace(ch, "-")
    slug = slug.strip("-")[:40]
    return f"{agent}-{slug}"


def generate_skill_md(agent, task_samples):
    task_names = [e.get("task", "") for e in task_samples]
    results = [e.get("result", "") for e in task_samples]
    notes = [e.get("note", "") for e in task_samples if e.get("note")]
    ok_count = results.count("ok")
    total = len(results)

    skill_name = agent
    description = f"由 {agent} 执行的高频任务，自动提炼自任务日志。"
    trigger = "\n".join(f"- {t}" for t in set(task_names))
    notes_section = "\n".join(f"- {n}" for n in notes) if notes else "- 暂无备注"

    return f"""# {skill_name} - 自动生成技能草稿

> ⚠️ 此文件由 skill-extractor.py 自动生成，需人工审核后移入正式技能目录。

## 描述
{description}

## 触发条件（高频任务样本）
{trigger}

## 执行步骤
1. 确认任务目标和输入参数
2. 参考历史成功案例（见下方样本）
3. 执行任务
4. 记录结果到 task-tracker

## 历史样本（共 {total} 条，成功 {ok_count} 条）
{chr(10).join(f"- [{e.get('date','')}] {e.get('task','')} → {e.get('result','')} {('— ' + e['note']) if e.get('note') else ''}" for e in task_samples)}

## 注意事项
{notes_section}

_生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}，来源：task-log.jsonl_
"""


def run(limit=20, dry_run=False):
    entries = load_recent_tasks(limit)
    if not entries:
        print("没有任务记录，退出。")
        return

    print(f"📖 读取最近 {len(entries)} 条任务记录")
    candidates = extract_candidates(entries)

    if not candidates:
        print("未发现可复用模式（需同类任务 ≥2 次）")
        return

    print(f"🔍 发现 {len(candidates)} 个候选技能：")
    for key, samples in candidates.items():
        name = skill_name_from_key(key)
        print(f"  - {name}（{len(samples)} 条样本）")

    if dry_run:
        print("\n[dry-run] 不写文件，仅预览。")
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 写 README
    readme = OUTPUT_DIR / "README.md"
    if not readme.exists():
        readme.write_text(
            "# auto-generated skills\n\n"
            "> 此目录由 `skill-extractor.py` / `skill-generator.py` 自动生成。\n"
            "> 内容为草稿，需人工审核后移入正式技能目录（`~/.openclaw/workspace/skills/`）。\n\n"
            "## 使用流程\n"
            "1. 查看各子目录的 SKILL.md\n"
            "2. 确认内容准确、步骤可用\n"
            "3. 移动到正式目录并在 AGENTS.md 中注册\n",
            encoding="utf-8",
        )

    for key, samples in candidates.items():
        name = skill_name_from_key(key)
        skill_dir = OUTPUT_DIR / name
        skill_dir.mkdir(parents=True, exist_ok=True)
        skill_file = skill_dir / "SKILL.md"
        agent = key.split("::")[0]
        content = generate_skill_md(agent, samples)
        skill_file.write_text(content, encoding="utf-8")
        print(f"✅ 写入：{skill_file}")

    print(f"\n🎉 完成，共生成 {len(candidates)} 个技能草稿 → {OUTPUT_DIR}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="从任务日志提取可复用技能草稿")
    parser.add_argument("--limit", type=int, default=20, help="读取最近 N 条记录（默认 20）")
    parser.add_argument("--dry-run", action="store_true", help="只打印不写文件")
    args = parser.parse_args()
    run(limit=args.limit, dry_run=args.dry_run)
