const puppeteer = require('/Users/mcdadmin/.openclaw/workspace/node_modules/puppeteer');
const path = require('path');
const fs = require('fs');

const ARTICLE_TITLE = '你的产品里跑着 AI Agent，你还在用老方法做 PM？';
const OUT_DIR = '/Users/mcdadmin/.openclaw/workspace/agent-results';

const coverHTML = `<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: 900px; height: 500px; background: #080c14; display: flex; flex-direction: column; justify-content: center; align-items: center; font-family: "PingFang SC", "Hiragino Sans GB", sans-serif; overflow: hidden; }
.tag { background: #6366f1; color: #fff; font-size: 18px; padding: 6px 18px; border-radius: 4px; margin-bottom: 28px; letter-spacing: 2px; }
.title { color: #fff; font-size: 38px; font-weight: 700; text-align: center; line-height: 1.5; max-width: 780px; }
.title em { color: #6366f1; font-style: normal; }
.sub { color: #8b8fa8; font-size: 20px; margin-top: 24px; letter-spacing: 1px; }
.dot { width: 60px; height: 4px; background: #6366f1; border-radius: 2px; margin-top: 32px; }
</style></head>
<body>
<div class="tag">产品经理 · AI Agent</div>
<div class="title">你的产品里跑着 <em>AI Agent</em><br>你还在用老方法做 PM？</div>
<div class="sub">产品包工头 · 2026</div>
<div class="dot"></div>
</body></html>`;

const content1HTML = `<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: 900px; height: 560px; background: #0f1320; display: flex; flex-direction: column; justify-content: center; align-items: center; font-family: "PingFang SC", "Hiragino Sans GB", sans-serif; padding: 40px; }
h2 { color: #6366f1; font-size: 26px; margin-bottom: 32px; letter-spacing: 1px; }
.grid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; width: 100%; }
.card { background: #1a1f35; border-radius: 12px; padding: 24px 20px; border-top: 3px solid #6366f1; }
.card .num { color: #6366f1; font-size: 32px; font-weight: 700; margin-bottom: 10px; }
.card .label { color: #fff; font-size: 18px; font-weight: 600; margin-bottom: 8px; }
.card .desc { color: #8b8fa8; font-size: 14px; line-height: 1.6; }
</style></head>
<body>
<h2>Agent 产品设计：要多想三层</h2>
<div class="grid">
  <div class="card">
    <div class="num">01</div>
    <div class="label">任务边界</div>
    <div class="desc">Agent 能做什么、不能做什么，通过 Prompt、工具权限、数据范围来约束</div>
  </div>
  <div class="card">
    <div class="num">02</div>
    <div class="label">人机切换节点</div>
    <div class="desc">哪些决策必须人工确认？何时交还控制权给人，比让 AI 做更多更重要</div>
  </div>
  <div class="card">
    <div class="num">03</div>
    <div class="label">失败处理</div>
    <div class="desc">Agent 会出错，这是概率。设计出错后的感知、回滚、追溯和介入机制</div>
  </div>
</div>
</body></html>`;

const content2HTML = `<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: 900px; height: 560px; background: #0f1320; display: flex; flex-direction: column; justify-content: center; align-items: center; font-family: "PingFang SC", "Hiragino Sans GB", sans-serif; padding: 40px; }
h2 { color: #6366f1; font-size: 26px; margin-bottom: 28px; letter-spacing: 1px; }
.list { width: 100%; display: flex; flex-direction: column; gap: 16px; }
.item { background: #1a1f35; border-radius: 10px; padding: 18px 24px; display: flex; align-items: flex-start; gap: 16px; }
.q { color: #6366f1; font-size: 20px; font-weight: 700; min-width: 28px; }
.content .title { color: #fff; font-size: 17px; font-weight: 600; margin-bottom: 4px; }
.content .desc { color: #8b8fa8; font-size: 14px; line-height: 1.5; }
</style></head>
<body>
<h2>判断 Agent 场景是否成立：4 个问题</h2>
<div class="list">
  <div class="item"><div class="q">Q1</div><div class="content"><div class="title">这个任务，失败的代价是什么？</div><div class="desc">代价越高，越需要人工节点</div></div></div>
  <div class="item"><div class="q">Q2</div><div class="content"><div class="title">用户能判断 Agent 的输出质量吗？</div><div class="desc">不能判断的，不要全自动</div></div></div>
  <div class="item"><div class="q">Q3</div><div class="content"><div class="title">任务是否有明确的完成标准？</div><div class="desc">模糊目标会让 Agent 乱跑</div></div></div>
  <div class="item"><div class="q">Q4</div><div class="content"><div class="title">这个场景，重复性够高吗？</div><div class="desc">低频场景不值得 Agent 化</div></div></div>
</div>
</body></html>`;

async function screenshot(html, outPath, width, height) {
  const browser = await puppeteer.launch({
    executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    args: ['--no-sandbox', '--disable-setuid-sandbox']
  });
  const page = await browser.newPage();
  await page.setViewport({ width, height });
  await page.setContent(html, { waitUntil: 'networkidle0' });
  await page.screenshot({ path: outPath, type: 'jpeg', quality: 92 });
  await browser.close();
  console.log('Saved:', outPath);
}

(async () => {
  await screenshot(coverHTML, path.join(OUT_DIR, 'cover_20260327.jpg'), 900, 500);
  await screenshot(content1HTML, path.join(OUT_DIR, 'content1_20260327.jpg'), 900, 560);
  await screenshot(content2HTML, path.join(OUT_DIR, 'content2_20260327.jpg'), 900, 560);
  console.log('All images generated.');
})();
