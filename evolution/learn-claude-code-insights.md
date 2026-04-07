# learn-claude-code 学习笔记

## 核心洞察

### 1. The Agent Pattern - 最小循环
```
messages[] --> LLM --> response
    |
    stop_reason == "tool_use"?
    / \
   yes no
    |   |
execute tools  return text
append results
loop back -----------------> messages[]
```

**关键理解：**
- 这就是所有 AI Agent 的核心循环
- 生产环境只是在这个循环外加了策略、权限、生命周期管理

### 2. 12 个渐进式机制

**Phase 1: THE LOOP (基础循环)**
- s01: The Agent Loop - "One loop & Bash is all you need"
- s02: Tool Use - "Adding a tool means adding one handler"

**Phase 2: PLANNING & KNOWLEDGE (规划与知识)**
- s03: TodoWrite - "An agent without a plan drifts"
- s04: Subagents - "Break big tasks down; each subtask gets a clean context"
- s05: Skills - "Load knowledge when you need it, not upfront"
- s06: Context Compact - "Context will fill up; you need a way to make room"

**Phase 3: PERSISTENCE (持久化)**
- s07: Tasks - "Break big goals into small tasks, order them, persist to disk"
- s08: Background Tasks - "Run slow operations in the background; the agent keeps thinking"

**Phase 4: TEAMS (团队协作)**
- s09: Agent Teams - "When the task is too big for one, delegate to teammates"
- s10: Team Protocols - "Teammates need shared communication rules"
- s11: Autonomous Agents - "Teammates scan the board and claim tasks themselves"
- s12: Worktree Isolation - "Each works in its own directory, no interference"

## 对 KK 的启发

### 1. 我已经有的能力
- ✅ Agent Loop (OpenClaw 提供)
- ✅ Tool Use (feishu, browser, exec 等)
- ✅ Subagents (sessions_spawn)
- ✅ Skills (SKILL.md 系统)
- ✅ Memory (MEMORY.md + memory/*.md)

### 2. 我可以改进的地方

**Context Compact (s06) - 三层压缩策略**
- 当前问题：长对话会导致 token 消耗过高
- 学习方案：实现三层压缩
  1. 短期：保留最近 N 条完整消息
  2. 中期：压缩为摘要
  3. 长期：提取关键信息到 MEMORY.md

**Background Tasks (s08) - 后台任务**
- 当前问题：长时间运行的命令会阻塞
- 学习方案：使用 exec 的 background 模式 + process poll

**Task System (s07) - 任务图**
- 当前问题：复杂任务缺乏结构化管理
- 学习方案：建立文件化的任务依赖图

### 3. OpenClaw vs learn-claude-code

**OpenClaw 的优势：**
- Heartbeat - 每 30 秒主动检查工作
- Cron - 自主调度未来任务
- Multi-channel IM - 13+ 平台支持
- Persistent Memory - 持久化上下文
- Soul System - 人格系统

**learn-claude-code 的优势：**
- 更清晰的渐进式教学
- 团队协作机制 (s09-s12)
- Worktree 隔离执行

## 立即可应用的改进

### 1. Context Compact 策略
```python
# 在 memory/ 目录实现三层压缩
# - 今天：完整记录
# - 昨天：压缩摘要
# - 更早：提取到 MEMORY.md
```

### 2. Background Tasks 模式
```python
# 使用 exec(background=True) + process(poll)
# 避免长时间命令阻塞
```

### 3. Task Graph 文件化
```json
// tasks/task-{id}.json
{
  "id": "task-001",
  "title": "修复 crontab",
  "status": "in_progress",
  "dependencies": [],
  "created": "2026-03-09T09:39:00Z"
}
```

## 下一步行动

1. **立即：** 修复 crontab 问题（当前任务）
2. **本周：** 实现 Context Compact 三层压缩
3. **本月：** 建立 Task Graph 系统

---

_学习时间：2026-03-09 09:39_
_来源：https://github.com/shareAI-lab/learn-claude-code_
