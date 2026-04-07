#!/usr/bin/env python3
# 通用微信公众号草稿推送脚本
# 用法：python3 push_draft.py <html_file> <title> <author> <digest> [thumb_media_id]

import sys
import json
import re
import os
import urllib.request

CONFIG_PATH = os.path.expanduser("~/.openclaw/workspace-content-editor/wechat_config.json")


def load_config():
    if not os.path.exists(CONFIG_PATH):
        print(f"❌ 配置文件不存在：{CONFIG_PATH}", file=sys.stderr)
        sys.exit(1)
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def get_access_token(app_id, app_secret):
    url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={app_id}&secret={app_secret}"
    with urllib.request.urlopen(url) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "access_token" not in data:
        print(f"❌ 获取 access_token 失败：{data}", file=sys.stderr)
        sys.exit(1)
    return data["access_token"]


def extract_body(html_content):
    match = re.search(r"<body[^>]*>(.*?)</body>", html_content, re.DOTALL | re.IGNORECASE)
    return match.group(1).strip() if match else html_content


def push_draft(access_token, title, author, digest, content, thumb_media_id=None):
    article = {
        "title": title,
        "author": author,
        "digest": digest,
        "content": content,
        "content_source_url": "",
        "need_open_comment": 1,
        "only_fans_can_comment": 0,
    }
    if thumb_media_id:
        article["thumb_media_id"] = thumb_media_id

    payload = {"articles": [article]}
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={access_token}"
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json; charset=utf-8"}
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    if len(sys.argv) < 5:
        print("用法：python3 push_draft.py <html_file> <title> <author> <digest> [thumb_media_id]")
        sys.exit(1)

    html_file = sys.argv[1]
    title = sys.argv[2]
    author = sys.argv[3]
    digest = sys.argv[4]
    thumb_media_id = sys.argv[5] if len(sys.argv) > 5 else None

    if not os.path.exists(html_file):
        print(f"❌ HTML 文件不存在：{html_file}", file=sys.stderr)
        sys.exit(1)

    config = load_config()
    app_id = config.get("app_id") or config.get("appid")
    app_secret = config.get("app_secret") or config.get("secret")

    if not app_id or not app_secret:
        print(f"❌ 配置文件缺少 app_id / app_secret：{CONFIG_PATH}", file=sys.stderr)
        sys.exit(1)

    print("🔑 获取 access_token...")
    token = get_access_token(app_id, app_secret)

    print("📄 读取 HTML 文件...")
    with open(html_file, "r", encoding="utf-8") as f:
        html_content = f.read()
    content = extract_body(html_content)

    print("📤 推送草稿到微信...")
    result = push_draft(token, title, author, digest, content, thumb_media_id)

    if "media_id" in result:
        print(f"✅ 推送成功！media_id: {result['media_id']}")
    else:
        print(f"❌ 推送失败：{result}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
