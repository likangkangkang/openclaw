#!/usr/bin/env python3
import json
import urllib.request
import os
import re

APPID = "wxb67b8636a15c4187"
SECRET = os.environ.get("WECHAT_MP_SECRET", "")
BASE = '/Users/mcdadmin/.openclaw/workspace/agent-results'

# 1. Get fresh access token
token_url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={APPID}&secret={SECRET}"
with urllib.request.urlopen(token_url) as resp:
    token_data = json.loads(resp.read().decode('utf-8'))
if 'access_token' not in token_data:
    print("FAILED to get token:", token_data)
    exit(1)
ACCESS_TOKEN = token_data['access_token']
print(f"Got access_token: {ACCESS_TOKEN[:20]}...")

def upload_permanent(img_path):
    url = f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={ACCESS_TOKEN}&type=image"
    boundary = "----FormBoundary7MA4YWxkTrZu0gW"
    with open(img_path, 'rb') as f:
        img_data = f.read()
    filename = os.path.basename(img_path)
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="media"; filename="{filename}"\r\n'
        f"Content-Type: image/jpeg\r\n\r\n"
    ).encode('utf-8') + img_data + f"\r\n--{boundary}--\r\n".encode('utf-8')
    req = urllib.request.Request(url, data=body,
        headers={'Content-Type': f'multipart/form-data; boundary={boundary}'})
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read().decode('utf-8'))
    print("add_material:", result)
    return result['media_id']

def upload_img(img_path):
    url = f"https://api.weixin.qq.com/cgi-bin/media/uploadimg?access_token={ACCESS_TOKEN}"
    boundary = "----FormBoundary7MA4YWxkTrZu0gW"
    with open(img_path, 'rb') as f:
        img_data = f.read()
    filename = os.path.basename(img_path)
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="media"; filename="{filename}"\r\n'
        f"Content-Type: image/jpeg\r\n\r\n"
    ).encode('utf-8') + img_data + f"\r\n--{boundary}--\r\n".encode('utf-8')
    req = urllib.request.Request(url, data=body,
        headers={'Content-Type': f'multipart/form-data; boundary={boundary}'})
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read().decode('utf-8'))
    print("uploadimg:", result)
    return result['url']

# 2. Upload images
print("Uploading cover...")
thumb_media_id = upload_permanent(f'{BASE}/cover_20260402.jpg')
print("Uploading content images...")
img1_url = upload_img(f'{BASE}/content1_20260402.jpg')
img2_url = upload_img(f'{BASE}/content2_20260402.jpg')

