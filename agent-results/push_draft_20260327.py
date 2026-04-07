#!/usr/bin/env python3
import json
import urllib.request
import os

ACCESS_TOKEN = open('/tmp/wx_token.txt').read().strip()

def upload_permanent(img_path):
    """Upload cover image as permanent material (add_material)"""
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
    print(f"add_material result: {result}")
    return result.get('media_id')

def upload_content_img(img_path):
    """Upload content image via uploadimg (temporary URL)"""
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
    print(f"uploadimg result: {result}")
    return result.get('url')

# Step 1: Upload cover (permanent)
print("Uploading cover image...")
thumb_media_id = upload_permanent('/Users/mcdadmin/.openclaw/workspace/agent-results/cover_20260327.jpg')
if not thumb_media_id:
    raise Exception("Failed to upload cover image")

# Step 2: Upload content images (temporary URLs)
print("Uploading content image 1...")
content1_url = upload_content_img('/Users/mcdadmin/.openclaw/workspace/agent-results/content1_20260327.jpg')
if not content1_url:
    raise Exception("Failed to upload content image 1")

print("Uploading content image 2...")
content2_url = upload_content_img('/Users/mcdadmin/.openclaw/workspace/agent-results/content2_20260327.jpg')
if not content2_url:
    raise Exception("Failed to upload content image 2")

print(f"thumb_media_id: {thumb_media_id}")
print(f"content1_url: {content1_url}")
print(f"content2_url: {content2_url}")

# Step 3: Build article HTML content
article_content = f"""
<p>最近 OpenClaw 刷屏了。</p>
<p>一个 AI Agent 框架，GitHub 星数暴涨，产品圈、技术圈都在讨论。</p>
<p>但我注意到一个现象：大家讨论的都是"怎么用"，很少有人在聊——</p>
<p><strong>当你的产品里真的跑着 AI Agent，PM 该怎么设计？</strong></p>
<p>这不是小问题。</p>

<p><img src="{content1_url}" /></p>

<h2>Agent 和普通功能，有一个本质区别</h2>
<p>普通功能是确定性的：用户点击按钮，系统执行逻辑，返回结果。</p>
<p>Agent 是概率性的：你给它一个目标，它自己决定怎么走，中间可能出错，可能绕路，可能做出你没预料到的事。</p>
<p><strong>设计一个按钮，你只需要定义"它做什么"。</strong></p>
<p><strong>设计一个 Agent，你还要定义"它不该做什么"、"做错了怎么办"、"谁来兜底"。</strong></p>
<p>这是两套完全不同的设计思维。</p>

<h2>大多数 PM 还在用"功能思维"设计 Agent</h2>
<p>我见过太多 Agent 产品的 PRD，写的是：</p>
<blockquote>"用户输入需求，AI 自动完成任务，输出结果。"</blockquote>
<p>然后就没了。</p>
<p>没有失败路径，没有人工介入节点，没有回滚机制，没有置信度阈值。</p>
<p>上线之后，Agent 做了一个"合理但错误"的决策，用户数据乱了，客服电话打爆了。</p>
<p><strong>不是 AI 不行，是 PM 没想清楚。</strong></p>

<h2>Agent 产品设计，要多想三层</h2>
<p><strong>第一层：任务边界</strong></p>
<p>Agent 能做什么，不能做什么，要写清楚。不是给用户看的，是给模型看的——通过 Prompt、工具权限、数据访问范围来约束。</p>
<p>一个好的 Agent 产品，用户感受到的是"它很聪明"，背后是 PM 把边界设计得很精准。</p>
<p><strong>第二层：人机切换节点</strong></p>
<p>不是所有步骤都该交给 Agent。哪些决策必须人工确认？哪些操作不可逆需要二次提示？哪些场景下 Agent 应该主动暂停等待？</p>
<p><strong>把"何时交还控制权给人"设计清楚，比"让 AI 做更多"更重要。</strong></p>
<p>这是 Agent 产品和普通 AI 功能最大的设计差异。</p>
<p><strong>第三层：失败处理</strong></p>
<p>Agent 会出错。这不是 bug，是概率。PM 要设计的是：出错之后怎么办？</p>
<p>用户能感知到错误吗？系统能自动回滚吗？有没有操作日志可以追溯？客服能介入处理吗？</p>
<p><strong>一个没有失败处理的 Agent 产品，是定时炸弹。</strong></p>

<p><img src="{content2_url}" /></p>

<h2>一个判断 Agent 场景是否成立的方法</h2>
<p>在写 PRD 之前，先问自己四个问题：</p>
<p>1. <strong>这个任务，失败的代价是什么？</strong> 代价越高，越需要人工节点。</p>
<p>2. <strong>用户能判断 Agent 的输出质量吗？</strong> 不能判断的，不要全自动。</p>
<p>3. <strong>任务是否有明确的完成标准？</strong> 模糊目标会让 Agent 乱跑。</p>
<p>4. <strong>这个场景，重复性够高吗？</strong> 低频场景不值得 Agent 化。</p>
<p>四个问题都想清楚了，你的 Agent 产品才有成立的基础。</p>

<h2>最后说一句</h2>
<p>OpenClaw 爆火，说明 Agent 时代真的来了。但技术成熟不等于产品成熟。</p>
<p><strong>Agent 产品的核心竞争力，不在模型有多强，在 PM 把工作流设计得有多稳。</strong></p>
<p>下一个被 Agent 颠覆的产品，可能就是你现在在做的那个。你准备好了吗？</p>

<p>收藏这篇，下次做 Agent 产品需求评审，直接对照这四个问题。</p>
<p>你们公司有在做 Agent 产品吗？遇到过哪些坑？评论区聊聊。</p>
<p>👇 点个「在看」，让更多 PM 看到这篇。</p>
"""

# Step 4: Push draft
title = "你的产品里跑着AI Agent，你还在用老方法做PM？"
digest = "Agent 不是功能，是员工。设计 Agent 产品，PM 要多想三层：任务边界、人机切换节点、失败处理。"

payload = {
    "articles": [{
        "title": title,
        "author": "",
        "digest": digest,
        "content": article_content,
        "content_source_url": "",
        "thumb_media_id": thumb_media_id,
        "need_open_comment": 1,
        "only_fans_can_comment": 0
    }]
}

print("Pushing draft...")
url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={ACCESS_TOKEN}"
data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
req = urllib.request.Request(url, data=data,
    headers={"Content-Type": "application/json; charset=utf-8"})
with urllib.request.urlopen(req) as resp:
    result = json.loads(resp.read().decode('utf-8'))

print(f"Draft push result: {result}")
if result.get('media_id'):
    print(f"SUCCESS: Draft pushed, media_id={result['media_id']}")
else:
    print(f"FAILED: {result}")
