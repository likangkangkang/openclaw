#!/usr/bin/env python3
"""
设备贴码流程 PPT v5
封面：左白右图布局，金黄L形角落装饰，品牌红底部信息条
内容：4步流程卡片
"""

import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import io

# ── 品牌色 ──────────────────────────────────────────────
MC_RED    = RGBColor(0xDA, 0x02, 0x1A)   # 麦当劳红
MC_GOLD   = RGBColor(0xFF, 0xBC, 0x0D)   # 麦当劳金黄
MC_WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
MC_BLACK  = RGBColor(0x1A, 0x1A, 0x1A)
MC_GRAY   = RGBColor(0x5A, 0x5A, 0x5A)
MC_LGRAY  = RGBColor(0xF5, 0xF5, 0xF5)
STEP_COLORS = [
    RGBColor(0xDA, 0x02, 0x1A),  # 红
    RGBColor(0xFF, 0xBC, 0x0D),  # 金
    RGBColor(0x00, 0x7A, 0xC2),  # 蓝
    RGBColor(0x00, 0x9A, 0x44),  # 绿
]

# ── 幻灯片尺寸 (16:9, 33.87cm x 19.05cm) ──────────────
SW = Inches(13.33)
SH = Inches(7.5)

OUTPUT = '/Users/mcdadmin/.openclaw/workspace/output/device_qrcode_flow_v5.pptx'

# ── 素材路径 ────────────────────────────────────────────
ASSETS_DIR = '/Users/mcdadmin/.openclaw/workspace/agents/xiaoye-ppt/assets'
COVER_PPT_DIR = os.path.join(ASSETS_DIR, 'cover-ppt')
PHOTOS_DIR = os.path.join(ASSETS_DIR, 'photos')
INBOUND_DIR = '/Users/mcdadmin/.openclaw/media/inbound'

def find_cover_photo():
    """找封面右侧图片 - 优先找餐厅/设备场景图"""
    candidates = []
    
    # 先找 cover-ppt 目录里的 slide0_img0 (原始封面右侧图)
    p = os.path.join(COVER_PPT_DIR, 'slide0_img0.png')
    if os.path.exists(p):
        return p
    
    # 找 photos 目录
    if os.path.exists(PHOTOS_DIR):
        for f in sorted(os.listdir(PHOTOS_DIR)):
            if f.lower().endswith(('.png', '.jpg', '.jpeg')):
                candidates.append(os.path.join(PHOTOS_DIR, f))
    
    # 找 inbound 目录里的图片
    if os.path.exists(INBOUND_DIR):
        for f in sorted(os.listdir(INBOUND_DIR)):
            if f.lower().endswith(('.png', '.jpg', '.jpeg')) and 'template' not in f.lower():
                candidates.append(os.path.join(INBOUND_DIR, f))
    
    return candidates[0] if candidates else None

def find_logo():
    """找麦当劳 logo"""
    # cover-ppt 里的 slide0_img5 通常是 logo
    p = os.path.join(COVER_PPT_DIR, 'slide0_img5.png')
    if os.path.exists(p):
        return p
    # 找其他 logo
    for d in [COVER_PPT_DIR, PHOTOS_DIR, INBOUND_DIR]:
        if not os.path.exists(d):
            continue
        for f in os.listdir(d):
            if 'logo' in f.lower() and f.lower().en(('.png', '.jpg')):
                return os.path.join(d, f)
    return None

def add_shape(slide, left, top, width, height, fill_color=None, line_color=None, line_width=None):
    """添加矩形"""
    from pptx.util import Pt
    shape = slide.shapes.add_shape(
        1,  # MSO_SHAPE_TYPE.RECTANGLE
        left, top, width, height
    )
    shape.line.fill.background()
    if fill_color:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()
    if line_color:
        shape.line.color.rgb = line_color
        if line_width:
            shape.line.width = line_width
    else:
        shape.line.fill.background()
    return shape

