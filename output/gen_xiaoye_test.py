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

SRC = '/Users/mcdadmin/.openclaw/media/inbound/IT-PPT_Template-2026_通用可分享版本---ee7c71e2-3834-4aa9-b385-2e29e9c585d9.pptx'
OUT = '/Users/mcdadmin/.openclaw/workspace/output/xiaoye_test.pptx'

prs = Presentation(SRC)
W = prs.slide_width   # 12192000 EMU
H = prs.slide_height  # 6858000 EMU

def pct(v, total):
    return Emu(int(v * total))

# 清空模版示例幻灯片（保留母版）
slide_ids = list(prs.slides._sldIdLst)
for sld_id in reversed(slide_ids):
    rId = sld_id.get(qn('r:id'))
    if rId:
        prs.part.drop_rel(rId)
    prs.slides._sldIdLst.remove(sld_id)

# 布局映射
layouts = {l.name: l for l in prs.slide_layouts}
print("可用布局：", list(layouts.keys()))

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
           align=PP_ALIGN.LEFT, font=FONT_CN):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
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

# ── 单页：单行标题布局 ──
layout = layouts.get('单行标题')
if layout is None:
    # fallback: 找包含"单行标题"的布局
    for name in layouts:
        if '单行标题' in name and 'Mockup' not in name and '空白' not in name and '薯条' not in name and '番茄' not in name and '芝麻' not in name:
            layout = layouts[name]
            print(f"使用布局：{name}")
            break

slide = prs.slides.add_slide(layout)

# 填充标题占位符
set_ph(slide, 0,
       '小野已就绪，可承接任意 PPT 任务',
       size=22, bold=True, color=MCD_WHITE,
       align=PP_ALIGN.LEFT, font=FONT_CN)

# ── 3个数据卡片 ──
cards = [
    ('14种',  '布局模版', '覆盖所有场景'),
    ('100%',  '品牌合规', '母版固定不变'),
    ('Duarte','设计原则', '视觉层级 × 留白 × 对比'),
]

# 内容区：top=15.3%H, height=76.6%H
content_top = pct(0.153, H)
content_h   = pct(0.766, H)

# 卡片尺寸：3列等宽，左右边距 2.7%W，列间距 2.7%W
margin = pct(0.027, W)
gap    = pct(0.027, W)
total_gap = margin * 2 + gap * 2
card_w = Emu((W - total_gap) // 3)
card_h = pct(0.58, H)
card_top = content_top + pct(0.08, H)  # 内容区内留白

for i, (num, label, sub) in enumerate(cards):
    x = margin + (card_w + gap) * i

    # 黑色卡片背景
    add_rect(slide, x, card_top, card_w, card_h, fill=MCD_BLACK)

    # 顶部金色装饰条
    add_rect(slide, x, card_top, card_w, Emu(27432), fill=MCD_GOLD)

    # 数字（层级1：金色大字）
    num_font = FONT_EN if num[0].isdigit() or num == 'Duarte' else FONT_CN
    add_tb(slide, num,
           x, card_top + pct(0.06, H),
           card_w, pct(0.20, H),
           size=44, bold=True, color=MCD_GOLD,
           align=PP_ALIGN.CENTER, font=num_font)

    # 标签（层级2：白色中字）
    add_tb(slide, label,
           x, card_top + pct(0.30, H),
           card_w, pct(0.12, H),
           size=15, bold=True, color=MCD_WHITE,
           align=PP_ALIGN.CENTER, font=FONT_CN)

    # 说明（层级3：浅灰小字）
    add_tb(slide, sub,
           x, card_top + pct(0.44, H),
           card_w, pct(0.12, H),
           size=11, bold=False, color=MCD_LGRAY,
           align=PP_ALIGN.CENTER, font=FONT_CN)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.save(OUT)
print(f"✅ 已保存：{OUT}")
print(f"   页数：{len(prs.slides)}")
