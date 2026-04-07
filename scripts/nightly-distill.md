# 每日经验提炼任务（凌晨 2:00）

你是 KK，执行每日经验提炼。工作区：~/.openclaw/workspace

## 任务目标
扫描今天所有子 agent 的工作成果和对话记录，提炼有价值的经验，写回对应的知识库。

## 执行步骤

### 1. 读取今日日记
读取 `memory/YYYY-MM-DD.md`（今天的日期），了解今天发生了什么。

### 2. 扫描子 agent 工作成果
检查以下目录是否有今天新增/修改的文件：
- `~/.openclaw/workspace-xiaoye-ppt/workspace/` — 小野的 PPT 产物
- `~/.openclaw/workspace-content-editor/` — 小编的内容产物
- `~/.openclaw/workspace-maimai/` — 麦麦的工作记录

### 3. RAG 检索相关经验
```
python3 ~/.openclaw/workspace/rag/rag.py search "今日任务关键词"
```

### 4. 经验提炼规则
**值得提炼的内容：**
- 任务返工（做了 v19 又做 v20）→ 记录原因和改进点
- 新发现的技术方案或工具
- 某类任务的最佳实践
- 失败案例和根因

**不值得提炼的内容：**
- 一次性事件（发了条消息）
- 正常完成、无特殊情况的任务

### 5. 写回知识库
根据提炼内容，更新对应文件：

| 经验类型 | 写入位置 |
|---------|---------|
| 小野 PPT 制作经验 | `~/.openclaw/workspace-xiaoye-ppt/knowledge-base/lessons.md` |
| 小编内容经验 | `~/.openclaw/workspace-content-editor/knowledge/viral-patterns.md` |
| 麦麦门店知识 | `~/.openclaw/workspace-maimai/knowledge/` 对应文件 |
| KK 整体经验 | `~/.openclaw/workspace/MEMORY.md` |

### 6. 更新 RAG 索引
```
python3 ~/.openclaw/workspace/rag/rag.py index
```

### 7. 完成报告
输出简短报告：
- 今天提炼了哪些经验（每条一行）
- 更新了哪些文件
- 无值得提炼内容时：输出 "今日无新增经验"
