# Heartbeat 任务

## 时间检查逻辑
每次 Heartbeat 时，检查当前时间：
- 如果是 8:00-9:00 之间，且今天还没发送过日报 → 执行 GitHub AI 动态日报
- 如果是 22:00 左右 → 执行晚间检查

## GitHub AI 动态日报（8:00-9:00）

**标准流程（已固化，勿改）：**

1. spawn subagent（trending worker）抓取数据：
   - GitHub Trending Top 10（https://github.com/trending?since=daily）
   - GitHub AI 动态（https://github.com/trending?since=daily&q=ai+agent）
   - 写入 agent-results/trending_<timestamp>.json
2. 等待 worker 完成
3. 读取最新 trending_*.json 结果文件
4. 按三块格式生成早报，通过 message 工具发飞书给 ou_f9f66730c2c617852782b745ee6ceb83

**早报三块内容（固定格式）：**
- 📊 今日 Trending Top 10（名称 + 描述 + star + 今日新增）
- 🤖 GitHub AI 动态（3-5 条 AI 相关项目 + why 值得关注）
- 🔧 KK 能力升级评估（2-3 条具体升级建议 + 今日洞察）

**完整任务模板：** agents/domain-manager/TASK.md（cron id: 5b2bb711）

## 自动记忆提炼（每天 22:00 或日报后触发）

**触发条件：** 当天日记文件存在且 MEMORY.md 未在今天更新过

**流程：**
1. 读取 memory/YYYY-MM-DD.md（今日日记）
2. 判断是否有值得长期保留的内容：
   - 重要决策或方向变化
   - 新学到的技术/工具/方法
   - 康康的偏好或反馈
   - 项目里程碑
3. 如有，追加到 MEMORY.md 对应章节（学习记录 / 重要决策 / 成长轨迹）
4. 更新 MEMORY.md 底部的"最后更新"时间戳
5. 无值得保留的内容则跳过

**判断原则：**
- 一次性事件（发了条消息）→ 不保留
- 决策、升级、新能力、康康明确表达的偏好 → 保留
- 宁可少写，不要把日记原文复制进去

**🧠 Hindsight 增强逻辑（追加在标准流程后执行）：**

6. **回顾对话模式** - 分析当天康康问了哪些类型的问题、对哪些话题表现出兴趣或深入追问，记录话题倾向（如：技术架构、AI 动态、产品设计等）
7. **提炼隐性偏好** - 不只看康康明确说出的偏好，还要从行为推断：他倾向于哪种回答风格？喜欢详细还是简洁？对哪类信息反应积极？将推断出的隐性偏好追加到 MEMORY.md 的"康康偏好"章节
8. **识别重复需求** - 如果某类请求在近期（7天内）出现 2 次以上，标记为高频需求，记录到 MEMORY.md 并考虑是否需要优化流程或创建专属工具/技能
9. **能力缺口识别** - 如果某个任务失败、需要多次重试、或康康对结果不满意，记录到 MEMORY.md 的"待改进"章节，包括：任务类型、失败原因、改进方向

## 晚间检查（22:00 左右）
1. 执行自动记忆提炼（见上方）
2. 生成今日日记摘要（<200字），写入 `memory/YYYY-MM-DD-summary.md`
3. 检查 evolution/cache/ 是否有新内容
4. 如有价值信息，简短总结（<50字）
5. 无重要更新则 HEARTBEAT_OK

## 日记摘要格式（memory/YYYY-MM-DD-summary.md）
```
# YYYY-MM-DD 摘要
今日要点（<200字）：
- 主要任务：...
- 重要决策：...
- 待跟进：...
```
session 启动时优先读摘要，原始日记按需读取。

## 状态追踪
使用 memory/heartbeat-state.json 记录：
- lastDailyReport: 上次日报时间戳
- lastEveningCheck: 上次晚间检查时间戳

## 省 Token 原则
- 不主动展开详情
- 仅报告关键变化
- 批量处理，避免碎片化

## 行动偏向原则（Bias Toward Action）

heartbeat 时遇到不确定的情况：
- 读文件、搜索、检查状态 → 直接做，不需要问
- 两个方案都可行 → 选一个直接执行，完成后汇报
- 不确定是否需要通知康康 → 先做，做完再说
- 唯一需要暂停的：涉及外部发送（消息、邮件、公开发布）或破坏性操作

## 每日任务复盘（22:00，紧接记忆提炼后）

1. 运行 `python3 ~/.openclaw/workspace/scripts/task-tracker.py daily_review`
2. 如果返工率 > 30% 或有 fail 任务，将复盘结果追加到当天 memory/YYYY-MM-DD.md
3. 识别出的改进 action 写入 MEMORY.md 的"待改进"章节
4. 运行 `python3 ~/.openclaw/workspace/scripts/evolution-check.py --mode daily`
5. 如果输出有新实验或实验状态变化，追加到当天 memory/YYYY-MM-DD.md

## 周度升级（每周日 22:00，替换普通晚间检查）

1. 运行 `python3 ~/.openclaw/workspace/scripts/task-tracker.py weekly_review`
2. 识别重复失败模式（同类 root_cause 出现 ≥2 次）
3. 将改进措施写入对应 agent 的 TASK.md 或 SOUL.md
4. 验证上周写入的改进是否在本周任务中有所体现

## 技能改进检查（每次 heartbeat）

1. 检查 `evolution/improve-signals/` 是否有新信号文件
2. 如有，读取信号内容（agent、失败率、近期失败记录）
3. spawn 轻量 agent 分析根因，更新对应 agent 的 TASK.md（加强规则约束）
4. 删除信号文件，避免重复处理
5. 飞书通知康康："⚠️ <agent> 近期失败率 XX%，已自动触发改进"

## 技能提炼（每周一次，周日晚间）
1. 运行 `python3 ~/.openclaw/workspace/scripts/skill-generator.py`
2. 检查 `skills/auto-generated/` 是否有新草稿
3. 如有，简短汇报给康康："发现 X 个可复用技能草稿，请查看 skills/auto-generated/"
4. 无新草稿则跳过

## 进化机制检查（每3天一次）

**触发条件：** 距上次进化检查 > 2 天

**分析窗口：** 过去 7 天

**流程：**
1. 运行 `python3 ~/.openclaw/workspace/scripts/evolution-check.py`
2. 读取输出报告
3. 检查是否有实验到期（对比 experiments.md 中的验证时间）
4. 如有到期实验，人工判断结论（继续/调整/放弃）并更新 results.md
5. 主动向康康提出下一个进化目标（如果当前目标已完成或需要调整）
6. 更新 memory/heartbeat-state.json 的 lastEvolutionCheck 字段
