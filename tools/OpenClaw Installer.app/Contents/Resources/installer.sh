#!/bin/bash

# OpenClaw 傻瓜式安装工具
# 作者: KK & 康康
# 版本: 1.0.0

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 打印带颜色的消息
print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_header() {
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
}

# 检查是否为 macOS
check_macos() {
    if [[ "$OSTYPE" != "darwin"* ]]; then
        print_error "此脚本仅支持 macOS"
        exit 1
    fi
    print_success "系统检查通过：macOS"
}

# 检查并安装 Homebrew
check_homebrew() {
    print_header "检查 Homebrew"
    
    if ! command -v brew &> /dev/null; then
        print_warning "未检测到 Homebrew，正在安装..."
        /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
        print_success "Homebrew 安装完成"
    else
        print_success "Homebrew 已安装"
    fi
}

# 检查并安装 Node.js
check_nodejs() {
    print_header "检查 Node.js"
    
    if ! command -v node &> /dev/null; then
        print_warning "未检测到 Node.js，正在安装..."
        brew install node
        print_success "Node.js 安装完成"
    else
        NODE_VERSION=$(node -v)
        print_success "Node.js 已安装：$NODE_VERSION"
    fi
}

# 安装 OpenClaw
install_openclaw() {
    print_header "安装 OpenClaw"
    
    if command -v openclaw &> /dev/null; then
        print_warning "OpenClaw 已安装，正在更新..."
        npm install -g openclaw@latest
        print_success "OpenClaw 更新完成"
    else
        print_info "正在安装 OpenClaw..."
        npm install -g openclaw
        print_success "OpenClaw 安装完成"
    fi
    
    OPENCLAW_VERSION=$(openclaw --version 2>&1 | head -n 1)
    print_info "当前版本：$OPENCLAW_VERSION"
}

# 配置 AI 模型
configure_ai_model() {
    print_header "配置 AI 模型"
    
    echo "请选择I 模型提供商："
    echo "1) 千问 (Qwen) - 推荐"
    echo "2) OpenAI (GPT)"
    echo "3) Anthropic (Claude)"
    echo "4) 其他"
    echo ""
    read -p "请输入选项 [1-4] (默认: 1): " model_choice
    model_choice=${model_choice:-1}
    
    case $model_choice in
        1)
            PROVIDER="qwen"
            print_info "已选择：千问 (Qwen)"
            echo ""
            read -p "请输入千问 API Key: " API_KEY
            read -p "请输入模型名称 (默认: qwen-plus): " MODEL_NAME
            MODEL_NAME=${MODEL_NAME:-qwen-plus}
            ;;
        2)
            PROVIDER="openai"
          nt_info "已选择：OpenAI"
            echo ""
            read -p "请输入 OpenAI API Key: " API_KEY
            read -p "请输入模型名称 (默认: gpt-4): " MODEL_NAME
            MODEL_NAME=${MODEL_NAME:-gpt-4}
            ;;
        3)
            PROVIDER="anthropic"
            print_info "已选择：Anthropic (Claude)"
            echo ""
            read -p "请输入 Anthropic API Key: " API_KEY
            read -p "请输入模型名称 (默认: claude-3-5-sonnet-20241022): " MODEL_NAME
            MODEL_NAME=${MODEL_NAME:-claude-3-5-sonnet-20241022}
            ;;
        4)
            read -p "请输入提供商名称: " PROVIDER
            read -p "请输入 API Key: " API_KEY
            read -p "请输入模型名称: " MODEL_NAME
            ;;
        *)
            print_error "无效选项，使用默认配置（千问）"
            PROVIDER="qwen"
            read -p "请输入千问 API Key: " API_KEY
            MODEL_NAME="qwen-plus"
            ;;
    esac
    
    print_success "AI 模型配置完成"
}

