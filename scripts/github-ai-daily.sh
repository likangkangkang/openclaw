#!/bin/bash
# GitHub AI 动态日报生成脚本
# 每天 8:00 执行，9:00 发送报告

set -e

WORKSPACE="/Users/mcdadmin/.openclaw/workspace"
REPORT_DIR="$WORKSPACE/reports/github-ai"
TODAY=$(date +%Y-%m-%d)
REPORT_FILE="$REPORT_DIR/$TODAY.md"

# 创建报告目录
mkdir -p "$REPORT_DIR"

# 记录开始时间
echo "🚀 开始收集 GitHub AI 动态 - $(date)" > "$REPORT_FILE"
echo "" >> "$REPORT_FILE"

# 搜索关键词列表
KEYWORDS=(
  "AI agent"
  "LLM"
  "Claude"
  "GPT"
  "OpenAI"
  "Anthropic"
  "AI coding"
  "code generation"
  "AI assistant"
  "machine learning"
)

# 收集热门仓库
echo "## 🔥 今日热门 AI 项目" >> "$REPORT_FILE"
echo "" >> "$REPORT_FILE"

# 使用 GitHub Trending API（非官方）
curl -s "https://api.gitterapp.com/repositories?since=daily&language=python" | \
  jq -r '.[] | select(.description | test("AI|LLM|GPT|Claude|agent"; "i")) | "- [\(.name)](\(.url)) - \(.description) ⭐ \(.stars)"' | \
  head -10 >> "$REPORT_FILE" 2>/dev/null || echo "- 数据获取失败，请稍后重试" >> "$REPORT_FILE"

echo "" >> "$REPORT_FILE"

# 收集最新发布
echo "## 📦 最新发布" >> "$REPORT_FILE"
echo "" >> "$REPORT_FILE"
echo "（需要 GitHub API Token 才能获取详细信息）" >> "$REPORT_FILE"
echo "" >> "$REPORT_FILE"

# 总结
echo "## 📊 今日总结" >> "$REPORT_FILE"
echo "" >> "$REPORT_FILE"
echo "- 收集时间：$(date '+%Y-%m-%d %H:%M:%S')" >> "$REPORT_FILE"
echo "- 数据来源：GitHub Trending" >> "$REPORT_FILE"
echo "" >> "$REPORT_FILE"

echo "✅ 报告生成完成：$REPORT_FILE"
