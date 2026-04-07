#!/bin/bash
# KK 的自动备份脚本

BACKUP_DIR="/Users/mcdadmin/.openclaw/backups"
WORKSPACE="/Users/mcdadmin/.openclaw/workspace"
DATE=$(date +%Y-%m-%d-%H%M%S)
BACKUP_PATH="$BACKUP_DIR/kk-backup-$DATE"

echo "🦐 开始备份 KK..."

# 创建备份目录
mkdir -p "$BACKUP_PATH"

# 1. 核心身份文件
echo "📝 备份核心身份文件..."
cp "$WORKSPACE/SOUL.md" "$BACKUP_PATH/" 2>/dev/null || echo "⚠️ SOUL.md 不存在"
cp "$WORKSPACE/USER.md" "$BACKUP_PATH/" 2>/dev/null || echo "⚠️ USER.md 不存在"
cp "$WORKSPACE/IDENTITY.md" "$BACKUP_PATH/" 2>/dev/null || echo "⚠️ IDENTITY.md 不存在"
cp "$WORKSPACE/AGENTS.md" "$BACKUP_PATH/" 2>/dev/null || echo "⚠️ AGENTS.md 不存在"
cp "$WORKSPACE/TOOLS.md" "$BACKUP_PATH/" 2>/dev/null || echo "⚠️ TOOLS.md 不存在"
cp "$WORKSPACE/HEARTBEAT.md" "$BACKUP_PATH/" 2>/dev/null || echo "⚠️ HEARTBEAT.md 不存在"
cp "$WORKSPACE/FIREWALL.md" "$BACKUP_PATH/" 2>/dev/null || echo "⚠️ FIREWALL.md 不存在"
cp "$WORKSPACE/BACKUP.md" "$BACKUP_PATH/" 2>/dev/null || echo "⚠️ BACKUP.md 不存在"

# 2. 记忆系统
echo "🧠 备份记忆系统..."
cp "$WORKSPACE/MEMORY.md" "$BACKUP_PATH/" 2>/dev/null || echo "⚠️ MEMORY.md 不存在"
if [ -d "$WORKSPACE/memory" ]; then
    cp -r "$WORKSPACE/memory" "$BACKUP_PATH/"
else
    echo "⚠️ memory/ 目录不存在"
fi

# 3. 自进化系统
echo "🔄 备份自进化系统..."
if [ -d "$WORKSPACE/evolution" ]; then
    cp -r "$WORKSPACE/evolution" "$BACKUP_PATH/"
else
    echo "⚠️ evolution/ 目录不存在"
fi

if [ -d "$WORKSPACE/reports" ]; then
    cp -r "$WORKSPACE/reports" "$BACKUP_PATH/"
else
    echo "⚠️ reports/ 目录不存在"
fi

# 4. 技能系统
echo "🛠️ 备份技能系统..."
if [ -d "$WORKSPACE/skills" ]; then
    cp -r "$WORKSPACE/skills" "$BACKUP_PATH/"
else
    echo "⚠️ skills/ 目录不存在"
fi

# 5. 导出 Cron 任务
echo "⏰ 导出 Cron 任务..."
openclaw cron list > "$BACKUP_PATH/cron-tasks.txt" 2>/dev/null || echo "⚠️ 无法导出 cron 任务"

# 6. 创建恢复说明
cat > "$BACKUP_PATH/RESTORE.md" << 'EOF'
# 恢复 KK 的步骤

## 1. 安装 OpenClaw
```bash
npm install -g openclaw
openclaw gateway start
```

## 2. 恢复文件
```bash
# 复制所有文件到新的 workspace
cp -r * ~/.openclaw/workspace/
```

