from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
import os

# 品牌色
MCD_GOLD  = RGBColor(0xFF, 0xBC, 0x0D)
MCD_RED   = RGBColor(0xDB, 0x00, 0x05)
MCD_BLACK = RGBColor(0x00, 0x00, 0x00)
MCD_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
MCD_GRAY  = RGBColor(0x87, 0x87, 0x87)
MCD_LGRAY = RGBColor(0xBE, 0xBE, 0xBE)
FONT_CN = '微软雅黑'
FONT_EN = 'Calibri'
FONT_EN_TITLE = 'Arial Black'

SRC = '/Users/mcdadmin/.openclaw/media/inbound/IT-PPT_Template-2026_通用可分享版本---ee7c71e2-3834-4aa9-b385-2e29e9c585d9.pptx'
OUT = '/Users/mcdadmin/.openclaw/workspace/output/device_qrcode_flow.pptx'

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

def set_ph(slide, idx, text, size=None, bold=None, color=None, align=None, font=None):
    for ph in slide.placeholders:
        if ph.placeholder_format.idx == idx:
            tf = ph.text_frame
            tf.clear()
            p = tf.paragraphs[0]
            if align:
                p.alignment = align
            r = p.add_run()
            r.text = text
            if size:
                r.font.size = Pt(size)
            if bold is not None:
                r.font.bold = bold
            if color:
                r.font.color.rgb = color
            if font:
                r.font.name = font
            return

def add_tb(slide, text, left, top, width, height,
           size=14, bold=False, color=MCD_BLACK,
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

def add_rect(slide, left, top, width, height, fill=None, line_color=None):
    s = slide.shapes.add_shape(1, left, top, width, height)
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    else:
        s.fill.background()
    if line_color:
        s.line.color.rgb = line_color
        s.line.width = Emu(9144)
    else:
        s.line.fill.background()
    return s

# ── 添加「单行标题」布局页 ──
layout_name = '单行标题'
slide = prs.slides.add_slide(layouts[layout_name])

# 填充标题
set_ph(slide, 0, '设备贴码流程分4步，全程可追溯',
       size=22, bold=True, color=MCD_WHITE, font=FONT_CN)

# ── 内容区：2列 × 2行 流程卡片 ──
# 内容区起始：顶部约 15.3%H，底部约 92%H
content_top = pct(0.165, H)
content_h    = pct(0.76, H)
content_left = pct(0.027, W)
content_w    = pct(0.946, W)

# 卡片尺寸
col_gap  = pct(0.027, W)
row_gap  = pct(0.03, H)
card_w   = (content_w - col_gap) // 2
card_h   = (content_h - row_gap) // 2

steps = [
    ("01", "设备登记",   "录入设备信息，生成唯一资产编号"),
    ("02", "生成二维码", "系统自动生成含资产编号的二维码"),
    ("03", "打印贴码",   "打印标签并粘贴至设备指定位置"),
    ("04", "扫码验证",   "扫码确认绑定成功，录入系统存档"),
]

for i, (num, title, desc) in enumerate(steps):
    col = i % 2
    row = i // 2
    x = content_left + col * (card_w + col_gap)
    y = content_top  + row * (card_h + row_gap)

    # 卡片背景（白色 + 浅灰边框）
    add_rect(slide, x, y, card_w, card_h,
             fill=MCD_WHITE, line_color=MCD_LGRAY)

    # 金色序号块（左侧竖条）
    num_block_w = pct(0.065, W)
    add_rect(slide, x, y, num_block_w, card_h, fill=MCD_GOLD)

    # 序号文字（黑色，居中）
    add_tb(slide, num,
           x, y + pct(0.3, card_h),
           num_block_w, pct(0.4, card_h),
           size=20, bold=True, color=MCD_BLACK,
           align=PP_ALIGN.CENTER, font=FONT_EN_TITLE)

    # 步骤名（黑色粗体）
    text_x = x + num_block_w + pct(0.02, W)
    text_w = card_w - num_block_w - pct(0.025, W)
    add_tb(slide, title,
           text_x, y + pct(0.18, card_h),
           text_w, pct(0.35, card_h),
           size=17, bold=True, color=MCD_BLACK,
           align=PP_ALIGN.LEFT, font=FONT_CN)

    # 步骤说明（灰色正文）
    add_tb(slide, desc,
           text_x, y + pct(0.52, card_h),
           text_w, pct(0.38, card_h),
           size=12, bold=False, color=MCD_GRAY,
           align=PP_ALIGN.LEFT, font=FONT_CN)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.save(OUT)
print(f"Saved: {OUT}")
