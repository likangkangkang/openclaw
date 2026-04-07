import base64, os

base = "/Users/mcdadmin/.openclaw/workspace/agents/xiaoye-ppt/assets/extracted"

def b64(path):
    try:
        with open(path, 'rb') as f:
            data = base64.b64encode(f.read()).decode()
        ext = path.split('.')[-1].lower()
        mime = {'png':'image/png','jpg':'image/jpeg','jpeg':'image/jpeg'}.get(ext,'image/png')
        return f"data:{mime};base64,{data}"
    except Exception:
        return None

icon_check  = b64(f"{base}/template/image40.png")
icon_star   = b64(f"{base}/template/image46.png")
icon_tool   = b64(f"{base}/template/image50.png")
icon_chart  = b64(f"{base}/template/image59.png")
icon_device = b64(f"{base}/lib4/image54.png")
icon_qr     = b64(f"{base}/lib4/image58.png")
icon_person = b64(f"{base}/lib4/image35.png")
icon_phone  = b64(f"{base}/lib4/image36.png")

with open('/Users/mcdadmin/.openclaw/workspace/output/device-qrcode-flow-v12.html', 'r') as f:
    html = f.read()

# ── SLIDE 2: icon_chart as right-side decorative background ──
if icon_chart:
    slide2_old = '<!-- SLIDE 2: WHY -->\n<div class="slide content-slide" id="slide-2">'
    slide2_new = (
        '<!-- SLIDE 2: WHY -->\n<div class="slide content-slide" id="slide-2">\n'
        f'  <img src="{icon_chart}" alt="" style="position:absolute;right:3%;top:50%;'
        'transform:translateY(-50%);width:180px;height:180px;object-fit:contain;opacity:0.12;pointer-events:none;z-index:0;">'
    )
    html = html.replace(slide2_old, slide2_new, 1)

# ── SLIDE 3: icon before each check-item number ──
def inject_check_icon(h, num_str, icon_src):
    if not icon_src:
        return h
    old = f'<div class="check-num">{num_str}</div>'
    new = (
        f'<img src="{icon_src}" alt="" style="width:36px;height:36px;object-fit:contain;'
        f'opacity:0.85;flex-shrink:0;margin-right:4px;">\n        '
        f'<div class="check-num">{num_str}</div>'
    )
    return h.replace(old, new, 1)

html = inject_check_icon(html, '1', icon_device)
html = inject_check_icon(html, '2', icon_tool)
html = inject_check_icon(html, '3', icon_person)

# ── SLIDE 4: icon below step-num in each step-card ──
step_icons  = [icon_device, icon_qr, icon_check, icon_star]
step_labels = ['扫描设备', '打印标签', '粘贴标签', '系统确认']

for label, icon_src in zip(step_labels, step_icons):
    if not icon_src:
        continue
    old = f'<div class="step-label">{label}</div>'
    new = (
        f'<img src="{icon_src}" alt="" style="width:48px;height:48px;object-fit:contain;'
        f'opacity:0.85;margin-bottom:6px;">\n        '
        f'<div class="step-label">{label}</div>'
    )
    html = html.replace(old, new, 1)

# ── SLIDE 5: icon_phone on problem cells, icon_check on solution cells ──
if icon_phone:
    prob_old = '<div class="prob-cell">\n          <div class="prob-header">⚠ 问题</div>'
    prob_new = (
        '<div class="prob-cell" style="position:relative;">\n'
        f'          <img src="{icon_phone}" alt="" style="position:absolute;right:8px;top:8px;'
        'width:36px;height:36px;object-fit:contain;opacity:0.18;">\n'
        '          <div class="prob-header">⚠ 问题</div>'
    )
    html = html.replace(prob_old, prob_new)

if icon_check:
    sol_old = '<div class="prob-cell sol-cell">\n          <div class="prob-header">✓ 解决方案</div>'
    sol_new = (
        '<div class="prob-cell sol-cell" style="position:relative;">\n'
        f'          <img src="{icon_check}" alt="" style="position:absolute;right:8px;top:8px;'
        'width:36px;height:36px;object-fit:contain;opacity:0.25;">\n'
        '          <div class="prob-header">✓ 解决方案</div>'
    )
    html = html.replace(sol_old, sol_new)

# ── SLIDE 6: replace done-badge emoji with icon_star ──
if icon_star:
    old_badge = '<div class="done-badge-icon">✅</div>'
    new_badge = (
        f'<img src="{icon_star}" alt="" style="width:64px;height:64px;'
        'object-fit:contain;opacity:0.9;margin-bottom:4px;">'
    )
    html = html.replace(old_badge, new_badge, 1)

out_path = '/Users/mcdadmin/.openclaw/workspace/output/device-qrcode-flow-v13.html'
with open(out_path, 'w') as f:
    f.write(html)

print(f"v13 written: {os.path.getsize(out_path):,} bytes")