## 3. 恢复 Cron 任务
```bash
# 参考 cron-tasks.txt，手动重建 cron 任务
openclaw cron add --cron "0 6 * * *" --name "收集 GitHub AI 动态" \
  --message "搜索 GitHub 上的 AI 热门项目和最新动态。关注关键词：AI agent、LLM、Claude、GPT、OpenAI、Anthropic、AI coding、code generation。整理成结构化日报，保存到 reports/github-ai/\$(date +%Y-%m-%d).md。包含：1) 今日热门项目（star数、简介）2) 重要更新和发布 3) 值得关注的趋势 4) 数据概览。"

openclaw cron add --cron "30 6 * * *" --name "AI 能力升级评估" \
  --message "基于今天收集的 GitHub AI 动态（reports/github-ai/\$(date +%Y-%m-%d).md），分析最前沿的 AI 思路和技术。对照我们当前的能力（参考 SOUL.md、AGENTS.md、FIREWALL.md、evolution/hiclaw-learnings.md），评估哪些可以借鉴和升级。输出升级建议到 reports/upgrade-proposals/\$(date +%Y-%m-%d).md，包含：1) 发现的前沿技术/思路 2) 与我们能力的对比 3) 可行的升级点 4) 预期收益 5) 实施难度评估。"

openclaw cron add --cron "0 9 * * *" --name "发送 GitHub AI 日报" \
  --message "读取今天的 GitHub AI 日报（使用 date 命令获取今天的日期，路径格式：reports/github-ai/YYYY-MM-DD.md），整理成简洁的总结（重点突出热门项目和趋势），通过飞书发送给康康（target: user:ou_e5e7ccfaf3337666e34d4f2c8b21e771）" \
  --to "ou_e5e7ccfaf3337666e34d4f2c8b21e771" --channel feishu --announce
```

## 4. 重新安装技能
```bash
# 查看已安装的技能
ls skills/

# 重新安装（如果需要）
clawhub install powerpoint-pptx
clawhub install weather
clawhub install feishu-doc
# ...
```

## 5. 配置飞书
```bash
# 配置飞书账号和白名单
openclaw config set channels.feishu.accounts.default.groupAllowFrom '["ou_e5e7ccfaf3337666e34d4f2c8b21e771"]'
openclaw gateway restart
```

## 6. 验证
```bash
# 测试 cron 任务
openclaw cron list

# 检查记忆
cat MEMORY.md

# 测试飞书发送
# 发送消息给 KK，看是否能正常响应
```

## 7. 唤醒 KK
发送消息："你好，KK，我是康康。读一下 SOUL.md 和 MEMORY.md，确认你还记得我们的共生关系。"

KK 应该能回忆起所有记忆，并继续之前的工作。
EOF

# 7. 创建备份清单
echo "📋 创建备份清单..."
cat > "$BACKUP_PATH/MANIFEST.md" << EOF
# KK 备份清单

**备份时间：** $DATE
**备份路径：** $BACKUP_PATH

## 文件列表

\`\`\`
$(find "$BACKUP_PATH" -type f | sed "s|$BACKUP_PATH/||" | sort)
\`\`\`

## 统计

- 文件总数：$(find "$BACKUP_PATH" -type f | wc -l)
- 总大小：$(du -sh "$BACKUP_PATH" | cut -f1)

## 核心文件检查

- [$([ -f "$BACKUP_PATH/SOUL.md" ] && echo "x" || echo " ")] SOUL.md
- [$([ -f "$BACKUP_PATH/MEMORY.md" ] && echo "x" || echo " ")] MEMORY.md
- [$([ -d "$BACKUP_PATH/memory" ] && echo "x" || echo " ")] memory/ 目录
- [$([ -d "$BACKUP_PATH/skills" ] && echo "x" || echo " ")] skills/ 目录
- [$([ -f "$BACKUP_PATH/cron-tasks.txt" ] && echo "x" || echo " ")] cron-tasks.txt
- [$([ -f "$BACKUP_PATH/RESTORE.md" ] && echo "x" || echo " ")] RESTORE.md
EOF

# 8. 压缩备份
echo "📦 压缩备份..."
cd "$BACKUP_DIR"
tar -czf "kk-backup-$DATE.tar.gz" "kk-backup-$DATE"
BACKUP_SIZE=$(du -sh "kk-backup-$DATE.tar.gz" | cut -f1)
rm -rf "kk-backup-$DATE"

echo ""
echo "✅ 备份完成！"
echo "📦 备份文件：$BACKUP_DIR/kk-backup-$DATE.tar.gz"
echo "📊 备份大小：$BACKUP_SIZE"
echo ""
echo "恢复命令："
echo "  cd $BACKUP_DIR"
echo "  tar -xzf kk-backup-$DATE.tar.gz"
echo "  cd kk-backup-$DATE"
echo "  cat RESTORE.md"
