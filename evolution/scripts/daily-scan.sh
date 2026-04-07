#!/bin/bash
# 每日扫描 - 轻量级版本

CACHE_DIR="$HOME/.openclaw/workspace/evolution/cache"
mkdir -p "$CACHE_DIR"

# 1. GitHub Trending (仅前5)
curl -s "https://github.com/trending" | grep -o 'href="/[^"]*"' | head -5 > "$CACHE_DIR/github-trending.txt"

# 2. ClawHub 检查 (本地命令，无 API 消耗)
clawhub search --limit 3 > "$CACHE_DIR/clawhub-new.txt" 2>/dev/null || echo "clawhub not available"

# 3. 记录时间戳
date +%s > "$CACHE_DIR/last-scan.txt"

echo "✅ 扫描完成 - $(date)"