def add_text_box(slide, text, left, top, width, height,
                 font_size=18, bold=False, color=MC_BLACK,
                 align=PP_ALIGN.LEFT, wrap=True, font_name='Microsoft YaHei'):
    from pptx.util import Pt
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font_name
    return txBox

def build_cover(prs, cover_photo_path, logo_path):
    """封面页：左白右图，金黄L形角落，品牌红底部信息条"""
    slide_layout = prs.slide_layouts[6]  # blank
    slide = prs.slides.add_slide(slide_layout)
    
    W = SW
    H = SH
    
    # ── 背景白色 ──────────────────────────────────────────
    bg = add_shape(slide, 0, 0, W, H, fill_color=MC_WHITE)
    
    # ── 右侧图片区域 (右55%) ──────────────────────────────
    photo_left = int(W * 0.45)
    photo_width = W - photo_left
    
    if cover_photo_path and os.path.exists(cover_photo_path):
        try:
            slide.shapes.add_picture(
                cover_photo_path,
                photo_left, 0, photo_width, H
            )
        except Exception as e:
            print(f"  Warning: could not add cover photo: {e}")
            # 用金色矩形代替
            add_shape(slide, photo_left, 0, photo_width, H, fill_color=MC_GOLD)
    else:
        # 用渐变色矩形代替
        add_shape(slide, photo_left, 0, photo_width, H, fill_color=RGBColor(0xE8, 0xE8, 0xE8))
    
    # ── 金黄 L 形角落装饰（左上角）──────────────────────
    # L形 = 横条 + 竖条
    L_THICK = Inches(0.18)
    L_LONG_H = Inches(2.2)   # 横条长度
    L_LONG_V = Inches(1.8)   # 竖条长度
    
    # 横条（顶部）
    add_shape(slide, 0, 0, L_LONG_H, L_THICK, fill_color=MC_GOLD)
    # 竖条（左侧）
    add_shape(slide, 0, 0, L_THICK, L_LONG_V, fill_color=MC_GOLD)
    
    # ── 底部品牌红信息条 ──────────────────────────────────
    BAR_H = Inches(0.65)
    bar_top = H - BAR_H
    add_shape(slide, 0, bar_top, W, BAR_H, fill_color=MC_RED)
    
    # 底部信息条文字
    add_text_box(
        slide, "McDonald's China  |  IT Department  |  2026",
        Inches(0.3), bar_top + Inches(0.12),
        Inches(8), Inches(0.45),
        font_size=11, bold=False, color=MC_WHITE,
        align=PP_ALIGN.LEFT
    )
    
    # ── 左侧内容区 ────────────────────────────────────────
    content_left = Inches(0.45)
    content_width = Inches(5.5)
    
    # 副标题标签（小红色标签）
    label_top = Inches(1.5)
    label_h = Inches(0.32)
    label_w = Inches(1.8)
    add_shape(slide, content_left, label_top, label_w, label_h, fill_color=MC_RED)
    add_text_box(
        slide, "操作指引",
        content_left + Inches(0.1), label_top + Inches(0.03),
        label_w, label_h,
        font_size=11, bold=True, color=MC_WHITE,
        align=PP_ALIGN.LEFT
    )
    
    # 主标题
    title_top = label_top + label_h + Inches(0.2)
    add_text_box(
        slide, "设备贴码流程",
        content_left, title_top,
        content_width, Inches(1.0),
        font_size=36, bold=True, color=MC_BLACK,
        align=PP_ALIGN.LEFT
    )
    
    # 副标题
    sub_top = title_top + Inches(1.05)
    add_text_box(
        slide, "Device QR Code Labeling Process",
        content_left, sub_top,
        content_width, Inches(0.5),
        font_size=16, bold=False, color=MC_GRAY,
        align=PP_ALIGN.LEFT
    )
    
    # 分隔线
    line_top = sub_top + Inches(0.6)
    add_shape(slide, content_left, line_top, Inches(2.5), Inches(0.04), fill_color=MC_GOLD)
    
    # 说明文字
    desc_top = line_top + Inches(0.2)
    add_text_box(
        slide, "本文档介绍餐厅设备二维码贴码的标准操作流程，\n确保设备信息准确录入系统。",
        content_left, desc_top,
        content_width, Inches(0.9),
        font_size=12, bold=False, color=MC_GRAY,
        align=PP_ALIGN.LEFT
    )
    
    # Logo（如果有）
    if logo_path and os.path.exists(logo_path):
        try:
            logo_h = Inches(0.55)
            logo_w = Inches(1.2)
            slide.shapes.add_picture(
                logo_path,
                content_left,
                H - BAR_H - logo_h - Inches(0.2),
                logo_w, logo_h
            )
        except Exception as e:
            print(f"  Warning: could not add logo: {e}")
    
    return slide

