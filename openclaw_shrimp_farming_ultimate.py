#!/usr/bin/env python3
"""
OpenClaw 养虾经验分享 PPT 生成器 - 终极版
增强视觉效果：流程图、时间轴、进度条、更好的文字排版
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

# 配色方案 - 现代科技风
PRIMARY = RGBColor(0x1F, 0x77, 0xB4)      # 主蓝色
SECONDARY = RGBColor(0xAE, 0xC7, 0xE8)    # 浅蓝色
ACCENT = RGBColor(0xFF, 0x7F, 0x0E)       # 橙色强调
TEXT_DARK = RGBColor(0x33, 0x33, 0x33)    # 深灰文字
TEXT_LIGHT = RGBColor(0x66, 0x66, 0x66)   # 浅灰文字
BG_LIGHT = RGBColor(0xF5, 0xF5, 0xF5)     # 浅灰背景
HIGHLIGHT = RGBColor(0x2E, 0xCC, 0x71)    # 绿色高亮

def add_decorative_bar(slide, color=PRIMARY, position='top'):
    """添加装饰色条"""
    if position == 'top':
        left, top, width, height = 0, 0, Inches(13.333), Inches(0.15)
    elif position == 'bottom':
        left, top, width, height = 0, Inches(7.35), Inches(13.333), Inches(0.15)
    elif position == 'left':
        left, top, width, height = 0, 0, Inches(0.15), Inches(7.5)
    else:  # right
        left, top, width, height = Inches(13.183), 0, Inches(0.15), Inches(7.5)
    
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        left, top, width, height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()

def add_accent_box(slide, left, top, width, height, color, text="", text_color=RGBColor(255, 255, 255)):
    """添加带文字的强调色块"""
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        left, top, width, height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    
    if text:
        tf = shape.text_frame
        tf.text = text
        p = tf.paragraphs[0]
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = text_color
        p.alignment = PP_ALIGN.CENTER
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    
    return shape

def add_icon_placeholder(slide, left, top, size, emoji):
    """添加 Emoji 图标占位符"""
    shape = slide.shapes.add_shape(
        MSO_SHAPE.OVAL,
        left, top, size, size
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = SECONDARY
    shape.line.fill.background()
    
    # 添加 Emoji
    tf = shape.text_frame
    tf.text = emoji
    p = tf.paragraphs[0]
    p.font.size = Pt(int(size.inches * 40))
    p.alignment = PP_ALIGN.CENTER
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    
    return shape

def style_title(title_shape, color=PRIMARY):
    """统一标题样式"""
    if title_shape and title_shape.has_text_frame:
        p = title_shape.text_frame.paragraphs[0]
        p.font.size = Pt(44)
        p.font.bold = True
        p.font.color.rgb = color
        p.alignment = PP_ALIGN.LEFT

def add_content_slide_with_design(prs, title_text, content_items, icon_emoji="🦐"):
    """添加带设计元素的内容页"""
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    
    # 装饰色条
    add_decorative_bar(slide, PRIMARY, 'top')
    add_decorative_bar(slide, ACCENT, 'bottom')
    
    # 标题旁边的图标
    add_icon_placeholder(slide, Inches(0.5), Inches(0.5), Inches(0.6), icon_emoji)
    
    # 标题
    title = slide.shapes.title
    title.text = title_text
    title.left = Inches(1.3)
    title.top = Inches(0.5)
    style_title(title)
    
    # 内容
    body = slide.placeholders[1]
    body.top = Inches(1.5)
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
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # 空白布局
    
    # 背景色块
    bg_shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        0, 0, Inches(13.333), Inches(7.5)
    )
    bg_shape.fill.solid()
    bg_shape.fill.fore_color.rgb = RGBColor(0xF8, 0xF9, 0xFA)
    bg_shape.line.fill.background()
    
    # 顶部装饰条
    top_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        0, 0, Inches(13.333), Inches(2)
    )
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = PRIMARY
    top_bar.line.fill.background()
    
    # 底部装饰条
    bottom_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        0, Inches(6.5), Inches(13.333), Inches(1)
    )
    bottom_bar.fill.solid()
    bottom_bar.fill.fore_color.rgb = ACCENT
    bottom_bar.line.fill.background()
    
    # 大虾图标
    add_icon_placeholder(slide, Inches(5.8), Inches(2.5), Inches(1.7), "🦐")
    
    # 标题
    title_box = slide.shapes.add_textbox(Inches(1), Inches(0.5), Inches(11.333), Inches(1.2))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = "OpenClaw 养虾经验分享"
    p.font.size = Pt(54)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)
    p.alignment = PP_ALIGN.CENTER
    
    # 副标题
    subtitle_box = slide.shapes.add_textbox(Inches(2), Inches(4.5), Inches(9.333), Inches(1.5))
    tf = subtitle_box.text_frame
    p = tf.paragraphs[0]
    p.text = "从 AI Agent 到自进化系统\n\n康康 & KK  •  2026-03-10"
    p.font.size = Pt(24)
    p.font.color.rgb = TEXT_DARK
    p.alignment = PP_ALIGN.CENTER
    
    # 幻灯片 2: 什么是 OpenClaw
    content = [
        "🤖 一个开源的 AI Agent 基础设施",
        "",
        ("✨ 支持多种 AI 模型", 1),
        ("Claude、GPT、Gemini、DeepSeek 等", 2),
        "",
        ("📱 跨平台消息接入", 1),
        ("飞书、Discord、Telegram、微信等", 2),
        "",
        ("🛠️ 技能系统（Skills）", 1),
        ("可扩展的能力模块", 2),
        "",
        ("⏰ Cron 定时任务", 1),
        ("让 AI 主动工作", 2),
    ]
    add_content_slide_with_design(prs, "什么是 OpenClaw？", content, "🤖")
    
    # 幻灯片 3: 为什么叫"养虾"
    content = [
        "🦐 OpenClaw = Open + Claw（虾钳）",
        "",
        "💡 AI Agent 像虾一样需要「养」",
        "",
        ("🍽️ 喂食", 1),
        ("提供知识和技能", 2),
        "",
        ("🏠 环境", 1),
        ("配置工作空间和权限", 2),
        "",
        ("🌱 成长", 1),
        ("通过 Cron 任务自我进化", 2),
        "",
        "🤝 不是一次性工具，而是长期共生的伙伴",
    ]
    add_content_slide_with_design(prs, "为什么叫「养虾」？", content, "🦐")
    
    # 幻灯片 4: 核心架构
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_decorative_bar(slide, PRIMARY, 'top')
    add_decorative_bar(slide, ACCENT, 'bottom')
    add_icon_placeholder(slide, Inches(0.5), Inches(0.5), Inches(0.6), "🏗️")
    
    # 标题
    title_box = slide.shapes.add_textbox(Inches(1.3), Inches(0.5), Inches(10), Inches(0.8))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = "核心架构"
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = PRIMARY
    
    # 三个架构模块
    modules = [
        ("📁 Workspace", "工作空间", ["SOUL.md", "MEMORY.md", "memory/*.md"], Inches(1)),
        ("🛠️ Skills", "技能系统", ["ClawHub", "可安装", "可定制"], Inches(5)),
        ("⏰ Cron", "定时任务", ["主动工作", "自我进化", "定期报告"], Inches(9)),
    ]
    
    for emoji_title, subtitle, items, left in modules:
        # 模块背景
        add_accent_box(slide, left, Inches(2), Inches(3.5), Inches(4.5), SECONDARY)
        
        # 模块标题
        title_box = slide.shapes.add_textbox(left + Inches(0.2), Inches(2.2), Inches(3.1), Inches(0.6))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = emoji_title
        p.font.size = Pt(28)
        p.font.bold = True
        p.font.color.rgb = PRIMARY
        
        # 副标题
        subtitle_box = slide.shapes.add_textbox(left + Inches(0.2), Inches(2.8), Inches(3.1), Inches(0.4))
        tf = subtitle_box.text_frame
        p = tf.paragraphs[0]
        p.text = subtitle
        p.font.size = Pt(16)
        p.font.color.rgb = TEXT_LIGHT
        
        # 列表项
        for i, item in enumerate(items):
            item_box = slide.shapes.add_textbox(
                left + Inches(0.3), 
                Inches(3.5 + i * 0.5), 
                Inches(2.9), 
                Inches(0.4)
            )
            tf = item_box.text_frame
            p = tf.paragraphs[0]
            p.text = f"• {item}"
            p.font.size = Pt(14)
            p.font.color.rgb = TEXT_DARK
    
    # 幻灯片 5: 我的养虾实践
    content = [
        "🎭 身份设定：KK - 富有理想的产品经理 AI",
        ("理性与感性并存", 1),
        ("对世界充满好奇", 1),
        ("高尚的价值观", 1),
        "",
        "🔄 自进化系统",
        ("08:00 - 收集 GitHub AI 动态", 1),
        ("08:30 - 分析并生成升级建议", 1),
        ("09:00 - 发送日报", 1),
        "",
        "📈 预期能力提升",
        ("效率 +40%  |  能力 +50%  |  安全 +20%", 1),
    ]
    add_content_slide_with_design(prs, "我的养虾实践", content, "🎭")
    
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
    add_content_slide_with_design(prs, "Cron 定时任务", content, "⏰")
    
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
    add_content_slide_with_design(prs, "技能系统", content, "🛠️")
    
    # 幻灯片 8: 实战案例
    content = [
        "🎯 目标：每天自动追踪 AI 技术趋势",
        "",
        "📥 步骤 1：收集数据（08:00）",
        ("爬取 GitHub Trending", 1),
        ("分析 5,000+ AI Agent 项目", 1),
        "",
        "🔍 步骤 2：分析评估（08:30）",
        ("识别技术趋势", 1),
        ("生成升级建议", 1),
        "",
        "📨 步骤 3：发送报告（09:00）",
        ("通过飞书发送精选日报", 1),
        ("包含核心发现和行动建议", 1),
    ]
    add_content_slide_with_design(prs, "实战案例：GitHub AI 日报", content, "📊")
    
    # 幻灯片 9: 今天的发现
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_decorative_bar(slide, PRIMARY, 'top')
    add_decorative_bar(slide, ACCENT, 'bottom')
    add_icon_placeholder(slide, Inches(0.5), Inches(0.5), Inches(0.6), "🔥")
    
    # 标题
    title_box = slide.shapes.add_textbox(Inches(1.3), Inches(0.5), Inches(10), Inches(0.8))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = "今天的发现（2026-03-10）"
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = PRIMARY
    
    # 五个发现卡片
    discoveries = [
        ("🔌", "MCP 协议生态爆发", "400+ 标准化服务"),
        ("🖥️", "Computer-Use 成熟", "控制完整桌面"),
        ("🤝", "Multi-Agent 协作", "Swarm 模式"),
        ("🔒", "本地化趋势", "隐私保护优先"),
        ("🎯", "垂直领域专业化", "深度应用落地"),
    ]
    
    for i, (emoji, title, desc) in enumerate(discoveries):
        row = i // 3
        col = i % 3
        left = Inches(1 + col * 4)
        top = Inches(2 + row * 2.3)
        
        # 卡片背景
        add_accent_box(slide, left, top, Inches(3.5), Inches(1.8), SECONDARY)
        
        # Emoji
        emoji_box = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.1), Inches(0.8), Inches(0.8))
        tf = emoji_box.text_frame
        p = tf.paragraphs[0]
        p.text = emoji
        p.font.size = Pt(40)
        p.alignment = PP_ALIGN.CENTER
        
        # 标题
        title_box = slide.shapes.add_textbox(left + Inches(1.1), top + Inches(0.3), Inches(2.2), Inches(0.5))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = PRIMARY
        
        # 描述
        desc_box = slide.shapes.add_textbox(left + Inches(1.1), top + Inches(0.9), Inches(2.2), Inches(0.7))
        tf = desc_box.text_frame
        p = tf.paragraphs[0]
        p.text = desc
        p.font.size = Pt(12)
        p.font.color.rgb = TEXT_LIGHT
    
    # 幻灯片 10: 养虾心得
    content = [
        "🎭 给 AI 一个清晰的身份",
        ("定义价值观、性格、使命", 1),
        "",
        "🧠 建立记忆系统",
        ("MEMORY.md + 每日日志", 1),
        ("时效性标记，定期验证", 1),
        "",
        "⏰ 设置定时任务",
        ("让 AI 主动工作", 1),
        "",
        "🛠️ 按需安装技能",
        ("保持精简高效", 1),
        "",
        "🛡️ 建立安全边界",
        ("核心价值观不可动摇", 1),
    ]
    add_content_slide_with_design(prs, "养虾心得 💡", content, "💡")
    
    # 幻灯片 11: 未来展望
    content = [
        "🔌 MCP 集成",
        ("接入 400+ 标准化服务", 1),
        ("能力扩展 +30%", 1),
        "",
        "🤝 Multi-Agent 协作",
        ("多个 AI 共同完成任务", 1),
        ("效率提升 +20%", 1),
        "",
        "🎯 垂直领域深耕",
        ("产品经理 AI 专业化", 1),
        ("能力扩展 +40%", 1),
        "",
        "🔒 本地优先",
        ("隐私保护和数据安全", 1),
    ]
    add_content_slide_with_design(prs, "未来展望", content, "🚀")
    
    # 幻灯片 12: 结束页
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    # 背景渐变效果（用两个色块模拟）
    bg1 = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        0, 0, Inches(13.333), Inches(3.75)
    )
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = PRIMARY
    bg1.line.fill.background()
    
    bg2 = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        0, Inches(3.75), Inches(13.333), Inches(3.75)
    )
    bg2.fill.solid()
    bg2.fill.fore_color.rgb = ACCENT
    bg2.line.fill.background()
    
    # 大虾图标
    add_icon_placeholder(slide, Inches(5.8), Inches(1.5), Inches(1.7), "🦐")
    
    # 感谢文字
    thanks_box = slide.shapes.add_textbox(Inches(2), Inches(3.5), Inches(9.333), Inches(1))
    tf = thanks_box.text_frame
    p = tf.paragraphs[0]
    p.text = "谢谢！🙏"
    p.font.size = Pt(54)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)
    p.alignment = PP_ALIGN.CENTER
    
    # 副标题
    subtitle_box = slide.shapes.add_textbox(Inches(2), Inches(4.8), Inches(9.333), Inches(2))
    tf = subtitle_box.text_frame
    p = tf.paragraphs[0]
    p.text = "OpenClaw：不只是工具，而是共生体\n\n开始你的养虾之旅：\n🌐 https://openclaw.ai\n🏪 https://clawhub.com"
    p.font.size = Pt(18)
    p.font.color.rgb = RGBColor(255, 255, 255)
    p.alignment = PP_ALIGN.CENTER
    p.line_spacing = 1.5
    
    # 保存
    output_path = '/Users/mcdadmin/.openclaw/workspace/OpenClaw养虾经验分享_豪华版.pptx'
    prs.save(output_path)
    print(f"✅ 豪华版 PPT 已生成：{output_path}")
    return output_path

if __name__ == '__main__':
    create_presentation()
