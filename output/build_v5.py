#!/usr/bin/env python3
"""device_flow_v5.pptx - 设备贴码流程 4步流程页"""
import os, io, sys
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from PIL import Image

TEMPLATE = '/Users/mcdadmin/.openclaw/media/inbound/IT-PPT_Template-2026_通用可分享版本---ee7c71e2-3834-4aa9-b385-2e29e9c585d9.pptx'
PHOTOS   = '/Users/mcdadmin/.openclaw/workspace/agents/xiaoye-ppt/assets/photos'
OUTPUT   = '/Users/mcdadmin/.openclaw/workspace/output/device_flow_v5.pptx'

C_GOLD  = RGBColor(0xC9,0xA0,0x2A)
C_RED   = RGBColor(0xC0,0x1C,0x2C)
C_BLACK = RGBColor(0x18,0x18,0x18)
C_WHITE = RGBColor(0xFF,0xFF,0xFF)
C_GRAY  = RGBColor(0xB0,0xB0,0xB0)
C_BG    = RGBColor(0x10,0x10,0x10)

STEPS = [
    {"n":"01","t":"设备登记","d":"录入设备信息\n建立资产档案","p":"reflib_slide3_img3.png"},
    {"n":"02","t":"打印标签","d":"生成唯一编码\n打印防伪标签","p":"reflib_slide3_img5.png"},
    {"n":"03","t":"贴码上架","d":"标签贴附设备\n位置规范统一","p":"reflib_slide4_img3.png"},
    {"n":"04","t":"扫码验收","d":"扫码核验信息\n完成入库确认","p":"reflib_slide3_img1.png"},
]

def rect(slide, x, y, w, h, rgb=None):
    s = slide.shapes.add_shape(1, Emu(x), Emu(y), Emu(w), Emu(h))
    s.line.fill.background()
    if rgb:
        s.fill.solid()
        s.fill.fore_color.rgb = rgb
    else:
        s.fill.background()
    return s

def txt(slide, x, y, w, h, text, sz, bold=False, rgb=C_WHITE, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, line in enumerate(text.split('\n')):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = line
        r.font.size = Pt(sz)
        r.font.bold = bold
        r.font.color.rgb = rgb
        r.font.name = "微软雅黑"

def add_img(slide, path, x, y, w, h):
    pw = max(int(w / 914400 * 96), 40)
    ph = max(int(h / 914400 * 96), 40)
    im = Image.open(path).convert('RGB')
    iw, ih = im.size
    tr = pw / ph
    sr = iw / ih
    if sr > tr:
        nw = int(ih * tr)
        im = im.crop(((iw - nw) // 2, 0, (iw - nw) // 2 + nw, ih))
    else:
        nh = int(iw / tr)
        im = im.crop((0, (ih - nh) // 2, iw, (ih - nh) // 2 + nh))
    im = im.resize((pw, ph), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'JPty=85)
    buf.seek(0)
    slide.shapes.add_picture(buf, Emu(x), Emu(y), Emu(w), Emu(h))

def main():
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    sys.stdout.write("Loading template...\n"); sys.stdout.flush()
    prs = Presentation(TEMPLATE)
    SW = prs.slide_width.emu
    SH = prs.slide_height.emu
    sys.stdout.write(f"Size: {SW}x{SH}\n"); sys.stdout.flush()

    for i, l in enumerate(prs.slide_layouts):
        sys.stdout.write(f"  Layout {i}: {l.name}\n")
    sys.stdout.flush()

    layout = prs.slide_layouts[1]
    for l in prs.slide_layouts:
        if '单行' in l.name:
            layout = l
            sys.stdout.write(f"Using layout: {l.name}\n")
            break

    slide = prs.slides.add_slide(layout)

    sll = prs.slides._sldIdLst
    ids = list(sll)
    for sid in ids[:-1]:
        sll.remove(sid)

    for sh in slide.shapes:
        if sh.has_text_frame:
            for para in sh.text_frame.paragraphs:
                for run in para.runs:
                    run.text = ''

    bg = slide.background
    f = bg.fill
    f.solid()
    f.fore_color.rgb = C_BG

    M   = int(SW * 0.035)
    TH  = int(SH * 0.14)
    CT  = TH + int(SH * 0.04)
    CH  = SH - CT - int(SH * 0.04)
    CG  = int(SW * 0.012)
    CW  = (SW - 2 * M - 3 * CG) // 4
    PAD = int(CW * 0.06)
    NH  = int(CH * 0.13)
    IH  = int(CH * 0.52)
    DH  = int(CH * 0.22)

    rect(slide, 0, 0, SW, TH, C_RED)
    txt(slide, M, int(TH * 0.2), int(SW * 0.92), int(TH * 0.65),
        "4步完成设备贴码，全程可追溯", 26, True, C_WHITE, PP_ALIGN.LEFT)

    for i, s in enumerate(STEPS):
        cx = M + i * (CW + CG)
        cy = CT

        rect(slide, cx, cy, CW, CH, C_BLACK)

        NW = int(CW * 0.30)
        rect(slide, cx, cy, NW, NH, C_GOLD)
        txt(slide, cx, cy + int(NH * 0.05), NW, NH,
            s["n"], 18, True, C_WHITE, PP_ALIGN.CENTER)

        txt(slide, cx + NW + PAD, cy + int(NH * 0.15),
            CW - NW - PAD * 2, NH,
            s["t"], 15, True, C_WHITE, PP_ALIGN.LEFT)

        IT = cy + NH + int(CH * 0.02)
        pp = os.path.join(PHOTOS, s["p"])
        if os.path.exists(pp):
            add_img(slide, pp, cx + PAD, IT, CW - 2 * PAD, IH)
            sys.stdout.write(f"  Photo OK: {s['p']}\n")
        else:
            rect(slide, cx + PAD, IT, CW - 2 * PAD, IH, RGBColor(0x33, 0x33, 0x33))
            sys.stdout.write(f"  Photo MISSING: {s['p']}\n")
        sys.stdout.flush()

        DT = IT + IH + int(CH * 0.02)
        txt(slide, cx + PAD, DT, CW - 2 * PAD, DH,
            s["d"], 10, False, C_GRAY, PP_ALIGN.LEFT)

    for i in range(3):
        ax = M + (i + 1) * CW + i * CG
        txt(slide, ax, CT + NH // 2 - int(SH * 0.02), CG, int(SH * 0.04),
            "▶", 9, False, C_GOLD, PP_ALIGN.CENTER)

    prs.save(OUTPUT)
    sys.stdout.write(f"\nSaved: {OUTPUT}\n")
    sys.stdout.write(f"Slides: {len(prs.slides)}\n")
    sys.stdout.flush()

if __name__ == '__main__':
    main()
