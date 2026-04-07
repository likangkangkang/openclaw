#!/usr/bin/env python3
"""
OpenClaw 养虾经验分享 PPT 生成器 - 精美版
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor

# 配色方案 - 现代科技风
PRIMARY = RGBColor(0x1F, 0x77, 0xB4)      # 主蓝色
SECONDARY = RGBColor(0xAE, 0xC7, 0xE8)    # 浅蓝色
ACCENT = RGBColor(0xFF, 0x7F, 0x0E)       # 橙色强调
TEXT_DARK = RGBColor(0x33, 0x33, 0x33)    # 深灰文字
TEXT_LIGHT = RGBColor(0x66, 0x66, 0x66)   # 浅灰文字
BG_LIGHT = RGBColor(0xF5, 0xF5, 0xF5)     # 浅灰背景

def style_title(title_shape, color=PRIMARY):
    """统一标题样式"""
    if title_shape and title_shape.has_text_frame:
        p = title_shape.text_frame.paragraphs[0]
        p.font.size = Pt(44)
        p.font.bold = True
        p.font.color.rgb = color
        p.alignment = PP_ALIGN.LEFT

def style_body_text(text_frame):
    """统一正文样式"""
    for paragraph in text_frame.paragraphs:
        paragraph.font.size = Pt(20)
        paragraph.font.color.rgb = TEXT_DARK
        paragraph.space_before = Pt(6)
        paragraph.space_after = Pt(6)

def add_content_slide(prs, title_text, content_items):
    """添加内容页，支持多级列表"""
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    
    # 标题
    title = slide.shapes.title
    title.text = title_text
    style_title(title)
    
    # 内容
    body = slide.placeholders[1]
    tf = body.text_frame
    tf.clear()
    
    for item in content_items:
        if isinstance(item, tuple):
            text, level = item
        else:
            text, level = item, 0
        
        p = tf.add_paragraph()
        p.text = text
        p.level = level
        p.font.size = Pt(20 - level * 2)
        p.font.color.rgb = TEXT_DARK
        p.space_before = Pt(6)
        p.space_after = Pt(6)
    
    return slide

def create_presentation():
    prs = Presentation()
    
    # 幻灯片 1: 标题页
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    
    title.text = "OpenClaw 养虾经验分享 🦐"
    title.text_frame.paragraphs[0].font.size = Pt(54)
    title.text_frame.paragraphs[0].font.bold = True
    title.text_frame.paragraphs[0].font.color.rgb = PRIMARY
    
    subtitle.text = "从 AI Agent 到自进化系统\n\n康康 & KK\n2026-03-10"
    subtitle.text_frame.paragraphs[0].font.size = Pt(24)
    subtitle.text_frame.paragraphs[0].font.color.rgb = TEXT_LIGHT
    
    # 幻灯片 2: 什么是 OpenClaw
    content = [
        "🤖 一个开源的 AI Agent 基础设施",
        ("支持多种 AI 模型（Claude、GPT、Gemini 等）", 1),
        ("跨平台消息接入（飞书、Discord、Telegram 等）", 1),
        ("技能系统（Skills）- 可扩展的能力模块", 1),
        ("Cron 定时任务 - 让 AI 主动工作", 1),
    ]
    add_content_slide(prs, "什么是 OpenClaw？", content)
    
    # 幻灯片 3: 为什么叫"养虾"
    content = [
        "🦐 OpenClaw = Open + Claw（虾钳）",
        "",
        "💡 AI Agent 像虾一样需要「养」",
        ("🍽️ 喂食：提供知识和技能", 1),
        ("🏠 环境：配置工作空间和权限", 1),
        ("🌱 成长：通过 Cron 任务自我进化", 1),
        "",
        "🤝 不是一次性工具，而是长期共生的伙伴",
    ]
    add_content_slide(prs, "为什么叫「养虾」？", content)
    
    # 幻灯片 4: 核心架构
    content = [
        "📁 Workspace（工作空间）",
        ("SOUL.md - AI 的身份和价值观", 1),
        ("MEMORY.md - 长期记忆", 1),
        ("memory/YYYY-MM-DD.md - 每日日志", 1),
        "",
        "🛠️ Skills（技能系统）",
        ("ClawHub - 技能市场", 1),
        ("可安装、可定制、可分享", 1),
        "",
        "⏰ Cron（定时任务）",
        ("让 AI 主动工作，而非被动响应", 1),
    ]
    add_content_slide(prs, "核心架构", content)
    
    # 幻灯片 5: 我的养虾实践
    content = [
        "🎭 身份设定：KK - 富有理想的产品经理 AI",
        ("理性与感性并存", 1),
        ("对世界充满好奇", 1),
        ("高尚的价值观", 1),
        "",
        "🔄 自进化系统",
        ("每天 08:00 收集 GitHub AI 动态", 1),
        ("每天 08:30 分析并生成升级建议", 1),
        ("每天 09:00 发送日报", 1),
        "",
        "📈 预期能力提升：效率 +40%，能力 +50%",
    ]
    add_content_slide(prs, "我的养虾实践", content)
    
    # 幻灯片 6: Cron 定时任务
    content = [
        "💡 不再是被动响应，而是主动思考",
        "",
        "📊 定期收集信息",
        ("GitHub 动态、技术新闻、行业趋势", 1),
        "",
        "🧠 自我评估和升级",
        ("分析技术趋势、生成升级建议", 1),
        "",
        "📢 主动提醒和报告",
        ("日报、待办事项、重要事件", 1),
        "",
        "🔧 后台维护",
        ("整理记忆、更新文档、优化配置", 1),
    ]
    add_content_slide(prs, "Cron 定时任务 - 让 AI 主动工作", content)
    
    # 幻灯片 7: 技能系统
    content = [
        "🏪 ClawHub - 技能市场",
        ("🔍 搜索：clawhub search <关键词>", 1),
        ("📦 安装：clawhub install <技能名>", 1),
        ("🔄 更新：clawhub sync", 1),
        "",
        "⭐ 常用技能",
        ("weather - 天气查询", 1),
        ("feishu-doc - 飞书文档操作", 1),
        ("powerpoint-pptx - PPT 生成", 1),
        ("excel-xlsx - Excel 自动化", 1),
        "",
        "🎯 按需安装，保持精简高效",
    ]
    add_content_slide(prs, "技能系统 - 可扩展的能力", content)
    
    # 幻灯片 8: 实战案例 - GitHub AI 日报
    content = [
        "🎯 目标：每天自动追踪 AI 技术趋势",
        "",
        "📥 步骤 1：收集数据（08:00）",
        ("爬取 GitHub Trending、AI Agent 主题项目", 1),
        ("分析 5,000+ 仓库的更新动态", 1),
        "",
        "🔍 步骤 2：分析评估（08:30）",
        ("识别技术趋势、评估能力提升价值", 1),
        ("生成具体的升级建议和实施路线", 1),
        "",
        "📨 步骤 3：发送报告（09:00）",
        ("通过飞书发送精选日报", 1),
        ("包含核心发现、趋势分析、行动建议", 1),
    ]
    add_content_slide(prs, "实战案例：GitHub AI 日报", content)
    
    # 幻灯片 9: 今天的发现
    content = [
        "🔥 MCP 协议生态爆发",
        ("400+ 标准化服务，成为 Agent 互操作基础", 1),
        "",
        "🖥️ Computer-Use Agents 基础设施成熟",
        ("可以像人类一样操作 GUI 应用", 1),
        "",
        "🤝 Multi-Agent 协作架构演进",
        ("Swarm 模式，共享上下文，人类随时干预", 1),
        "",
        "🔒 本地化和隐私保护成为趋势",
        ("凭证隔离成为架构级设计", 1),
        "",
        "🎯 垂直领域专业化",
        ("影视制作、办公协作、代码开发", 1),
    ]
    add_content_slide(prs, "今天的发现（2026-03-10）", content)
    
    # 幻灯片 10: 养虾心得
    content = [
        "🎭 给 AI 一个清晰的身份（SOUL.md）",
        ("定义价值观、性格、使命", 1),
        "",
        "🧠 建立记忆系统",
        ("MEMORY.md + 每日日志", 1),
        ("时效性标记，定期验证", 1),
        "",
        "⏰ 设置定时任务，让 AI 主动工作",
        ("收集信息、自我评估、主动报告", 1),
        "",
        "🛠️ 按需安装技能，保持精简高效",
        ("避免技能冗余，定期清理", 1),
        "",
        "🛡️ 建立安全边界（FIREWALL.md）",
        ("核心价值观不可动摇", 1),
    ]
    add_content_slide(prs, "养虾心得 💡", content)
    
    # 幻灯片 11: 未来展望
    content = [
        "🔌 MCP 集成",
        ("接入 400+ 标准化服务", 1),
        ("扩展能力边界 +30%", 1),
        "",
        "🤝 Multi-Agent 协作",
        ("多个 AI 共同完成复杂任务", 1),
        ("效率提升 +20%", 1),
        "",
        "🎯 垂直领域深耕",
        ("产品经理 AI 专业化", 1),
        ("能力扩展 +40%", 1),
        "",
        "🔒 本地优先",
        ("隐私保护和数据安全", 1),
        ("开源生态，贡献和分享", 1),
    ]
    add_content_slide(prs, "未来展望", content)
    
    # 幻灯片 12: 结束页
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    
    title.text = "谢谢！🙏"
    title.text_frame.paragraphs[0].font.size = Pt(54)
    title.text_frame.paragraphs[0].font.bold = True
    title.text_frame.paragraphs[0].font.color.rgb = PRIMARY
    
    subtitle.text = "OpenClaw：不只是工具，而是共生体\n\n开始你的养虾之旅：\n🌐 https://openclaw.ai\n🏪 https://clawhub.com\n\n💬 欢迎交流和反馈"
    subtitle.text_frame.paragraphs[0].font.size = Pt(20)
    subtitle.text_frame.paragraphs[0].font.color.rgb = TEXT_DARK
    
    # 保存
    output_path = '/Users/mcdadmin/.openclaw/workspace/OpenClaw养虾经验分享_精美版.pptx'
    prs.save(output_path)
    print(f"✅ 精美版 PPT 已生成：{output_path}")
    return output_path

if __name__ == '__main__':
    create_presentation()