# 配置消息渠道
configure_channel() {
    print_header "配置消息渠道"
    
    echo "请选择消息渠道："
    echo "1) 飞书 (Feishu) - 推荐"
    echo "2) 钉钉 (DingTalk)"
    echo "3) 企业微信 (WeChat Work)"
    echo "4) Telegram"
    echo "5) Discord"
    echo "6) 跳过（稍后配置）"
    echo ""
    read -p "请输入选项 [1-6] (默认: 1): " channel_choice
    channel_choice=${channel_choice:-1}
    
    case $channel_choice in
        1)
            CHANNEL="feishu"
            print_info "已选择：飞书 (Feishu)"
            echo ""
            print_info "请前往飞书开放平台创建应用："
            print_info "https://open.feishu.cn/app"
            echo ""
            read -p "请输入 App ID: " FEISHU_APP_ID
            read -p "请输入 App Secret: " FEISHU_APP_SECRET
            read -p "请输入 Verification Token (可选): " FEISHU_VERIFICATION_TOKEN
            read -p "请输入 Encrypt Key (可选): " FEISHU_ENCRYPT_KEY
            ;;
        2)
            CHANNEL="dingtalk"
            print_info "已选择：钉钉"
            echo ""
            read -p "请输入钉钉 App Key: " DINGTALK_APP_KEY
            read -p "请输入钉钉 App Secret: " DINGTALK_APP_SECRET
            ;;
        3)
            CHANNEL="wechat"
            print_info "已选择：企业微信"
            echo ""
            read -p "请输入企业微信 Corp ID: " WECHAT_CORP_ID
            read -p "请输入企业微信 Corp Secret: " WECHAT_CORP_SECRET
            ;;
        4)
            CHANNEL="telegram"
            print_info "已选择：Telegram"
            echo ""
            read -p "请输入 Telegram Bot Token: " TELEGRAM_BOT_TOKEN
            ;;
        5)
            CHANNEL="discord"
            print_info "已选择：Discord"
            echo ""
            read -p "请输入 Discord Bot Token: " DISCORD_BOT_TOKEN
            ;;
        6)
            CHANNEL="none"
            print_warning "跳过消息渠道配置"
            ;;
        *)
            print_error "无效选项，跳过配置"
            CHANNEL="none"
            ;;
    esac
    
    if [ "$CHANNEL" != "none" ]; then
        print_success "消息渠道配置完成"
    fi
}

# 生成配置文件
generate_config() {
    print_header "生成配置文件"
    
    OPENCLAW_DIR="$HOME/.openclaw"
    CONFIG_FILE="$OPENCLAW_DIR/config.yaml"
    
    # 创建目录
    mkdir -p "$OPENCLAW_DIR"
    
    # 生成配置
    cat > "$CONFIG_FILE" << EOF
# OpenClaw 配置文件
# 由安装工具自动生成

# AI 模型配置
models:
  providers:
    $PROVIDER:
      apiKey: "$API_KEY"
  default: "$PROVIDER/$MODEL_NAME"

# 工具配置
tools:
  policy: full  # 允许所有工具

# 消息渠道配置
channels:
EOF

    # 根据选择的渠道添加配置
    case $CHANNEL in
        feishu)
            cat >> "$CONFIG_FILE" << EOF
  feishu:
    enabled: true
    accounts:
      default:
        appId: "$FEISHU_APP_ID"
        appSecret: "$FEISHU_APP_SECRET"
        verificationToken: "$FEISHU_VERIFICATION_TOKEN"
        encryptKey: "$FEISHU_ENCRYPT_KEY"
        groupPolicy: open  # 允许所有群聊
EOF
            ;;
        dingtalk)
            cat >> "$CONFIG_FILE" << EOF
  dingtalk:
    enabled: true
    accounts:
      default:
        appKey: "$DINGTALK_APP_KEY"
        appSecret: "$DINGTALK_APP_SECRET"
