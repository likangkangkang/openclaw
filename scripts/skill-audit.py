#!/usr/bin/env python3
"""
Skill 审查工具 - 基于 PMBOK OPA 管理思想
用法：
  python3 skill-audit.py list              # 列出所有 skill 及状态
  python3 skill-audit.py stats             # 统计 skill 使用效果（从 task-log 读取）
  python3 skill-audit.py review            # 生成审查报告（识别低效/过时 skill）
  python3 skill-audit.py update <skill> --effectiveness 4 --note "修复了截图问题"
"""

import sys
import json
import argparse
import re
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict

SKILLS_DIR = Path.home() / ".openclaw/workspace/skills"
TASK_LOG = Path.home() / ".openclaw/workspace/agent-results/task-log.jsonl"
TOOLS_MD = Path.home() / ".openclaw/workspace/TOOLS.md"

def parse_skill_meta(skill_dir):
    """解析 SKILL.md frontmatter"""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return None
    content = skill_md.read_text(encoding="utf-8")
    if not content.startswith("---"):
        return {"name": skill_dir.name, "version": "unknown", "status": "unknown"}
    
    end = content.find("---", 3)
    if end == -1:
        return {"name": skill_dir.name, "version": "unknown", "status": "unknown"}
    
    frontmatter = content[3:end].strip()
    meta = {"name": skill_dir.name}
    for line in frontmatter.splitlines():
        if ":" in line and not line.startswith(" "):
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
    return meta

def load_task_log():
    if not TASK_LOG.exists():
        return []
    return [json.loads(l) for l in TASK_LOG.read_text().splitlines() if l.strip()]

def list_skills():
    skills = []
    for d in sorted(SKILLS_DIR.iterdir()):
        if d.is_dir():
            meta = parse_skill_meta(d)
            if meta:
                skills.append((d.name, meta))
    
    print(f"\n{'Skill':<25} {'版本':<10} {'效果':<6} {'最后使用':<14} {'状态'}")
    print("-" * 70)
    for name, meta in skills:
        eff = meta.get("effectiveness", "?")
        eff_str = f"{'⭐' * int(eff)}" if str(eff).isdigit() else str(eff)
        print(f"{name:<25} {meta.get('version','?'):<10} {eff_str:<10} {meta.get('last_used','未知'):<14} {meta.get('status','?')}")

def stats_from_log():
    entries = load_task_log()
    skill_stats = defaultdict(lambda: {"total": 0, "ok": 0, "rework": 0, "fail": 0, "scores": []})
    
    for e in entries:
        skill = e.get("skill_used")
        if not skill:
            continue
        s = skill_stats[skill]
        s["total"] += 1
        result = e.get("result", "ok")
        s[result] = s.get(result, 0) + 1
        if e.get("score"):
            s["scores"].append(e["score"])
    
    if not skill_stats:
        print("暂无 skill 使用记录（task-log 中没有 skill_used 字段）")
        return
    
    print(f"\n{'Skill':<25} {'使用次数':<10} {'成功率':<10} {'平均评分'}")
    print("-" * 60)
    for skill, s in sorted(skill_stats.items()):
        ok_rate = f"{s['ok']*100//s['total']}%" if s['total'] else "N/A"
        avg = f"{sum(s['scores'])/len(s['scores']):.1f}" if s['scores'] else "N/A"
        print(f"{skill:<25} {s['total']:<10} {ok_rate:<10} {avg}")

def review():
    """生成审查报告，识别需要关注的 skill"""
    entries = load_task_log()
    skill_results = defaultdict(list)
    for e in entries:
        if e.get("skill_used"):
            skill_results[e["skill_used"]].append(e)
    
    print("\n📋 Skill 审查报告")
    print("=" * 60)
    
    issues = []
    for d in sorted(SKILLS_DIR.iterdir()):
        if not d.is_dir():
            continue
        meta = parse_skill_meta(d)
        if not meta:
            continue
        
        name = d.name
        last_used = meta.get("last_used", "")
        effectiveness = meta.get("effectiveness", "")
        status = meta.get("status", "active")
        
        skill_issues = []
        
        # 检查：超过 60 天未使用
        if last_used:
            try:
                last_dt = datetime.strptime(last_used, "%Y-%m-%d")
                days_ago = (datetime.now() - last_dt).days
                if days_ago > 60:
                    skill_issues.append(f"⚠️  {days_ago} 天未使用，考虑归档")
            except:
                pass
        
        # 检查：效果评分低
        if str(effectiveness).isdigit() and int(effectiveness) <= 2:
            skill_issues.append(f"🔴 效果评分低（{effectiveness}/5），需要改进或替换")
        
        # 检查：从 task-log 看失败率
        results = skill_results.get(name, [])
        if results:
            fail_count = sum(1 for r in results if r.get("result") in ["fail", "rework"])
            if fail_count / len(results) > 0.5:
                skill_issues.append(f"🔴 近期失败/返工率 {fail_count}/{len(results)}，需要修复")
        
        if skill_issues:
            issues.append((name, skill_issues))
        else:
            print(f"✅ {name} — 状态良好")
    
    if issues:
        print("\n需要关注的 Skill：")
        for name, skill_issues in issues:
            print(f"\n📦 {name}")
            for issue in skill_issues:
                print(f"   {issue}")
    else:
        print("\n所有 skill 状态良好 🎉")

def update_skill(skill_name, effectiveness=None, note=None, status=None):
    skill_dir = SKILLS_DIR / skill_name
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        print(f"❌ 找不到 skill: {skill_name}")
        return
    
    content = skill_md.read_text(encoding="utf-8")
    today = datetime.now().strftime("%Y-%m-%d")
    
    if effectiveness:
        content = re.sub(r"effectiveness:.*", f"effectiveness: {effectiveness}", content)
    if status:
        content = re.sub(r"status:.*", f"status: {status}", content)
    
    # 更新 last_used
    content = re.sub(r"last_used:.*", f"last_used: {today}", content)
    
    # 追加 changelog
    if note:
        # 找到 changelog 块，追加新条目
        new_entry = f"  - version: {today}\n    date: {today}\n    note: {note}"
        if "changelog:" in content:
            content = content.replace("changelog:", f"changelog:\n{new_entry}", 1)
        
    skill_md.write_text(content, encoding="utf-8")
    print(f"✅ 已更新 {skill_name}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd")
    
    sub.add_parser("list")
    sub.add_parser("stats")
    sub.add_parser("review")
    
    p_update = sub.add_parser("update")
    p_update.add_argument("skill")
    p_update.add_argument("--effectiveness", type=int, choices=[1,2,3,4,5])
    p_update.add_argument("--note", default=None)
    p_update.add_argument("--status", choices=["active", "archived", "deprecated"])
    
    args = parser.parse_args()
    if args.cmd == "list":
        list_skills()
    elif args.cmd == "stats":
        stats_from_log()
    elif args.cmd == "review":
        review()
    elif args.cmd == "update":
        update_skill(args.skill, args.effectiveness, args.note, args.status)
    else:
        parser.print_help()
