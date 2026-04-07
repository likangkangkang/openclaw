#!/usr/bin/env python3
import json
import urllib.request
import os
import re

ACCESS_TOKEN = open('/tmp/wx_token.txt').read().strip()
BASE = '/Users/mcdadmin/.openclaw/workspace/agent-results'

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

# 1. Upload cover (permanent)
thumb_media_id = upload_permanent(f'{BASE}/cover_20260328.jpg')

# 2. Upload content images
img1_url = upload_img(f'{BASE}/content1_20260328.jpg')
img2_url = upload_img(f'{BASE}/content2_20260328.jpg')

# 3. Build article HTML
with open(f'{BASE}/wechat_article_20260328.html', 'r', encoding='utf-8') as f:
    html = f.read()

body_match = re.search(r'<body>(.*?)</body>', html, re.DOTALL)
content = body_match.group(1).strip() if body_match else html

img1_tag = f'<p><img src="{img1_url}" style="width:100%;display:block;"/></p>'
img2_tag = f'<p><img src="{img2_url}" style="width:100%;display:block;"/></p>'
content = content.replace('IMAGE_PLACEHOLDER_1', img1_tag)
content = content.replace('IMAGE_PLACEHOLDER_2', img2_tag)

# 4. Push draft
title = "你的产品里跑着AI Agent，你还在用老方法做PM？"
digest = "Agent不是功能，是员工。三层设计思维+四个关键问题，帮你想清楚Agent产品该怎么做。"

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
else:
    print("FAILED:", result)
