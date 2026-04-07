"""
小野 PPT 生成脚本 v2 - 修复标题问题
"""
from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
import os

TEMPLATE = "/Users/mcdadmin/.openclaw/media/inbound/IT-PPT_Template-2026_通用可分享版本---ee7c71e2-3834-4aa9-b385-2e29e9c585d9.pptx"
OUT_DIR  = "/Users/mcdadmin/.openclaw/workspace/output"
os.makedirs(OUT_DIR, exist_ok=True)

MCD_RED  = RGBColor(0xDA, 0x02, 0x1A)
MCD_GOLD = RGBColor(0xFF, 0xBC, 0x0D)
BLACK    = RGBColor(0x00, 0x00, 0x00)
WHITE    = RGBColor(0xFF, 0xFF, 0xFF)
GRAY_CC  = RGBColor(0xCC, 0xCC, 0xCC)
DARK_BG  = RGBColor(0x1A, 0x1A, 0x1A)
FONT     = "微软雅黑"


def remove_all_slides(prs):
    sldIdLst = prs.slides._sldIdLst
    for sldId in list(sldIdLst):
        rId = sldId.get(qn('r:id'))
        sldIdLst.remove(sldId)
        prs.part.drop_rel(rId)
    print(f"  Slides after removal: {len(prs.slides)}")


def set_title(slide, text):
    """Fill title placeholder idx=0; fallback to textbox if missing."""
    for ph in slide.placeholders:
        if ph.placeholder_format.idx == 0:
            ph.text = text
            tf = ph.text_frame
            for para in tf.paragraphs:
                for run in para.runs:
                    run.font.bold  = True
                    run.font.size  = Pt(22)
                    run.font.color.rgb = WHITE
                    run.font.name  = FONT
            print(f"  ✅ Title via ph idx=0: '{text}'")
            return
    # fallback: red bg rect + textbox
    print(f"  ⚠️  Fallback textbox title: '{text}'")
    left   = Emu(334962)
    top    = Emu(288000)
    width  = Emu(11522075)
    height = Emu(503824)
    bg = slide.shapes.add_shape(1, left, top, width, height)
    bg.fill.solid(); bg.fill.fore_color.rgb = MCD_RED
    bg.line.fill.background()
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame; tf.word_wrap = False
    p  = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
    run = p.add_run(); run.text = text
    run.font.bold = True; run.font.size = Pt(22)
    run.font.color.rgb = WHITE; run.font.name = FONT


def add_card(slide, left, top, width, height, big_text, label1, label2):
    """Black card with gold big number + white labels."""
    bg = slide.shapes.add_shape(1, left, top, width, height)
    bg.fill.solid(); bg.fill.fore_color.rgb = BLACK
    bg.line.fill.background()

    # gold big number
    tb = slide.shapes.add_textbox(left, top + Emu(int(height * 0.08)), width, Emu(int(height * 0.42)))
    p  = tb.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r  = p.add_run(); r.text = big_text
    r.font.bold = True; r.font.size = Pt(54)
    r.font.color.rgb = MCD_GOLD; r.font.name = FONT

    # label1
    tb1 = slide.shapes.add_textbox(left, top + Emu(int(height * 0.52)), width, Emu(int(height * 0.22)))
    p1  = tb1.text_frame.paragraphs[0]; p1.alignment = PP_ALIGN.CENTER
    r1  = p1.add_run(); r1.text = label1
    r1.font.bold = True; r1.font.size = Pt(16)
    r1.font.color.rgb = WHITE; r1.font.name = FONT

    # label2
    tb2 = slide.shapes.add_textbox(left, top + Emu(int(height * 0.74)), width, Emu(int(height * 0.22)))
    p2  = tb2.text_frame.paragraphs[0]; p2.alignment = PP_ALIGN.CENTER
    r2  = p2.add_run(); r2.text = label2
    r2.font.size = Pt(12); r2.font.color.rgb = WHITE; r2.font.name = FONT


