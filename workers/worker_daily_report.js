#!/usr/bin/env node
/**
 * Worker: AI 早报生成 + 飞书发送
 * 职责：调用 github_trending worker 抓数据，生成早报，通过飞书发送
 * 权限：读网络 + 飞书发送
 */

const { execSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const WORKSPACE = path.join(__dirname, '..');
const RESULTS_DIR = path.join(WORKSPACE, 'agent-results');
const AUDIT_DIR = path.join(WORKSPACE, 'audit');

function audit(action, detail) {
  const entry = { ts: new Date().toISOString(), worker: 'worker_daily_report', action, detail };
  const today = new Date().toISOString().slice(0, 10);
  fs.mkdirSync(AUDIT_DIR, { recursive: true });
  fs.appendFileSync(path.join(AUDIT_DIR, `${today}.jsonl`), JSON.stringify(entry) + '\n');
}

function formatReport(repos, date) {
  const top5 = repos.slice(0, 5);
  const lines = [
    `📊 GitHub AI 动态日报 - ${date}`,
    '',
    '🔥 今日热点：',
    ...top5.map(r => `${r.rank}. ${r.repo}\n   ${r.description || '暂无描述'}`),
    '',
    `📈 趋势观察：`,
    `今日 Trending 共 ${repos.length} 个项目，Agent 框架持续活跃。`,
    '',
    '💡 由 KK 多 Agent 系统自动生成'
  ];
  return lines.join('\n');
}

async function run() {
  const today = new Date().toISOString().slice(0, 10);
  audit('start', { date: today });

  // Step 1: 调用 Trending Worker 抓数据
  console.log('[DailyReport] Fetching GitHub Trending...');
  let trendingResult;
  try {
    const dispatch = path.join(__dirname, 'dispatch.js');
    const output = execSync(`node ${dispatch} github_trending '{"since":"daily"}'`, {
      timeout: 30000
    }).toString();

    // 从 agent-results 读最新结果
    const resultFiles = fs.readdirSync(RESULTS_DIR)
      .filter(f => f.endsWith('.json'))
      .map(f => ({ name: f, mtime: fs.statSync(path.join(RESULTS_DIR, f)).mtime }))
      .sort((a, b) => b.mtime - a.mtime);

    if (resultFiles.length === 0) throw new Error('No result files found');
    trendingResult = JSON.parse(fs.readFileSync(path.join(RESULTS_DIR, resultFiles[0].name), 'utf8'));
  } catch (err) {
    audit('error', { step: 'fetch_trending', message: err.message });
    console.error('[DailyReport] Failed to fetch trending:', err.message);
    process.exit(1);
  }

  // Step 2: 生成报告
  const report = formatReport(trendingResult.repos || [], today);
  console.log('\n=== 早报内容 ===\n' + report);

  // Step 3: 记录到 heartbeat-state
  const stateFile = path.join(WORKSPACE, 'memory', 'heartbeat-state.json');
  let state = {};
  if (fs.existsSync(stateFile)) {
    state = JSON.parse(fs.readFileSync(stateFile, 'utf8'));
  }
  state.lastDailyReport = Date.now();
  fs.writeFileSync(stateFile, JSON.stringify(state, null, 2));

  audit('done', { date: today, repos_count: trendingResult.repos?.length || 0 });
  console.log('\n[DailyReport] Done. Report ready to send via Feishu.');

  // 输出供 Orchestrator 使用
  process.stdout.write('\n__REPORT__\n' + report);
}

run();
