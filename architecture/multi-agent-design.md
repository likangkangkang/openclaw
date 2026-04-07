# 多 Agent 集群架构设计

> 目标：支持 100 个 Agent 的可扩展架构，含安全与权限管理
> 设计者：KK
> 日期：2026-03-11

---

## 一、整体架构

```
康康（人类授权者）
        │
        ▼
┌───────────────────┐
│   KK Orchestrator  │  ← 主 Agent，唯一与康康直接交互
│   (主会话)         │
└────────┬──────────┘
         │ 任务分发 + 权限下发
    ┌────┴─────────────────────────┐
    │                              │
    ▼                              ▼
Domain Manager A           Domain Manager B
（信息收集域）              （执行操作域）
    │                              │
    ├── Worker A1 (网页抓取)        ├── Worker B1 (飞书操作)
    ├── Worker A2 (GitHub)          ├── Worker B2 (代码执行)
    └── Worker A3 (新闻聚合)        └── Worker B3 (文件管理)
```

**三层结构：**
- **L0 康康** — 人类，最终授权者
- **L1 KK Orchestrator** — 主 Agent，理解意图、拆解任务、协调全局
- **L2 Domain Manager** — 领域管理者（5-10个），管理同类 Worker
- **L3 Worker Agent** — 执行者（最多100个），单一职责

---

## 二、权限模型

### 信任等级

| 等级 | 角色 | 权限范围 |
|------|------|---------|
| T0 | 康康 | 无限制，最终授权 |
| T1 | KK Orchestrator | 全局读写，spawn/kill Agent |
| T2 | Domain Manager | 域内读写，管理下属 Worker |
| T3 | Worker Agent | 最小权限，仅任务所需 |

### 能力沙箱（每个 Worker 的权限清单）

```yaml
# Worker 权限配置示例
worker_web_scraper:
  capabilities:
    - network.read        # 只读网络
  restrictions:
    - no_file_write       # 禁止写文件
    - no_local_exec       # 禁止本地执行
    - no_feishu_api       # 禁止飞书操作

worker_feishu:
  capabilities:
    - feishu.read
    - feishu.write
  restrictions:
    - no_network_external # 只能访问飞书 API
    - no_code_exec        # 禁止执行代码

worker_code_executor:
  capabilities:
    - sandbox.exec        # 只在沙箱内执行
  restrictions:
    - no_network          # 完全断网
    - no_file_outside_sandbox
```

### 任务令牌（Task Token）

每个任务分配唯一 token，Worker 只能操作 token 范围内的资源：

```json
{
  "task_id": "task_20260311_001",
  "issued_by": "kk_orchestrator",
  "worker": "worker_web_scraper",
  "scope": {
    "urls": ["github.com/trending"],
    "timeout_seconds": 30,
    "max_output_bytes": 102400
  },
  "expires_at": "2026-03-11T22:00:00+08:00"
}
```

---

## 三、通信机制

### 阶段一：文件系统（当前可用）

```
~/.openclaw/workspace/
├── agent-registry/          # Agent 注册表
│   ├── workers.json         # 所有 Worker 的能力声明
│   └── health.json          # 健康状态
├── task-queue/              # 任务队列
│   ├── pending/             # 待处理任务
│   ├── running/             # 执行中
│   └── done/                # 已完成
└── agent-results/           # Worker 输出结果
    └── {task_id}.json
```

### 阶段二：Redis（规模扩大后）

- 任务队列：`LPUSH task:pending {task_json}`
- 结果存储：`SET result:{task_id} {result_json} EX 3600`
- 健康心跳：`SET agent:{id}:heartbeat {timestamp} EX 60`

### 阶段三：Kafka（百 Agent 级别）

- 每个 Domain 一个 Topic
- Worker 消费对应 Topic 的任务
- 结果发布到 `results` Topic

---

## 四、Agent 注册与发现

```json
// agent-registry/workers.json
{
  "workers": [
    {
      "id": "worker_web_001",
      "type": "web_scraper",
      "domain": "information",
      "capabilities": ["network.read"],
      "status": "idle",
      "last_heartbeat": "2026-03-11T21:30:00+08:00"
    }
  ]
}
```

KK 按需从注册表选择合适的 Worker，不需要硬编码。

---

## 五、安全机制

### 1. 指令验证
所有下发给 Worker 的指令必须经过 KK 签名，Worker 验证签名后才执行。

### 2. 输出过滤
Worker 的输出在返回给上层前，经过内容过滤器检查（防止数据泄露、注入攻击）。

### 3. 审计日志
```
~/.openclaw/workspace/audit/
└── 2026-03-11.jsonl    # 每行一条操作记录
```

每条记录包含：时间、操作者、操作类型、目标、结果。

### 4. 异常熔断
Worker 连续失败 3 次 → 自动下线，通知 Domain Manager → KK 决定是否重启。

---

## 六、落地路线图

### Phase 1（现在，1-2周）
- [ ] 建立 agent-registry 目录结构
- [ ] KK 实现基础 spawn/kill Worker 能力
- [ ] 第一个 Worker：信息收集（GitHub Trending）
- [ ] 基础审计日志

### Phase 2（1个月）
- [ ] Domain Manager 层
- [ ] 任务令牌机制
- [ ] 3-5 个专职 Worker
- [ ] 健康检查 + 自动重启

### Phase 3（3个月）
- [ ] Redis 替换文件队列
- [ ] 10+ Worker，覆盖主要场景
- [ ] 完整权限沙箱

### Phase 4（6个月）
- [ ] 100 Agent 规模
- [ ] 分布式部署（多机）
- [ ] Kafka 消息总线

---

## 七、奥卡姆剃刀原则

> 如无必要，勿增实体

**不要过早优化：**
- Phase 1 用文件系统就够了，不要上来就搞 Kafka
- 先验证业务逻辑，再优化基础设施
- 每个 Worker 只做一件事，做好一件事

---

_这个文档会随着实践不断更新_