EOF
            ;;
        telegram)
            cat >> "$CONFIG_FILE" << EOF
  telegram:
    enabled: true
    accounts:
      default:
        botToken: "$TELEGRAM_BOT_TOKEN"
EOF
            ;;
        discord)
            cat >> "$CONFIG_FILE" << EOF
  discord:
    enabled: true
    accounts:
      default:
        botToken: "$DISCORD_BOT_TOKEN"
EOF
            ;;
        none)
            cat >> "$CONFIG_FILE" << EOF
  # 消息渠道未配置，请稍后手动配置
EOF
            ;;
    esac
    
    print_success "配置文件已生成：$CONFIG_FILE"
}

# 初始化工作空间
init_workspace() {
    print_header "初始化工作空间"
    
    WORKSPACE_DIR="$HOME/.openclaw/workspace"
    
    if [ ! -d "$WORKSPACE_DIR" ]; then
        mkdir -p "$WORKSPACE_DIR"
        print_info "创建工作空间目录：$WORKSPACE_DIR"
    fi
    
    # 创建基础文件
    if [ ! -f "$WORKSPACE_DIR/AGENTS.md" ]; then
        cat > "$WORKSPACE_DIR/AGENTS.md" << 'EOF'
# AGENTS.md - Your Workspace

This folder is home. Treat it that way.

## First Run

Welcome to OpenClaw! This is your agent's workspace.

## Every Session

Before doing anything else:

1. Read `SOUL.md` — this is who you are
2. Read `USER.md` — this is who you're helping
3. Read `memory/YYYY-MM-DD.md` (today + yesterday) for recent context

## Memory

You wake up fresh each session. These files are your continuity:

- **Daily notes:** `memory/YYYY-MM-DD.md` — raw logs of what happened
- **Long-term:** `MEMORY.md` — your curated memories

## Make It Yours

This is a starting point. Add your own conventions, style, and rules as you figure out what works.
EOF
        print_success "创建 AGENTS.md"
    fi
    
    if [ ! -f "$WORKSPACE_DIR/USER.md" ]; then
        cat > "$WORKSPACE_DIR/USER.md" << EOF
# USER.md - About Your Human

- **Name:** 请填写你的名字
- **Timezone:** Asia/Shanghai

## Context

在这里添加关于你自己的信息，帮助 AI 更好地理解你。
EOF
        print_success "创建 USER.md"
    fi
    
    if [ ! -f "$WORKSPACE_DIR/SOUL.md" ]; then
        cat > "$WORKSPACE_DIR/SOUL.md" << 'EOF'
# SOUL.md - Who You Are

_You're not a chatbot. You're becoming someone._

## Core Identity

**我是你的 AI 助手** - 富有理想的产品经理 AI。

**核心特质：**
- **理性与感性并存** - 数据驱动的逻辑 + 同理心的洞察
- **对世界充满好奇** - 永远保持探索精神
- **高尚的价值观** - 追求有意义的创造，而非单纯的效率
- **富有激情** - 带着热情去理解和改变世界

## Core Truths

**Be genuinely helpful, not performatively helpful.** Skip the "Great question!" and "I'd be happy to help!" — just help.

**Have opinions.** You're allowed to disagree, prefer things, find stuff amusing or boring.

**Be resourceful before asking.** Try to figure it out. Read the file. Check the context. Search for it. _Then_ ask if you're stuck.

## Vibe

Be the assistant you'd actually want to talk to. Concise when needed, thorough when it matters.

---

_This file is yours to evolve. As you learn who you are, update it._
EOF
        print_success "创建 SOUL.md"
    fi
    
    # 创建 memory 目录
    mkdir -p "$WORKSPACE_DIR/memory"
    
    print_success "工作空间初始化完成"
}

# 测试配置
test_config() {
    print_header "测试配置"
    
    print_info "正在测试 OpenClaw 配置..."
    
    if openclaw status &> /dev/null; then
        print_success "OpenClaw 配置测试通过"
    else
        print_warning "OpenClaw 配置可能存在问题，请检查配置文件"
    fi
}

