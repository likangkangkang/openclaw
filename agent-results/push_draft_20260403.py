import json
import urllib.request

ACCESS_TOKEN = "102_ZwIUesW0kAqmC96wQUeeFIUd-2h1fKKzPw-OxMlo_W07gta-coMJHgd-JHZNM6GcdOu5SxkhMi0mAxhwOso9BUzCER691CYbY9ZWLQIE-rE-o3ljAJtCKFykFIUGCHhAHAKGL"
THUMB_MEDIA_ID = "tfnjyguBS2LhtFTHTGXt3e_T66EF9tX6ImO4aQYKmaXMcHGHHehxD3CVt9oLhLg8"

content = """
<section style="font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Helvetica Neue', Arial, sans-serif; font-size: 16px; line-height: 1.8; color: #333; padding: 0 12px;">

<p style="margin: 1em 0;">今天早上醒来，技术群又炸了。</p>

<p style="margin: 1em 0;">Google 发了 Gemma 4，阿里发了 Qwen3.6-Plus，两个开源大模型同一天上 HN 热榜前五。</p>

<p style="margin: 1em 0;">评论区清一色：「又来了」「这次真的强」「赶紧测」。</p>

<p style="margin: 1em 0;">你是不是也有这种感觉——<strong>AI 模型发布的速度，已经快过你消化的速度了。</strong></p>

<p style="margin: 1em 0;">作为 PM，你不需要每个都懂，但你必须知道：<strong>选错了，会让你的产品白忙活半年。</strong></p>

<p style="margin: 1em 0;">我见过太多团队，在模型选型上踩了同样的坑。今天把这 3 个坑说清楚，帮你省半年。</p>

<hr style="border: none; border-top: 1px solid #eee; margin: 2em 0;" />

<h2 style="font-size: 18px; font-weight: bold; color: #1a1a1a; margin: 1.5em 0 0.8em; padding-left: 12px; border-left: 4px solid #6366f1;">🕳️ 坑 1：用「参数量」判断模型好坏</h2>

<p style="margin: 1em 0;">Gemma 4 发布时，群里第一个问题是：「多少亿参数？」</p>

<p style="margin: 1em 0;">这个问题本身就是个坑。</p>

<p style="margin: 1em 0;">2024 年以前，参数量确实是个粗糙但有效的代理指标。但现在，<strong>MoE（混合专家）架构已经让参数量这个数字彻底失去意义。</strong></p>

<p style="margin: 1em 0;">Qwen3.6-Plus 的「Plus」就是 MoE 架构——激活参数只有总参数的一小部分，但在特定任务上能打赢参数量大得多的 Dense 模型。</p>

<p style="margin: 1em 0;"><strong>PM 该问的不是「多少参数」，而是：</strong></p>
<ul style="margin: 0.8em 0; padding-left: 1.5em;">
<li style="margin: 0.4em 0;">在我的具体场景（代码/对话/推理/多模态）上，benchmark 怎么样？</li>
<li style="margin: 0.4em 0;">推理成本是多少？我的 QPS 能撑住吗？</li>
<li style="margin: 0.4em 0;">有没有针对中文的专项优化？</li>
</ul>

<blockquote style="margin: 1.5em 0; padding: 12px 16px; background: #f5f5f7; border-left: 4px solid #6366f1; border-radius: 4px; color: #555;">
<strong>💡 参数量是模型的身高，不是模型的战斗力。</strong>
</blockquote>

<hr style="border: none; border-top: 1px solid #eee; margin: 2em 0;" />

<h2 style="font-size: 18px; font-weight: bold; color: #1a1a1a; margin: 1.5em 0 0.8em; padding-left: 12px; border-left: 4px solid #6366f1;">🕳️ 坑 2：开源 = 免费 = 可以随便用</h2>

<p style="margin: 1em 0;">这是最贵的一个坑。</p>

<p style="margin: 1em 0;">很多 PM 看到「开源」两个字，脑子里自动翻译成「免费」，然后直接拍板：「用开源的，省钱。」</p>

<p style="margin: 1em 0;">但开源模型的真实成本结构是这样的：</p>

<table style="width: 100%; border-collapse: collapse; margin: 1em 0; font-size: 14px;">
<thead>
<tr style="background: #6366f1; color: #fff;">
<th style="padding: 10px 12px; text-align: left; border: 1px solid #ddd;">成本项</th>
<th style="padding: 10px 12px; text-align: left; border: 1px solid #ddd;">闭源 API</th>
<th style="padding: 10px 12px; text-align: left; border: 1px solid #ddd;">开源自部署</th>
</tr>
</thead>
<tbody>
<tr style="background: #fff;">
<td style="padding: 10px 12px; border: 1px solid #eee;">调用费</td>
<td style="p 12px; border: 1px solid #eee;">按 token 计费</td>
<td style="padding: 10px 12px; border: 1px solid #eee;">0</td>
</tr>
<tr style="background: #f9f9f9;">
<td style="padding: 10px 12px; border: 1px solid #eee;">GPU 服务器</td>
<td style="padding: 10px 12px; border: 1px solid #eee;">0</td>
<td style="padding: 10px 12px; border: 1px solid #eee;">高（A100/H100 月租数万）</td>
</tr>
<tr style="background: #fff;">
<td style="padding: 10px 12px; border: 1px solid #eee;">运维人力</td>
<td style="padding: 10px 12px; border: 1px solid #eee;">0</td>
<td style="padding: 10px 12px; border: 1px solid #eee;">需要专职 MLOps</td>
</tr>
<tr style="background: #f9f9f9;
<td style="padding: 10px 12px; border: 1px solid #eee;">模型更新</td>
<td style="padding: 10px 12px; border: 1px solid #eee;">自动</td>
<td style="padding: 10px 12px; border: 1px solid #eee;">手动，有滞后</td>
</tr>
<tr style="background: #fff;">
<td style="padding: 10px 12px; border: 1px solid #eee;">SLA 保障</td>
<td style="padding: 10px 12px; border: 1px solid #eee;">有</td>
<td style="padding: 10px 12px; border: 1px solid #eee;">自己负责</td>
</tr>
</tbody>
</table>

<p style="margin: 1em 0;"><strong>结论：日均调用量 &lt; 100 万 token 的产品，用开源自部署大概率比闭源 API 贵。</strong></p>

<p style="margin: 1em 0;">Gemma 4 和 Qwen3.6-Plus 都支持通过第三方 API 调用，不一定要自己部署。选型时先算账，再做决定。</p>

<blockquote style="margin: 1.5em 0; padding: 12px 16px; background: #f5f5f7; border-left: 4px solid #6366f1; border-radius: 4px; color: #555;">
<strong>💡 开源不是免费，是把成本从账单转移到了人头。</strong>
</blockquote>

<hr style="border: none; border-top: 1px solid #eee; margin: 2em 0;" />

<h2 style="font-size: 18px; font-weight: bold; color: #1a1a1a; margin: 1.5em 0 0.8em; padding-left: 12px; border-left: 4px solid #6366f1;">🕳️ 坑 3：选了模型，忘了评估「换模型的成本」</h2>

<p style="margin: 1em 0;">这是最隐蔽的坑，也是最多团队踩的坑。</p>

<p style="margin: 1em 0;">今天选了 Gemma 4，三个月后 Gemma 5 出来了，或者竞品用了更好的模型，你换不换？</p>

<p style="margin: 1em 0;">如果你的产品架构是这样的：</p>

<p style="margin: 1em 0; padding: 12px 16px; background: #f5f5f7; border-radius: 4px; font-family: monospace; font-size: 14px; color: #555;">用户输入 → 硬编码调用 Gemma 4 API → 输出</p>

<p style="margin: 1em 0;">换模型 = 改代码 + 重新测试 + 重新上线，最快也要 2 周。</p>

<p style="margin: 1em 0;"><strong>正确的做法是在架构层做模型抽象：</strong></p>

<p style="margin: 1em 0; padding: 12px 16px; background: #f5f5f7; border-radius: 4px; font-family: monospace; font-size: 14px; color: #555;">用户输入 → 模型路由层（可配置） → 任意模型 → 输出</p>

<p style="margin: 1em 0;">这不是过度设计，这是在 AI 模型迭代速度如此之快的时代，<strong>给自己留的后路。</strong></p>

<p style="margin: 1em 0;">PM 在评审技术方案时，要主动问一句：「如果我们三个月后要换模型，改动范围是什么？」</p>

<p style="margin: 1em 0;">这一句话，能帮你识别出 80% 的架构债。</p>

<blockquote style="margin: 1.5em 0; padding: 12px 16px; background: #f5f5f7; border-left: 4px solid #6366f1; border-radius: 4px; color: #555;">
<strong>💡 选模型是一次决策，但架构决定了你未来换模型的自由度。</strong>
</blockquote>

<hr style="border: none; border-top: 1px solid #eee; margin: 2em 0;" />

<h2 style="font-size: 18px; font-weight: bold; color: #1a1a1a; margin: 1.5em 0 0.8em; padding-left: 12px; border-left: 4px solid #6366f1;">✅ 今天的行动清单</h2>

<p style="margin: 1em 0;">如果你的产品正在做 AI 选型，或者已经在用某个模型：</p>

<ul style="margin: 0.8em 0; padding-left: 1.5em;">
<li style="margin: 0.6em 0;">把「参数量」从你的评估维度里删掉，换成「目标场景 benchmark」</li>
<li style="margin: 0.6em 0;">算一下你的月均 token 用量，对比自部署 vs API 的真实成本</li>
<li style="margin: 0.6em 0;">问一下你的技术同学：「换模型需要多久？」——如果答案超过 1 周，架构需要优化</li>
</ul>

<hr style="border: none; border-top: 1px solid #eee; margin: 2em 0;" />

<p style="margin: 1em 0;">开源 AI 的爆发是好事，选择多了，但选择困难症也更严重了。</p>

<p style="margin: 1em 0;"><strong>PM 的价值不是跟上每一个热点，找到真正适合自己产品的那一个。</strong></p>

<p style="margin: 1em 0;">收藏这篇，下次群里又炸模型发布的时候，翻出来对照一下。</p>

<p style="margin: 1em 0;">觉得有用，点个「在看」，让更多 PM 少踩坑。</p>

<p style="margin: 2em 0; color: #999; font-size: 14px; text-align: center;">「产品包工头」，每周陪产品人少走一段弯路。</p>

</section>
"""

title = "开源AI模型又双叒叕爆了，PM选型别再踩这3个坑"
digest = "Google Gemma 4 和 Qwen3.6-Plus 同日发布，AI 模型爆发速度已超过消化速度。作为 PM，这 3 个选型坑你必须提前知道。"

payload = {
    "articles": [{
        "title": title,
        "author": "",
        "digest": digest,
        "content": content,
        "content_source_url": "",
        "thumb_media_id": THUMB_MEDIA_ID,
        "need_open_comment": 1,
        "only_fans_can_comment": 0
    }]
}

data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={ACCESS_TOKEN}"
req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json; charset=utf-8"})

with urllib.request.urlopen(req) as resp:
    result = resp.read().decode("utf-8")
    print(result)
