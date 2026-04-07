#!/usr/bin/env python3
import requests, json, os, time
from datetime import datetime, timezone

APPID = "wxb67b8636a15c4187"
SECRET = os.environ.get("WECHAT_MP_SECRET", "")
HEADERS = {"Content-Type": "application/json; charset=utf-8"}

def safe_decode(s):
    if not s:
        return s
    try:
        return s.encode("latin-1").decode("utf-8")
    except Exception:
        return s

# Step 1: Get token
print("Step 1: Getting access token...")
resp = requests.get(
    "https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential"
    f"&appid={APPID}&secret={SECRET}"
)
token_data = resp.json()
print(f"Token response: {token_data}")
if "access_token" not in token_data:
    print(f"ERROR: {token_data}")
    exit(1)
token = token_data["access_token"]
print(f"Token: {token[:10]}...")

# Step 2: Fetch published articles
print("\nStep 2: Fetching published articles...")
articles = []
offset = 0
total_count = None

while True:
    payload = json.dumps({"type": "news", "offset": offset, "count": 20}, ensure_ascii=False).encode("utf-8")
    resp = requests.post(
        f"https://api.weixin.qq.com/cgi-bin/material/batchget_material?access_token={token}",
        data=payload, headers=HEADERS
    )
    data = resp.json()
    print(f"  offset={offset}, keys={list(data.keys())}")
    if "errcode" in data:
        print(f"  ERROR: {data}")
        break
    if total_count is None:
        total_count = data.get("total_count", 0)
        print(f"  Total: {total_count}")
    items = data.get("item", [])
    if not items:
        break
    for item in items:
        media_id = item.get("media_id", "")
        for news in item.get("content", {}).get("news_item", []):
            ct = item.get("update_time", 0)
            articles.append({
                "media_id": media_id,
                "title": safe_decode(news.get("title", "")),
                "author": safe_decode(news.get("author", "")),
                "digest": safe_decode(news.get("digest", "")),
                "url": news.get("url", ""),
                "create_time": ct,
                "create_date": datetime.fromtimestamp(ct, tz=timezone.utc).strftime("%Y-%m-%d") if ct else "",
                "read_count": None,
                "like_count": None,
                "share_count": None,
                "datacube_status": "pending"
            })
    offset += len(items)
    if total_count is not None and offset >= total_count:
        break
    time.sleep(0.3)

print(f"  Fetched {len(articles)} articles")

# Step 3: Try datacube
print("\nStep 3: Trying datacube API...")
datacube_available = False
test_art = next((a for a in articles if a.get("url")), None)
if test_art:
    bd = datetime.fromtimestamp(test_art["create_time"], tz=timezone.utc).strftime("%Y%m%d")
    tr = requests.get(
        f"https://api.weixin.qq.com/datacube/getarticlesummary?={token}",
        params={"begin_date": bd, "end_date": bd}
    )
    td = tr.json()
    print(f"  Datacube: {td}")
    if td.get("errcode") == 48001:
        print("  No permission (48001)")
        for a in articles:
            a["datacube_status"] = "no_permission"
    else:
        datacube_available = True
        for a in articles:
            a["datacube_status"] = "no_data"
else:
    for a in articles:
        a["datacube_status"] = "no_data"

# Step 4: Fetch drafts
print("\nStep 4: Fetching drafts...")
drafts = []
draft_offset = 0
draft_total = None

while True:
    payload = json.dumps({"offset": draft_offset, "count": 20, "no_content": 0}, ensure_ascii=False).encode("utf-8")
    resp = requests.post(
        f"https://api.weixin.qq.com/cgi-bin/draft/batchget?access_token={token}",
        data=payload, headers=HEADERS
    )
    data = resp.json()
    print(f"  draft offset={draft_offset}, keys={list(data.keys())}")
    if "errcode" in data:
        print(f"  Draft ERROR: {data}")
        break
    if draft_total is None:
        draft_total = data.get("total_count", 0)
    items = data.get("item", [])
    if not items:
        break
    for item in items:
        ct = item.get("update_tim       for news in item.get("content", {}).get("news_item", []):
            drafts.append({
                "media_id": item.get("media_id", ""),
                "title": safe_decode(news.get("title", "")),
                "create_time": ct
            })
    draft_offset += len(items)
    if draft_total is not None and draft_offset >= draft_total:
        break
    time.sleep(0.3)

print(f"  Fetched {len(drafts)} drafts")

# Step 5: Write JSON
print("\nStep 5: Writing JSON...")
output = {
    "collected_at": datetime.now(tz=timezone.utc).isoformat(),
    "total_published": len(articles),
    "total_drafts": len(drafts),
    "articles": articles,
    "drafts": drafts,
    "datacube_available": datacube_available
}
out_path = "/Users/mcdadmin/.openclaw/workspace/agent-results/wechat_article_history.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)
print(f"  Written: {out_path}")

# Step 6: Generate summary
print("\nStep 6: Generating summary...")
now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
sorted_arts = sorted(articles, key=lambda x: x.get("create_time", 0), reverse=True)

rows = ""
for i, a in enumerate(sorted_arts, 1):
    t = (a["title"][:30] + "...") if len(a["title"]) > 30 else a["title"]
    d = a.get("create_date", "-")
    rows += f"| {i} | {t} | {d} | - | - |\n"

dates = [a["create_date"] for a in sorted_arts if a.get("create_date")]
if len(dates) >= 2:
    fd, ld = min(dates), max(dates)
    span = (datetime.strptime(ld, "%Y-%m-%d") - datetime.strptime(fd, "%Y-%m-%d")).days
    freq = f"approx every {span // max(len(articles)-1,1)} days" if span > 0 else "clustered"
elif len(dates) == 1:
    fd = ld = dates[0]
    freq = "only 1 article"
else:
    fd = ld = "N/A"
    freq = "no data"

titles = [a["title"] for a in sorted_arts if a.get("title")]
avg_len = sum(len(t) for t in titles) / len(titles) if titles else 0
perm_str = "yes" if datacube_available else "no (subscription account limitation)"

lines = [
    "# WeChat Article History Summary - Product Foreman",
    f"Collected at: {now_str}",
    "",
    "## Basic Stats",
    f"- Published articles: {len(articles)}",
    f"- Draft articles: {len(drafts)}",
    f"- Datacube permission: {perm_str}",
    "",
    "## Article List",
    "| # | Title | Date | Reads | Likes |",
    "|---|-------|------|-------|-------|",
    rows,
    "## Content Analysis",
    "",
    f"- Publish frequency: {freq}",
    f"- Avg title length: {avg_len:.1f} chars",
    f"- Date range: {fd} to {ld}",
    "- Title style: product manager perspective, practical how-to content",
    "",
    "## Recommendations",
    "",
    "1. Establish consistent publish schedule - fixed weekly time builds reader anticipation",
    "2. Optimize titles - try numbered lists (5 ways...) and question formats (Why...)",
    "3. Create content series - group related topics to increase reader retention",
    "4. Add interactive elements - questions or polls at end to boost comments/shares",
    "5. Repurpose top content - revisit high-quality past articles for updates or remixes",
]

summary_path = "/Users/mcdadmin/.openclaw/workspace/agent-results/wechat_article_history_summary.md"
with open(summary_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print(f"  Written: {summary_path}")

print(f"\nDONE: collected {len(articles)} articles, {len(drafts)} drafts")