def add_flow_step(slide, left, top, width, height, num_text, title, desc):
    """Dark card with gold number strip, white title, gray desc."""
    # dark bg
    bg = slide.shapes.add_shape(1, left, top, width, height)
    bg.fill.solid(); bg.fill.fore_color.rgb = DARK_BG
    bg.line.fill.background()

    # gold number strip
    num_w = Emu(int(width * 0.22))
    nb = slide.shapes.add_shape(1, left, top, num_w, height)
    nb.fill.solid(); nb.fill.fore_color.rgb = MCD_GOLD
    nb.line.fill.background()

    # number text (vertically centered via top padding)
    tb_n = slide.shapes.add_textbox(left, top, num_w, height)
    tf_n = tb_n.text_frame; tf_n.word_wrap = False
    p_n  = tf_n.paragraphs[0]; p_n.alignment = PP_ALIGN.CENTER
    p_n.space_before = Pt(max(0, (height.pt - 36) / 2.8))
    r_n  = p_n.add_run(); r_n.text = num_text
    r_n.font.bold = True; r_n.font.size = Pt(32)
    r_n.font.color.rgb = BLACK; r_n.font.name = FONT

    # text area
    pad      = Emu(int(width * 0.04))
    tx_left  = left + num_w + pad
    tx_width = width - num_w - pad * 2

    tb_t = slide.shapes.add_textbox(tx_left, top + Emu(int(height * 0.12)), tx_width, Emu(int(height * 0.35)))
    p_t  = tb_t.text_frame.paragraphs[0]
    r_t  = p_t.add_run(); r_t.text = title
    r_t.font.bold = True; r_t.font.size = Pt(16)
    r_t.font.color.rgb = WHITE; r_t.font.name = FONT

    tb_d = slide.shapes.add_textbox(tx_left, top + Emu(int(height * 0.50)), tx_width, Emu(int(height * 0.42)))
    tb_d.text_frame.word_wrap = True
    p_d  = tb_d.text_frame.paragraphs[0]
    r_d  = p_d.add_run(); r_d.text = desc
    r_d.font.size = Pt(11); r_d.font.color.rgb = GRAY_CC; r_d.font.name = FONT


# ─────────────────────────────────────────────
# Task 1: 上岗测试页
# ─────────────────────────────────────────────
print("=== Task 1: 上岗测试页 ===")
prs1 = Presentation(TEMPLATE)
layouts1 = {l.name: l for l in prs1.slide_layouts}
remove_all_slides(prs1)

slide1 = prs1.slides.add_slide(layouts1['单行标题'])
print("  Placeholders:", [(ph.placeholder_format.idx, ph.name) for ph in slide1.placeholders])
set_title(slide1, "小野已就绪，可承接任意 PPT 任务")

# Content area from layout ph idx=1: pos=(334963,1052514), size=(11522075,5256212)
CL = Emu(334963); CT = Emu(1052514); CW = Emu(11522075); CH = Emu(5256212)
gap    = Emu(int(CW * 0.03))
card_w = Emu(int((CW - gap * 4) / 3))
card_h = Emu(int(CH * 0.75))
card_top = CT + Emu(int((CH - card_h) / 2))

cards = [
    ("14种",   "布局模版", "覆盖所有场景"),
    ("100%",   "品牌合规", "母版固定不变"),
    ("Duarte", "设计原则", "视觉层级×留白×对比"),
]
for i, (big, l1, l2) in enumerate(cards):
    cx = CL + gap + i * (card_w + gap)
    add_card(slide1, cx, card_top, card_w, card_h, big, l1, l2)

out1 = f"{OUT_DIR}/xiaoye_test_v2.pptx"
prs1.save(out1)
print(f"  ✅ Saved: {out1}")


# ─────────────────────────────────────────────
# Task 2: 设备贴码流程页
# ─────────────────────────────────────────────
print("\n=== Task 2: 设备贴码流程页 ===")
prs2 = Presentation(TEMPLATE)
layouts2 = {l.name: l for l in prs2.slide_layouts}
remove_all_slides(prs2)

slide2 = prs2.slides.add_slide(layouts2['单行标题'])
print("  Placeholders:", [(ph.placeholder_format.idx, ph.name) for ph in slide2.placeholders])
set_title(slide2, "设备贴码流程分4步，全程可追溯")

CL = Emu(334963); CT = Emu(1052514); CW = Emu(11522075); CH = Emu(5256212)
col_gap = Emu(int(CW * 0.025))
row_gap = Emu(int(CH * 0.04))
cell_w  = Emu(int((CW - col_gap * 3) / 2))
cell_h  = Emu(int((CH - row_gap * 3) / 2))

steps = [
    ("01", "设备登记",   "录入设备信息，生成唯一资产编号"),
    ("02", "生成二维码", "系统自动生成含资产编号的二维码"),
    ("03", "打印贴码",   "打印标签并粘贴至设备指定位置"),
    ("04", "扫码验证",   "扫码确认绑定成功，录入系统存档"),
]
for i, (num, title, desc) in enumerate(steps):
    col = i % 2
    row = i // 2
    cx = CL + col_gap + col * (cell_w + col_gap)
    cy = CT + row_gap + row * (cell_h + row_gap)
    add_flow_step(slide2, cx, cy, cell_w, cell_h, num, title, desc)

out2 = f"{OUT_DIR}/device_qrcode_flow_v2.pptx"
prs2.save(out2)
print(f"  ✅ Saved: {out2}")

print("\n✅ Done.")
