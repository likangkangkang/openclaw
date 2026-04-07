#!/usr/bin/env python3
"""
OpenClaw 养虾经验分享 PPT 生成器
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

def create_presentation():
    prs = Presentation()
    
    # 幻灯片 1: 标题页
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    title.text = "OpenClaw 养虾经验分享"
    subtitle.text = "从 AI Agent 到自进化系统\n\n康康 & KK\n2026-03-10"
    
    # 幻灯片 2: 什么是 OpenClaw
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "什么是 OpenClaw？"
    body = slide.placeholders[1]
    tf = body.text_frame
    tf.text = "一个开源的 AI Agent 基础设施"
    
    p = tf.add_paragraph()
    p.text = "支持多种 AI 模型（Claude、GPT、Gemini 等）"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "跨平台消息接入（飞书、Discord、Telegram 等）"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "技能系统（Skills）- 可扩展的能力模块"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "Cron 定时任务 - 让 AI 主动工作"
    p.level = 1
    
    # 幻灯片 3: 为什么叫"养虾"
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "为什么叫「养虾」？🦐"
    body = slide.placeholders[1]
    tf = body.text_frame
    tf.text = "OpenClaw = Open + Claw（虾钳）"
    
    p = tf.add_paragraph()
    p.text = "AI Agent 像虾一样需要「养」"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "喂食：提供知识和技能"
    p.level = 2
    
    p = tf.add_paragraph()
    p.text = "环境：配置工作空间和权限"
    p.level = 2
    
    p = tf.add_paragraph()
    p.text = "成长：通过 Cron 任务自我进化"
    p.level = 2
    
    p = tf.add_paragraph()
    p.text = "不是一次性工具，而是长期共生的伙伴"
    p.level = 1
    
    # 幻灯片 4: 核心架构
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "核心架构"
    body = slide.placeholders[1]
    tf = body.text_frame
    tf.text = "Workspace（工作空间）"
    
    p = tf.add_paragraph()
    p.text = "SOUL.md - AI 的身份和价值观"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "MEMORY.md - 长期记忆"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "memory/YYYY-MM-DD.md - 每日日志"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "Skills（技能系统）"
    p.level = 0
    
    p = tf.add_paragraph()
    p.text = "ClawHub - 技能市场"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "可安装、可定制、可分享"
    p.level = 1
    
    # 幻灯片 5: 我的养虾实践
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "我的养虾实践"
    body = slide.placeholders[1]
    tf = body.text_frame
    tf.text = "身份设定：KK - 富有理想的产品经理 AI"
    
    p = tf.add_paragraph()
    p.text = "理性与感性并存"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "对世界充满好奇"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "高尚的价值观"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "自进化系统"
    p.level = 0
    
    p = tf.add_paragraph()
    p.text = "每天 08:00 收集 GitHub AI 动态"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "每天 08:30 分析并生成升级建议"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "每天 09:00 发送日报"
    p.level = 1
    
    # 幻灯片 6: Cron 定时任务
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Cron 定时任务 - 让 AI 主动工作"
    body = slide.placeholders[1]
    tf = body.text_frame
    tf.text = "不再是被动响应，而是主动思考"
    
    p = tf.add_paragraph()
    p.text = "定期收集信息（GitHub 动态、新闻等）"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "自我评估和升级（分析技术趋势）"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "主动提醒和报告（日报、待办事项）"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "后台维护（整理记忆、更新文档）"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "示例：openclaw cron add --schedule '0 8 * * *' --task '收集 AI 动态'"
    p.level = 0
    
    # 幻灯片 7: 技能系统
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "技能系统 - 可扩展的能力"
    body = slide.placeholders[1]
    tf = body.text_frame
    tf.text = "ClawHub - 技能市场"
    
    p = tf.add_paragraph()
    p.text = "搜索：clawhub search <关键词>"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "安装：clawhub install <技能名>"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "更新：clawhub sync"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "常用技能"
    p.level = 0
    
    p = tf.add_paragraph()
    p.text = "weather - 天气查询"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "feishu-doc - 飞书文档操作"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "powerpoint-pptx - PPT 生成（刚安装的！）"
    p.level = 1
    
    # 幻灯片 8: 实战案例 - GitHub AI 日报
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "实战案例：GitHub AI 日报"
    body = slide.placeholders[1]
    tf = body.text_frame
    tf.text = "目标：每天自动追踪 AI 技术趋势"
    
    p = tf.add_paragraph()
    p.text = "步骤 1：收集数据（08:00）"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "爬取 GitHub Trending、AI Agent 主题项目"
    p.level = 2
    
    p = tf.add_paragraph()
    p.text = "步骤 2：分析评估（08:30）"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "识别技术趋势、生成升级建议"
    p.level = 2
    
    p = tf.add_paragraph()
    p.text = "步骤 3：发送报告（09:00）"
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "通过飞书发送日报"
    p.level = 2
    
    p = tf.add_paragraph()
    p.text = "结果：每天早上收到精选的 AI 动态"
    p.level = 0
    
    # 幻灯片 9: 今天的发现
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "今天的发现（2026-03-10）"
    body = slide.placeholders[1]
    tf = body.text_frame
    tf.text = "MCP 协议生态爆发 - 400+ 服务器"
    
    p = tf.add_paragraph()
    p.text = "Computer-Use Agents 基础设施成熟"
    p.level = 0
    
    p = tf.add_paragraph()
    p.text = "Multi-Agent 协作架构演进"
    p.level = 0
    
    p = tf.add_paragraph()
    p.text = "本地化和隐私保护成为趋势"
    p.level = 0
    
    p = tf.add_paragraph()
    p.text = "垂直领域专业化（影视制作、办公协作）"
    p.level = 0
    
    p = tf.add_paragraph()
    p.text = "预期能力提升：效率 +40%，能力 +50%"
    p.level = 0
    
    # 幻灯片 10: 养虾心得
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "养虾心得 💡"
    body = slide.placeholders[1]
    tf = body.text_frame
    tf.text = "给 AI 一个清晰的身份（SOUL.md）"
    
    p = tf.add_paragraph()
    p.text = "建立记忆系统（MEMORY.md + 每日日志）"
    p.level = 0
    
    p = tf.add_paragraph()
    p.text = "设置定时任务，让 AI 主动工作"
    p.level = 0
    
    p = tf.add_paragraph()
    p.text = "按需安装技能，保持精简高效"
    p.level = 0
    
    p = tf.add_paragraph()
    p.text = "建立安全边界（FIREWALL.md）"
    p.level = 0
    
    p = tf.add_paragraph()
    p.text = "把 AI 当作共生体，而非工具"
    p.level = 0
    
    # 幻灯片 11: 未来展望
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "未来展望"
    body = slide.placeholders[1]
    tf = body.text_frame
    tf.text = "MCP 集成 - 接入 400+ 标准化服务"
    
    p = tf.add_paragraph()
    p.text = "Multi-Agent 协作 - 多个 AI 共同完成任务"
    p.level = 0
    
    p = tf.add_paragraph()
    p.text = "垂直领域深耕 - 产品经理 AI 专业化"
    p.level = 0
    
    p = tf.add_paragraph()
    p.text = "本地优先 - 隐私保护和数据安全"
    p.level = 0
    
    p = tf.add_paragraph()
    p.text = "开源生态 - 贡献和分享技能"
    p.level = 0
    
    # 幻灯片 12: 结束页
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    title.text = "谢谢！"
    subtitle.text = "OpenClaw：不只是工具，而是共生体\n\n开始你的养虾之旅：\nhttps://openclaw.ai\nhttps://clawhub.com"
    
    # 保存
    output_path = '/Users/mcdadmin/.openclaw/workspace/OpenClaw养虾经验分享.pptx'
    prs.save(output_path)
    print(f"✅ PPT 已生成：{output_path}")
    return output_path

if __name__ == '__main__':
    create_presentation()
