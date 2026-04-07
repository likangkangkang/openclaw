---
name: wechat-mp
version: 1.0.0
description: 通过微信公众号开放平台 API 发布文章（草稿箱 + 发布）。适用于将 Markdown 内容转换为公众号图文并发布或存为草稿。
effectiveness: 3
last_used: 2026-03-21
status: active
changelog:
  - version: 1.0.0
    date: 2026-03-15
    note: 初始安装，支持草稿箱+发布流程
---

# 微信公众号发布 Skill

## 前置条件

需要在 OpenClaw 配置中设置以下环境变量：
- `WECHAT_MP_APPID` — 公众号 AppID
- `WECHAT_MP_SECRET` — 公众号 AppSecret

获取方式：登录 [微信公众平台](https://mp.weixin.qq.com) → 设置与开发 → 基本配置

## 核心流程

```
获取 access_token → 上传封面图（可选）→ 新增草稿 → 发布
```

## Step 1：获取 Access Token

```bash
curl "https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid=$WECHAT_MP_APPID&secret=$WECHAT_MP_SECRET"
```

返回：`{"access_token":"xxx","expires_in":7200}`

将 token 存入变量：`ACCESS_TOKEN=<返回值>`

## Step 2：上传封面图（可选）

```bash
curl -F "media=@/path/to/cover.jpg" \
  "https://api.weixin.qq.com/cgi-bin/media/upload?access_token=$ACCESS_TOKEN&type=image"
```

返回 `media_id`，用于草稿封面。

## Step 3：新增草稿

POST `https://api.weixin.qq.com/cgi-bin/draft/add?access_token=$ACCESS_TOKEN`

```json
{
  "articles": [
    {
      "title": "文章标题",
      "author": "产品包工头",
      "digest": "文章摘要（100字以内）",
      "content": "<p>HTML格式正文</p>",
      "content_source_url": "",
      "thumb_media_id": "<封面media_id>",
      "need_open_comment": 1,
      "only_fans_can_comment": 0
    }
  ]
}
```

返回：`{"media_id":"草稿media_id"}`

## Step 4：发布草稿

POST `https://api.weixin.qq.com/cgi-bin/freepublish/submit?access_token=$ACCESS_TOKEN`

```json
{
  "media_id": "<草稿media_id>"
}
```

返回：`{"publish_id":"xxx","msg_data_id":"xxx"}`

## Markdown → HTML 转换规则

发布前将 Markdown 转为微信兼容 HTML：
- `# 标题` → `<h2 style="...">标题</h2>`
- `**粗体**` → `<strong>粗体</strong>`
- `` `代码` `` → `<code style="background:#f4f4f4;padding:2px 4px">代码</code>`
- 段落 → `<p style="line-height:1.8;margin:1em 0">...</p>`
- 列表 → `<ul>/<li>` 带内联样式

## 错误处理

| errcode | 含义 | 处理方式 |
|---------|------|---------|
| 40001 | access_token 无效 | 重新获取 token |
| 45009 | 接口调用超过限制 | 等待后重试 |
| 40007 | media_id 无效 | 重新上传素材 |
| 48001 | API 未授权 | 检查公众号权限（需认证号） |

## 注意事项

1. access_token 有效期 2 小时，每次发布前重新获取
2. 公众号发布 API 需要**认证服务号**，订阅号只能存草稿
3. 图片需先上传到微信素材库，不能直接用外链
4. 每天发布次数有限制（服务号每月4次群发）
5. 草稿箱无次数限制，可以先存草稿再手动发布

## 使用示例

当用户说「把这篇文章发布到产品包工头公众号」时：

1. 读取文章内容（Markdown 格式）
2. 执行 Step 1 获取 token
3. 将 Markdown 转为 HTML
4. 执行 Step 3 新增草稿
5. 询问用户：「草稿已创建，是否立即发布？」
6. 确认后执行 Step 4 发布

## 配置检查

使用前先验证配置：
```bash
echo "AppID: $WECHAT_MP_APPID"
echo "Secret: ${WECHAT_MP_SECRET:0:8}..."
```

如果变量为空，提示用户在 OpenClaw 配置中添加。