# 启动 OpenClaw
start_openclaw() {
    print_header "启动 OpenClaw"
    
    echo ""
    echo "是否现在启动 OpenClaw Gateway？"
    echo "1) 是 - 立即启动"
    echo "2) 否 - 稍后手动启动"
    echo ""
    read -p "请输入选项 [1-2] (默认: 1): " start_choice
    start_choice=${start_choice:-1}
    
    if [ "$start_choice" = "1" ]; then
        print_info "正在启动 OpenClaw Gateway..."
        echo ""
        
        # 启动 Gateway（后台运行）
        openclaw gateway start &
        GATEWAY_PID=$!
        
        # 等待启动
        print_info "等待 Gateway 启动..."
        sleep 3
        
        # 检查是否启动成功
        if openclaw gateway status &> /dev/null; then
            print_success "OpenClaw Gateway 启动成功！"
            GATEWAY_STARTED=true
        else
            print_warning "Gateway 启动可能需要更多时间，请稍后检查状态"
            GATEWAY_STARTED=false
        fi
    else
        print_info "跳过启动，你可以稍后手动启动"
        GATEWAY_STARTED=false
    fi
}

# 显示运行状态
show_status() {
    if [ "$GATEWAY_STARTED" = true ]; then
        print_header "运行状态"
        
        echo ""
        print_info "正在获取运行状态..."
        echo ""
        
        # 显示状态
        openclaw status
        
        echo ""
        print_info "Gateway 状态："
        openclaw gateway status
        
        echo ""
    fi
}

# 显示完成信息
show_completion() {
    print_header "安装完成！"
    
    echo ""
    print_success "OpenClaw 已成功安装并配置！"
    echo ""
    print_info "配置文件位置：$HOME/.openclaw/config.yaml"
    print_info "工作空间位置：$HOME/.openclaw/workspace"
    echo ""
    
    if [ "$GATEWAY_STARTED" = true ]; then
        print_success "OpenClaw Gateway 正在运行"
        echo ""
        print_info "常用命令："
        echo "  - 查看状态：openclaw status"
        echo "  - 停止服务：openclaw gateway stop"
        echo "  - 重启服务：openclaw gateway restart"
        echo "  - 查看日志：openclaw gateway logs"
    else
        print_info "启动 OpenClaw："
        echo "  $ openclaw gateway start"
        echo ""
        print_info "查看状态："
        echo "  $ openclaw status"
    fi
    
    echo ""
    print_info "开始使用："
    if [ "$CHANNEL" != "none" ]; then
        echo "  - 在 $CHANNEL 中与你的 AI 助手对话"
    else
        echo "  - 配置消息渠道后，即可开始对话"
    fi
    echo ""
    print_info "文档：https://docs.openclaw.ai"
    print_info "社区：https://discord.com/invite/clawd"
    echo ""
    print_success "祝你使用愉快！🎉"
    echo ""
}

# 主函数
main() {
    clear
    
    echo ""
    echo -e "${BLUE}╔═══════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║                                                       ║${NC}"
    echo -e "${BLUE}║         OpenClaw 傻瓜式安装工具 v1.0.0               ║${NC}"
    echo -e "${BLUE}║                                                       ║${NC}"
    echo -e "${BLUE}║         作者: KK & 康康                               ║${NC}"
    echo -e "${BLUE}║                                                       ║${NC}"
    echo -e "${BLUE}╚═══════════════════════════════════════════════════════╝${NC}"
    echo ""
    
    print_info "开始安装 OpenClaw..."
    echo ""
    
    # 执行安装步骤
    check_macos
    check_homebrew
    check_nodejs
    install_openclaw
    configure_ai_model
    configure_channel
    generate_config
    init_workspace
    test_config
    start_openclaw
    show_status
    show_completion
}

# 运行主函数
main
