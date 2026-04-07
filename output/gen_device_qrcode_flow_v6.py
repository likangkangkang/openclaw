from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches
import os
import copy
from lxml import etree

# 品牌色
MCD_GOLD  = RGBColor(0xFF, 0xBC, 0x0D)
MCD_BLACK = RGBColor(0x00, 0x00, 0x00)
MCD_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
MCD_GRAY  = RGBColor(0x87, 0x87, 0x87)
CARD_BG   = RGBColor(0x11, 0x11, 0x11)
FONT_CN = '微软雅黑'
FONT_EN = 'Arial Black'

SRC = '/Users/mcdadmin/.openclaw/media/inbound/IT-PPT_Template-2026_通用可分享版本---ee7c71e2-3834-4aa9-b385-2e29e9c585d9.pptx'
COVER_IMG = '/Users/mcdadmin/.openclaw/workspace/agents/xiaoye-ppt/assets/materials4/slide16_cff0038b.png'
OUT = '/Users/mcdadmin/.openclaw/workspace/output/device_qrcode_flow_v6.pptx'

prs = Presentation(SRC)
W = prs.slide_width   # 12192000 EMU
H = prs.slide_height  # 6858000 EMU

def pct(v, total):
    return Emu(int(v * total))

# 清空模版示例幻灯片
slide_ids = list(prs.slides._sldIdLst)
for sld_id in reversed(slide_ids):
    rId = sld_id.get(qn('r:id'))
    if rId:
        prs.part.drop_rel(rId)
    prs.slides._sldIdLst.remove(sld_id)

layouts = {l.name: l for l in prs.slide_layouts}

def add_tb(slide, text, left, top, width, height,
           size=14, bold=False, color=MCD_WHITE,
           align=PP_ALIGN.LEFT, font=FONT_CN, wrap=True):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    r.font.name = font
    return tb

def add_rect(slide, left, top, width, height, fill=None, line=False):
    s = slide.shapes.add_shape(1, left, top, width, height)
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    else:
        s.fill.background()
    if not line:
        s.line.fill.background()
    return s

# ══════════════════════════════════════════
# 封面页
# ══════════════════════════════════════════
layout_name = '空白'
if layout_name not in layouts:
    layout_name = list(layouts.keys())[0]

cover = prs.slides.add_slide(layouts[layout_name])

# 全黑背景
add_rect(cover, Emu(0), Emu(0), W, H, fill=MCD_BLACK)

# 右侧封面图（全高，右半部分）
img_left = pct(0.48, W)
img_w = W - img_left
if os.path.exists(COVER_IMG):
    cover.shapes.add_picture(COVER_IMG, img_left, Emu(0), img_w, H)

# 左侧白色区域背景
add_rect(cover, Emu(0), Emu(0), pct(0.50, W), H, fill=MCD_WHITE)

# 金色 L 形装饰 - 顶部横条
add_rect(cover, Emu(0), Emu(0), pct(0.50, W), pct(0.012, H), fill=MCD_GOLD)
# 金色 L 形装饰 - 左侧竖条
add_rect(cover, Emu(0), Emu(0), pct(0.012, W), pct(0.35, H), fill=MCD_GOLD)

# 左侧文字区
text_left = pct(0.055, W)
text_w = pct(0.40, W)

# 主标题
add_tb(cover, '设备贴码流程',
       text_left, pct(0.30, H), text_w, pct(0.15, H),
       size=36, bold=True, color=MCD_BLACK,
       align=PP_ALIGN.LEFT, font=FONT_CN)

# 副标题
add_tb(cover, 'Device QR Code Labeling Process',
       text_left, pct(0.46, H), text_w, pct(0.08, H),
       size=14, bold=False, color=RGBColor(0x55, 0x55, 0x55),
       align=PP_ALIGN.LEFT, font=FONT_CN)

# 金色分隔线
add_rect(cover, text_left, pct(0.44, H), pct(0.18, W), pct(0.005, H), fill=MCD_GOLD)

# 部门/日期
add_tb(cover, 'IT 资产管理部  ·  2026',
       text_left, pct(0.56, H), text_w, pct(0.06, H),
       size=11, bold=False, color=RGBColor(0x88, 0x88, 0x88),
       align=PP_ALIGN.LEFT, font=FONT_CN)

# ══════════════════════════════════════════
# 内容页：4步流程卡片（深色主题）
# ══════════════════════════════════════════
content_slide = prs.slides.add_slide(layouts[layout_name])

# 全黑背景
add_rect(content_slide, Emu(0), Emu(0), W, H, fill=MCD_BLACK)

# 顶部金色细条：高度 2.59%H ≈ 178000 EMU
gold_bar_h = Emu(178000)
add_rect(content_slide, Emu(0), Emu(0), W, gold_bar_h, fill=MCD_GOLD)

# 标题文字：从 top 4.2%H 开始，金色，微软雅黑 Bold 22pt
title_top = pct(0.042, H)
add_tb(content_slide, '设备贴码流程分4步，全程可追溯',
       pct(0.027, W), title_top, pct(0.946, W), pct(0.09, H),
       size=22, bold=True, color=MCD_GOLD,
       align=PP_ALIGN.LEFT, font=FONT_CN)

# 内容区从 top 15.35%H 开始
content_top = pct(0.1535, H)
content_h   = pct(0.80, H)
content_left = pct(0.027, W)
content_w    = pct(0.946, W)

steps = [
    ("01", "设备登记",   "录入设备信息，生成唯一资产编号"),
    ("02", "生成二维码", "系统自动生成含资产编号的二维码"),
    ("03", "打印贴码",   "打印标签并粘贴至设备指定位置"),
    ("04", "扫码验证",   "扫码确认绑定成功，录入系统存档"),
]

# 4列横排
col_gap = pct(0.018, W)
card_w  = (content_w - col_gap * 3) // 4
card_h  = pct(0.68, H)

for i, (num, title, desc) in enumerate(steps):
    x = content_left + i * (card_w + col_gap)
    y = content_top

    # 卡片背景 #111111
    add_rect(content_slide, x, y, card_w, card_h, fill=CARD_BG)

    # 卡片顶部金色横条（4px ≈ 45720 EMU）
    add_rect(content_slide, x, y, card_w, Emu(45720), fill=MCD_GOLD)

    # 金色大序号
    num_top = y + pct(0.08, card_h)
    add_tb(content_slide, num,
           x + pct(0.08, card_w), num_top,
           pct(0.84, card_w), pct(0.28, card_h),
           size=40, bold=True, color=MCD_GOLD,
           align=PP_ALIGN.LEFT, font=FONT_EN)

    # 白色标题
    title_y = y + pct(0.38, card_h)
    add_tb(content_slide, title,
           x + pct(0.08, card_w), title_y,
           pct(0.84, card_w), pct(0.22, card_h),
           size=16, bold=True, color=MCD_WHITE,
           align=PP_ALIGN.LEFT, font=FONT_CN)

    # 灰色描述
    desc_y = y + pct(0.60, card_h)
    add_tb(content_slide, desc,
           x + pct(0.08, card_w), desc_y,
           pct(0.84, card_w), pct(0.34, card_h),
           size=11, bold=False, color=MCD_GRAY,
           align=PP_ALIGN.LEFT, font=FONT_CN)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.save(OUT)
print(f"Saved: {OUT}")
