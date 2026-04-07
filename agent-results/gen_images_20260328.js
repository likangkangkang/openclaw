const puppeteer = require('puppeteer');
const path = require('path');
const fs = require('fs');

const CHROME_PATH = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';

const coverHTML = `<!DOCTYPE html>
<html><head><meta charset="UTF-8">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: 900px; height: 500px; background: #080c14; display: flex; flex-direction: column; justify-content: center; align-items: center; font-family: "PingFang SC", "Hiragino Sans GB", sans-serif; overflow: hidden; }
.tag { background: #6366f1; color: #fff; font-size: 18px; padding: 6px 18px; border-radius: 4px; margin-bottom: 28px; letter-spacing: 2px; }
.title { color: #fff; font-size: 46px; font-weight: 700; text-align: center; line-height: 1.35; max-width: 780px; }
.title em { color: #6366f1; font-style: normal; }
.sub { color: #8b92a5; font-size: 22px; margin-top: 24px; letter-spacing: 1px; }
.dot { width: 6px; height: 6px; background: #6366f1; border-radius: 50%; display: inline-block; margin: 0 8px; vertical-align: middle; }
</style></head>
<body>
  <div class="tag">产品包工头 · AI产品</div>
  <div class="title">你的产品里跑着 <em>AI Agent</em><br>你还在用老方法做 PM？</div>
  <div class="sub"><span class="dot"></span>三层设计思维 · 四个关键问题<span class="dot"></span></div>
</body></html>`;

const content1HTML = `<!DOCTYPE html>
<html><head><meta charset="UTF-8">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: 900px; height: 560px; background: #080c14; display: flex; flex-direction: column; justify-content: center; align-items: center; font-family: "PingFang SC", "Hiragino Sans GB", sans-serif; padding: 40px; }
h2 { color: #6366f1; font-size: 26px; margin-bottom: 32px; letter-spacing: 1px; }
.grid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; width: 100%; }
.card { background: #111827; border: 1px solid #1f2937; border-radius: 10px; padding: 22px 18px; }
.card .num { color: #6366f1; font-size: 32px; font-weight: 700; margin-bottom: 10px; }
.card .label { color: #e5e7eb; font-size: 18px; font-weight: 600; margin-bottom: 8px; }
.card .desc { color: #9ca3af; font-size: 14px; line-height: 1.6; }
</style></head>
<body>
  <h2>Agent 产品设计三层模型</h2>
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
      <div class="desc">Agent 会出错，这不是 bug 是概率。用户感知、回滚、日志、客服介入缺一不可</div>
    </div>
  </div>
</body></html>`;

const content2HTML = `<!DOCTYPE html>
<html><head><meta charset="UTF-8">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: 900px; height: 560px; background: #080c14; display: flex; flex-direction: column; justify-content: center; align-items: center; font-family: "Ping SC", "Hiragino Sans GB", sans-serif; padding: 40px; }
h2 { color: #6366f1; font-size: 26px; margin-bottom: 28px; letter-spacing: 1px; }
.list { width: 100%; display: flex; flex-direction: column; gap: 16px; }
.item { background: #111827; border-left: 4px solid #6366f1; border-radius: 0 8px 8px 0; padding: 16px 20px; display: flex; align-items: flex-start; gap: 14px; }
.item .q { color: #6366f1; font-size: 20px; font-weight: 700; min-width: 28px; }
.item .text { color: #e5e7eb; font-size: 17px; line-height: 1.5; }
.item .text em { color: #9ca3af; font-style: normal; font-size: 14px; display: block; margin-top: 4px; }
</style><>
<body>
  <h2>写 PRD 前，先问自己这四个问题</h2>
  <div class="list">
    <div class="item"><div class="q">Q1</div><div class="text">这个任务，失败的代价是什么？<em>代价越高，越需要人工节点</em></div></div>
    <div class="item"><div class="q">Q2</div><div class="text">用户能判断 Agent 的输出质量吗？<em>不能判断的，不要全自动</em></div></div>
    <div class="item"><div class="q">Q3</div><div class="text">任务是否有明确的完成标准？<em>模糊目标会让 Agent 乱跑</em></div></div>
    <div class="item"><div class="q">Q4</div><div class="text">这个场景，重复性够高吗？<em>低频场景不值得 Agent 化</em></div></div>
  </div>
</body></html>`;

async function screenshot(html, outPath, width, height) {
  const browser = await puppeteer.launch({
    executablePath: CHROME_PATH,
    args: ['--no-sandbox', '--disable-setuid-sandbox']
  });
  const page = await browser.newPage();
  await page.setViewport({ width, height, deviceScaleFactor: 2 });
  await page.setContent(html, { waitUntil: 'networkidle0' });
  const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
  fs.writeFileSync(outPath, buf);
  await browser.close();
  console.log('saved:', outPath);
}

(async () => {
  const base = '/Users/mcdadmin/.openclaw/workspace/agent-results';
  await screenshot(coverHTML,   path.join(base, 'cover_20260328.jpg'),    900, 500);
  await screenshot(content1HTML, path.join(base, 'content1_20260328.jpg'), 900, 560);
  await screenshot(content2HTML, path.join(base, 'content2_20260328.jpg'), 900, 560);
  console.log('ALL DONE');
})();
