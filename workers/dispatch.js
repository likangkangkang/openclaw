#!/usr/bin/env node
/**
 * KK Orchestrator - 任务下发工具
 * 用法：node dispatch.js <worker_type> [options_json]
 * 示例：node dispatch.js github_trending '{"language":"","since":"daily"}'
 */

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

const WORKSPACE = path.join(__dirname, '..');
const TASK_QUEUE = path.join(WORKSPACE, 'task-queue');
const WORKERS_DIR = path.join(WORKSPACE, 'workers');
const REGISTRY = path.join(WORKSPACE, 'agent-registry', 'workers.json');
const AUDIT_DIR = path.join(WORKSPACE, 'audit');

function genTaskId() {
  const now = new Date();
  const ts = now.toISOString().replace(/[-:T.Z]/g, '').slice(0, 14);
  return `task_${ts}_${Math.random().toString(36).slice(2, 6)}`;
}

function audit(action, detail) {
  const entry = { ts: new Date().toISOString(), actor: 'kk_orchestrator', action, detail };
  const today = new Date().toISOString().slice(0, 10);
  fs.mkdirSync(AUDIT_DIR, { recursive: true });
  fs.appendFileSync(path.join(AUDIT_DIR, `${today}.jsonl`), JSON.stringify(entry) + '\n');
}

function dispatch(workerType, options = {}) {
  const taskId = genTaskId();
  const task = { task_id: taskId, worker_type: workerType, issued_at: new Date().toISOString(), ...options };

  // 写入 pending 队列
  const taskFile = path.join(TASK_QUEUE, 'pending', `${taskId}.json`);
  fs.writeFileSync(taskFile, JSON.stringify(task, null, 2));
  audit('dispatch', { task_id: taskId, worker_type: workerType });

  console.log(`[Orchestrator] Task dispatched: ${taskId}`);

  // 移到 running
  const runningFile = path.join(TASK_QUEUE, 'running', `${taskId}.json`);
  fs.renameSync(taskFile, runningFile);

  // 执行 Worker
  const workerScript = path.join(WORKERS_DIR, `worker_${workerType}.js`);
  if (!fs.existsSync(workerScript)) {
    console.error(`Worker not found: ${workerScript}`);
    process.exit(1);
  }

  try {
    console.log(`[Orchestrator] Running worker: ${workerType}...`);
    const output = execSync(`node ${workerScript} ${runningFile}`, { timeout: 30000 }).toString();
    const result = JSON.parse(output);

    // 移到 done
    const doneFile = path.join(TASK_QUEUE, 'done', `${taskId}.json`);
    fs.renameSync(runningFile, doneFile);

    audit('complete', { task_id: taskId, result_count: result.repos?.length || 0 });
    console.log(`[Orchestrator] Task complete: ${taskId}`);
    return result;
  } catch (err) {
    audit('error', { task_id: taskId, message: err.message });
    console.error(`[Orchestrator] Task failed: ${err.message}`);
    process.exit(1);
  }
}

// CLI 入口
const workerType = process.argv[2];
const options = process.argv[3] ? JSON.parse(process.argv[3]) : {};

if (!workerType) {
  console.log('Usage: node dispatch.js <worker_type> [options_json]');
  console.log('Example: node dispatch.js github_trending \'{"since":"daily"}\'');
  process.exit(0);
}

const result = dispatch(workerType, options);
console.log('\n=== Result ===');
if (result.repos) {
  result.repos.forEach(r => console.log(`${r.rank}. ${r.repo} - ${r.description}`));
}
