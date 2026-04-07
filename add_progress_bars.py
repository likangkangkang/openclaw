#!/usr/bin/env python3
"""
为 PPT 添加进度条和更丰富的视觉元素
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

def add_progress_bar(slide, left, top, width, height, percentage, color, label=""):
    """添加进度条"""
    # 背景条
    bg = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        left, top, width, height
    )
    bg.fill.solid()
    bg.fill.fore_color.rgb = RGBColor(0xE0, 0xE0, 0xE0)
    bg.line.fill.background()
    
    # 进度条
    progress_width = width * (percentage / 100)
    if progress_width > Inches(0.1):
        progress = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            left, top, progress_width, height
        )
        progress.fill.solid()
        progress.fill.fore_color.rgb = color
        progress.line.fill.background()
    
    # 标签
    if label:
        label_box = slide.shapes.add_textbox(left, top - Inches(0.3), width, Inches(0.25))
        tf = label_box.text_frame
        p = tf.paragraphs[0]
        p.text = label
        p.font.size = Pt(14)
        p.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    
    # 百分比
    pct_box = slide.shapes.add_textbox(left + width + Inches(0.1), top, Inches(0.8), height)
    tf = pct_box.text_frame
    p = tf.paragraphs[0]
    p.text = f"{percentage}%"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = color
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE

# 加载现有 PPT
prs = Presentation('/Users/mcdadmin/.openclaw/workspace/OpenClaw养虾经验分享_豪华版.pptx')

# 找到"我的养虾实践"页面（第5页，索引4）
slide = prs.slides[4]

# 在底部添加能力提升进度条
PRIMARY = RGBColor(0x1F, 0x77, 0xB4)
ACCENT = RGBColor(0xFF, 0x7F, 0x0E)
HIGHLIGHT = RGBColor(0x2E, 0xCC, 0x71)

add_progress_bar(slide, Inches(1.5), Inches(6), Inches(3.5), Inches(0.3), 40, PRIMARY, "效率提升")
add_progress_bar(slide, Inches(5.5), Inches(6), Inches(3.5), Inches(0.3), 50, ACCENT, "能力扩展")
add_progress_bar(slide, Inches(9.5), Inches(6), Inches(2.5), Inches(0.3), 20, HIGHLIGHT, "安全增强")

# 保存
output_path = '/Users/mcdadmin/.openclaw/workspace/OpenClaw养虾经验分享_终极版.pptx'
prs.save(output_path)
print(f"✅ 终极版 PPT 已生成：{output_path}")