def build_flow_slide(prs):
    """内容页：4步流程卡片"""
    slide_layout = prs.slide_layouts[6]  # blank
    slide = prs.slides.add_slide(slide_layout)
    
    W = SW
    H = SH
    
    # ── 背景 ──────────────────────────────────────────────
    add_shape(slide, 0, 0, W, H, fill_color=MC_LGRAY)
    
    # ── 顶部标题栏 ────────────────────────────────────────
    HEADER_H = Inches(1.0)
    add_shape(slide, 0, 0, W, HEADER_H, fill_color=MC_WHITE)
    
    # 顶部金色细线
    add_shape(slide, 0, 0, W, Inches(0.06), fill_color=MC_GOLD)
    
    # 标题文字
    add_text_box(
        slide, "设备贴码流程",
        Inches(0.5), Inches(0.15),
        Inches(8), Inches(0.6),
        font_size=24, bold=True, color=MC_BLACK,
        align=PP_ALIGN.LEFT
    )
    
    # 右侧步骤数
    add_text_box(
        slide, "4 个步骤",
        Inches(10.5), Inches(0.25),
        Inches(2.5), Inches(0.5),
        font_size=14, bold=False, color=MC_GRAY,
        align=PP_ALIGN.RIGHT
    )
    
    # ── 4步流程卡片 ───────────────────────────────────────
    steps = [
        {
            "num": "01",
            "title": "确认设备信息",
            "desc": "核对设备序列号、型号及所在位置，确保信息准确无误",
            "icon": "🔍",
            "detail": "• 检查设备铭牌\n• 记录序列号\n• 确认设备位置"
        },
        {
            "num": "02",
            "title": "生成二维码",
            "desc": "在系统中录入设备信息，生成对应的设备二维码标签",
            "icon": "📱",
            "detail": "• 登录管理系统\n• 填写设备信息\n• 生成并打印二维码"
        },
        {
            "num": "03",
            "title": "粘贴二维码",
            "desc": "将二维码标签粘贴至设备指定位置，确保清晰可扫描",
            "icon": "🏷️",
            "detail": "• 清洁粘贴表面\n• 对齐粘贴位置\n• 确保标签平整"
        },
        {
            "num": "04",
            "title": "验证确认",
            "desc": "使用手机扫描二维码，验证信息正确后完成贴码流程",
            "icon": "✅",
            "detail": "• 扫码验证信息\n• 拍照存档\n• 系统确认完成"
        },
    ]
    
    CARD_TOP = HEADER_H + Inches(0.3)
    CARD_H = H - CARD_TOP - Inches(0.4)
    CARD_MARGIN = Inches(0.25)
    CARD_W = (W - Inches(0.5) - CARD_MARGIN * 3) / 4
    
    for i, step in enumerate(steps):
        card_left = Inches(0.25) + i * (CARD_W + CARD_MARGIN)
        color = STEP_COLORS[i]
        
        # 卡片背景（白色圆角效果用矩形代替）
        card = add_shape(slide, card_left, CARD_TOP, CARD_W, CARD_H, fill_color=MC_WHITE)
        
        # 顶部色条
        add_shape(slide, card_left, CARD_TOP, CARD_W, Inches(0.08), fill_color=color)
        
        # 步骤编号背景圆（用矩形代替）
        num_size = Inches(0.7)
        num_left = card_left + (CARD_W - num_size) / 2
        num_top = CARD_TOP + Inches(0.25)
        add_shape(slide, num_left, num_top, num_size, num_size, fill_color=color)
        
        # 步骤编号文字
        add_text_box(
            slide, step["num"],
            num_left, num_top + Inches(0.1),
            num_size, num_size - Inches(0.1),
            font_size=20, bold=True, color=MC_WHITE,
            align=PP_ALIGN.CENTER
        )
        
        # 图标
        icon_top = num_top + num_size + Inches(0.15)
        add_text_box(
            slide, step["icon"],
            card_left, icon_top,
            CARD_W, Inches(0.5),
            font_size=22, bold=False, color=MC_BLACK,
            align=PP_ALIGN.CENTER
        )
        
        # 标题
        title_top = icon_top + Inches(0.5)
        add_text_box(
            slide, step["title"],
            card_left + Inches(0.1), title_top,
            CARD_W - Inches(0.2), Inches(0.55),
            font_size=14, bold=True, color=MC_BLACK,
            align=PP_ALIGN.CENTER
        )
        
        # 分隔线
        sep_top = title_top + Inches(0.6)
        sep_left = card_left + CARD_W * 0.2
        sep_w = CARD_W * 0.6
        add_shape(slide, sep_left, sep_top, sep_w, Inches(0.025), fill_color=color)
        
        # 描述
        desc_top = sep_top + Inches(0.12)
        add_text_box(
            slide, step["desc"],
            card_left + Inches(0.12), desc_top,
            CARD_W - Inches(0.24), Inches(0.85),
            font_size=10, bold=False, color=MC_GRAY,
            align=PP_ALIGN.CENTER
        )
        
        # 详细步骤
        detail_top = desc_top + Inches(0.9)
        add_text_box(
            slide, step["detail"],
            card_left + Inches(0.15), detail_top,
            CARD_W - Inches(0.3), CARD_H - (detail_top - CARD_TOP) - Inches(0.2),
            font_size=9, bold=False, color=MC_GRAY,
            align=PP_ALIGN.LEFT
        )
    
    # ── 流程箭头 ──────────────────────────────────────────
    arrow_y = CARD_TOP + CARD_H / 2 - Inches(0.05)
    for i in range(3):
        arrow_left = Inches(0.25) + (i + 1) * (CARD_W + CARD_MARGIN) - CARD_MARGIN + Inches(0.02)
        add_text_box(
            slide, "▶",
            arrow_left, arrow_y,
            CARD_MARGIN - Inches(0.04), Inches(0.3),
            font_size=12, bold=False, color=MC_GOLD,
            align=PP_ALIGN.CENTER
        )
    
    # ── 底部信息条 ────────────────────────────────────────
    FOOTER_H = Inches(0.35)
    footer_top = H - FOOTER_H
    add_shape(slide, 0, footer_top, W, FOOTER_H, fill_color=MC_RED)
    add_text_box(
        slide, "McDonald's China  |  IT Department  |  设备管理标准流程",
        Inches(0.3), footer_top + Inches(0.05),
        Inches(10), Inches(0.28),
        font_size=9, bold=False, color=MC_WHITE,
        align=PP_ALIGN.LEFT
    )
    
    return slide

def main():
    print("=== 生成设备贴码流程 PPT v5 ===")
    
    # 找素材
    cover_photo = find_cover_photo()
    logo = find_logo()
    print(f"封面图片: {cover_photo}")
    print(f"Logo: {logo}")
    
    # 创建 PPT
    prs = Presentation()
    prs.slide_width = SW
    prs.slide_height = SH
    
    # 封面页
    print("构建封面页...")
    build_cover(prs, cover_photo, logo)
    
    # 流程页
    print("构建流程页...")
    build_flow_slide(prs)
    
    # 保存
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    prs.save(OUTPUT)
    print(f"\n✅ 已保存: {OUTPUT}")
    print(f"   共 {len(prs.slides)} 页")

if __name__ == '__main__':
    main()
