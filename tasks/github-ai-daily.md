# GitHub AI 动态日报任务

## 任务配置

**执行时间：**
- 8:00 - 开始收集 GitHub AI 最新动态
- 9:00 - 整理完成后发送日报给康康

**任务内容：**
1. 搜索 GitHub 上的 AI 相关热门项目
2. 关注关键词：AI agent, LLM, Claude, GPT, OpenAI, Anthropic, AI coding 等
3. 整理成结构化日报
4. 通过飞书发送给康康

## 实现方式

使用 OpenClaw 的 cron 功能：

```bash
# 每天 8:00 开始收集
openclaw cron add "0 8 * * *" "收集 GitHub AI 动态" \
  --task "搜索 GitHub 上的 AI 热门项目，关注 AI agent、LLM、Claude、GPT 等关键词，整理成日报保存到 reports/github-ai/YYYY-MM-DD.md"

# 每天 9:00 发送报告
openclaw cron add "0 9 * * *" "发送 GitHub AI 日报" \
  --task "读取今天的 GitHub AI 日报（reports/github-ai/YYYY-MM-DD.md），整理成简洁的总结，通过飞书发送给康康"
```

## 日报格式

```markdown
# GitHub AI 动态日报 - YYYY-MM-DD

## 🔥 今日热门项目

1. [项目名称](链接) - 简介 ⭐ stars
2. ...

## 📦 重要更新

- 项目 A 发布了新版本 vX.X.X
- 项目 B 新增了 XXX 功能

## 💡 值得关注

- 新兴项目/技术趋势
- 社区讨论热点

## 📊 数据概览

- 收集项目数：XX
- 新增 star 最多：XXX
- 最活跃项目：XXX
```

## 备注

- 如果需要更详细的数据，可以配置 GitHub API Token
- 报告保存在 `reports/github-ai/` 目录
- 可以根据需要调整关键词和筛选条件
