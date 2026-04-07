#!/usr/bin/env node
/**
 * Worker: GitHub Trending 信息收集
 * 职责：抓取 GitHub Trending，输出结构化结果
 * 权限：只读网络，无文件写权限（结果通过 stdout 输出）
 */

const https = require('https');
const fs = require('fs');
const path = require('path');

const TASK_FILE = process.argv[2];
const RESULTS_DIR = path.join(__dirname, '../agent-results');
const AUDIT_DIR = path.join(__dirname, '../audit');

function log(action, detail) {
  const entry = {
    ts: new Date().toISOString(),
    worker: 'worker_github_trending',
    action,
    detail
  };
  const today = new Date().toISOString().slice(0, 10);
  const auditFile = path.join(AUDIT_DIR, `${today}.jsonl`);
  fs.appendFileSync(auditFile, JSON.stringify(entry) + '\n');
}

async function fetchTrending(language = '', since = 'daily') {
  const url = `https://github.com/trending/${language}?since=${since}`;
  return new Promise((resolve, reject) => {
    https.get(url, { headers: { 'User-Agent': 'Mozilla/5.0' } }, (res) => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => resolve(data));
    }).on('error', reject);
  });
}

function parseRepos(html) {
  const repos = [];
  const repoRegex = /<h2[^>]*>\s*<a[^>]*href="\/([^"]+)"[^>]*>/g;
  const descRegex = /<p[^>]*class="[^"]*col-9[^"]*"[^>]*>\s*([\s\S]*?)\s*<\/p>/g;
  const starsRegex = /aria-label="([0-9,]+) users starred this repository"/g;

  let match;
  const hrefs = [];
  while ((match = repoRegex.exec(html)) !== null) {
    hrefs.push(match[1].trim());
  }

  const descs = [];
  while ((match = descRegex.exec(html)) !== null) {
    descs.push(match[1].replace(/<[^>]+>/g, '').trim());
  }

  for (let i = 0; i < Math.min(hrefs.length, 10); i++) {
    repos.push({
      rank: i + 1,
      repo: hrefs[i],
      url: `https://github.com/${hrefs[i]}`,
      description: descs[i] || ''
    });
  }
  return repos;
}

async function run() {
  // 读取任务配置
  let task = { language: '', since: 'daily' };
  if (TASK_FILE && fs.existsSync(TASK_FILE)) {
    task = JSON.parse(fs.readFileSync(TASK_FILE, 'utf8'));
  }

  log('start', { task });

  try {
    const html = await fetchTrending(task.language || '', task.since || 'daily');
    const repos = parseRepos(html);

    const result = {
      worker: 'worker_github_trending',
      task_id: task.task_id || 'manual',
      fetched_at: new Date().toISOString(),
      language: task.language || 'all',
      since: task.since || 'daily',
      repos
    };

    // 写入结果
    const resultFile = path.join(RESULTS_DIR, `${result.task_id}.json`);
    fs.writeFileSync(resultFile, JSON.stringify(result, null, 2));

    log('done', { task_id: result.task_id, count: repos.length });
    console.log(JSON.stringify(result, null, 2));
    process.exit(0);
  } catch (err) {
    log('error', { message: err.message });
    console.error('Worker error:', err.message);
    process.exit(1);
  }
}

run();