# 3. Build article HTML
content = """<section style="font-family: -apple-system, 'PingFang SC', 'Helvetica Neue', sans-serif; font-size: 17px; line-height: 1.8; color: #333; max-width: 677px; margin: 0 auto; padding: 0 16px;">

<p style="margin: 1.2em 0;">全球最大的一批公司，砸了几十亿美元在AI上。</p>

<p style="margin: 1.2em 0;">结果呢？PwC刚刚发布的2026年CEO调查报告，访问了95个国家的4454位CEO，问了一个最直接的问题：AI到底给你赚钱了吗？</p>

<p style="margin: 1.2em 0;">答案让人沉默：<strong>56%的CEO说，没有。零收益。</strong></p>

<p style="margin: 1.2em 0;">不是小公司，不是没资源——是那些有专属AI团队、有企业级软件合同、有亿级预算的巨头们。</p>

<p style="margin: 1.2em 0;">只有12%的企业，同时做到了降本和增收。</p>

<p style="margin: 1.2em 0;">PwC给这12%起了个名字：<strong>Vanguard（先锋）</strong>。</p>

<p style="margin: 2em 0 0.5em; font-size: 20px; font-weight: 700; color: #111; border-left: 4px solid #6366f1; padding-left: 12px;">01 为什么大公司反而输了</p>

<p style="margin: 1.2em 0;">这不是技术问题，是结构问题。</p>

<p style="margin: 1.2em 0;">一个大企业想落地AI，通常是这样的：某个团队发现机会→写需求文档→法务审查→IT评估集成风险→小范围试点→季度复盘→委员会讨论→批准"进一步探索"。</p>

<p style="margin: 1.2em 0;">等这套流程走完，工具已经迭代了三个大版本，当初推动这件事的人已经换了部门，新团队得从头学。</p>

<p style="margin: 1.2em 0;">PwC报告直接点出了根本原因：<strong>失败的公司把AI当"战术补丁"用——把它贴在原有流程上，而不是围绕AI重建流程。</strong></p>

<p style="margin: 1.2em 0;">说白了，他们用AI把原来的事做快了一点点，而不是用AI做原来根本做不到的事。</p>

<p style="margin: 1.2em 0; padding: 16px 20px; background: #f8f9ff; border-radius: 8px; border-left: 3px solid #6366f1; color: #555;">工具和系统，一字之差，结果天壤之别。</p>

IMAGE_PLACEHOLDER_1

<p style="margin: 2em 0 0.5em; font-size: 20px; font-weight: 700; color: #111; border-left: 4px solid #6366f1; padding-left: 12px;">02 那12%赢家做了什么</p>

<p style="margin: 1.2em 0;">Vanguard企业不是用了更好的工具，而是<strong>部署方式不同</strong>。</p>

<p style="margin: 1.2em 0;">有一个数字值得记住：<strong>44%的Vanguard企业把AI直接用在了触达营收的业务上</strong>，而不只是降本的后台流程。</p>

<p style="margin: 1.2em 0;">大多数公司的AI落地路径是：先找个"安全"的内部场景（比如HR自动化、文档整理），证明可行，再慢慢扩展。</p>

<p style="margin: 1.2em 0;">Vanguard的路径是：<strong>直接从影响收入的核心业务切入</strong>，哪怕风险更高，哪怕更难推。</p>

<p style="margin: 1.2em 0; padding: 16px 20px; background: #f8f9ff; border-radius: 8px; border-left: 3px solid #6366f1; color: #555;">降本的AI，老板看不见；增收的AI，老板追着要。</p>

<p style="margin: 2em 0 0.5em; font-size: 20px; font-weight: 700; color: #111; border-left: 4px solid #6366f1; padding-left: 12px;">03 对产品经理意味着什么</p>

<p style="margin: 1.2em 0;">如果你现在正在推公司的AI落地，这份报告给你三个可以直接用的判断框架：</p>

IMAGE_PLACEHOLDER_2

<p style="margin: 1.5em 0 0.5em;"><strong>第一，别从"最容易落地"的场景开始。</strong></p>
<p style="margin: 0.5em 0 1.2em; color: #555;">最容易落地的往往是最边缘的，做完了没人在意，预算也不会续。找一个和收入直接挂钩的场景，哪怕难推，也值得。</p>

<p style="margin: 1.5em 0 0.5em;"><strong>第二，把"试点"当陷阱，不当里程碑。</strong></p>
<p style="margin: 0.5em 0 1.2em; color: #555;">PwC报告里有个词叫"Pilot Purgatory"（试点炼狱）——永远在试点，永远出不来。试点的目的不是证明可行，而是快速拿到足够的数据，推动全面部署。如果你的AI项目已经试点超过两个季度，要警惕了。</p>

<p style="margin: 1.5em 0 0.5em;"><strong>第三，用"系统"而不是"工具"来汇报进展。</strong></p>
<p style="margin: 0.5em 0 1.2em; color: #555;">向老板汇报时，别说"我们接入了XX模型"，说"我们重建了XX流程，AI是其中的核心节点"。前者是工具思维，后者是系统思维。老板听到的感受完全不同。</p>

<p style="margin: 2em 0; padding: 20px 24px; background: #f0f0ff; border-radius: 10px;">
<strong style="font-size: 18px; color: #111;">56%的公司在AI上颗粒无收，这不是坏消息。</strong><br><br>
<span style="color: #555;">这意味着，<strong>大多数竞争对手还没想清楚怎么赢</strong>。</span><br><br>
<span style="color: #555;">那12%的Vanguard，不是因为他们更聪明，而是因为他们更早想清楚了一件事：AI不是工具，是重建业务逻辑的机会。</span><br><br>
<strong style="color: #6366f1;">你现在推的AI项目，是在贴补丁，还是在重建？</strong>
</p>

<p style="margin: 2em 0; font-size: 13px; color: #999; border-top: 1px solid #eee; padding-top: 16px;">数据来源：PwC CEO Survey 2026，样本量4,454，覆盖95个国家</p>

<p style="margin: 1em 0; font-size: 14px; color: #888;">如果这篇对你有用，点个「在看」支持一下。这篇信息量比较大，建议先收藏，用到时再翻。</p>

<p style="margin: 1em 0; font-size: 14px; color: #888;">你们公司的AI项目现在处于哪个阶段？评论区聊聊。</p>

</section>"""

img1_tag = f'<p style="margin: 1.5em 0; text-align: center;"><img src="{img1_url}" style="width:100%;max-width:677px;display:block;margin:0 auto;border-radius:8px;"/></p>'
img2_tag = f'<p style="margin: 1.5em 0; text-align: center;"><img src="{img2_url}" style="width:100%;max-width:677px;display:block;margin:0 auto;border-radius:8px;"/></p>'
content = content.replace('IMAGE_PLACEHOLDER_1', img1_tag)
content = content.replace('IMAGE_PLACEHOLDER_2', img2_tag)

# 4. Push draft
title = "4454家企业做了AI，56%颗粒无收：那12%赢家到底做对了什么？"
digest = "PwC调查4454家企业，56%的AI投入零收益。那12%赢家Vanguard，到底做对了什么？三个可以直接用的判断框架。"

payload = {
    "articles": [{
        "title": title,
        "author": "",
        "digest": digest,
        "content": content,
        "content_source_url": "",
        "thumb_media_id": thumb_media_id,
        "need_open_comment": 1,
        "only_fans_can_comment": 0
    }]
}

data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={ACCESS_TOKEN}"
req = urllib.request.Request(url, data=data,
    headers={'Content-Type': 'application/json; charset=utf-8'})
with urllib.request.urlopen(req) as resp:
    result = json.loads(resp.read().decode('utf-8'))
print("draft/add:", result)

if 'media_id' in result:
    print(f"SUCCESS: draft media_id={result['media_id']}")
    # Save result
    with open(f'{BASE}/wechat_draft_20260402.json', 'w', encoding='utf-8') as f:
        json.dump({
            'media_id': result['media_id'],
            'thumb_media_id': thumb_media_id,
            'title': title,
            'img1_url': img1_url,
            'img2_url': img2_url,
        }, f, ensure_ascii=False, indent=2)
    print("Result saved to wechat_draft_20260402.json")
else:
    print("FAILED:", result)
