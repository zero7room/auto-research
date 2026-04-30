# Compression Report

Track: claude-code
Phase: phase-002
Compressed version: baseline-v002
Source version: v014
Date: 2026-04-29T11:58:04+00:00

## Candidate Window

- v011
- v012
- v013
- v014
- v015
- v016
- v017
- v018
- v019
- v020
- v021
- v022
- v023
- v024
- v025
- v026
- v027
- v028
- v029
- v030
- v031
- v032
- v033
- v034
- v035
- v036
- v037
- v038
- v039
- v040

## Evaluator Verdict

- Selected source version: v014
- Rationale: v014 is the only retained version in phase-002 with all 7 rubric dimensions saturated at 5 (Req/Arch/Impl/Test/Risk/R&O/Scope). It strictly extends v012 with pure additions (no Changed / Removed entries in v014/diff.md). It already integrates the validated retain chain v011 + v012: `TaskRetryState` schema + 4 events + 4 metrics + acceptance 21–24 (v011), master 重试调度器伪代码 + 单写者锁 + 重启路径 + 验收 25–27 (v012), §23.2.8a 5 类失败模式 + 5 新指标 + 3 新事件 + 验收 28–30 (v014)。v013 与 v015–v040 都是 rejected — v013 因没有严格上升被降级，v015–v040 因 v014 已 7 维全 5 而机械无法严格上升。按 phase-002 guidance "不得继承 rejected 内容直接进 baseline"，必须以 v014 作为机械合法源。

## Composite Rules

- 本目录下的 `requirement.md` 与 `design.md` 是 phase-003 的唯一可用基线（机械源 = v014）。
- baseline-v002 仅包含 v014 retain 主线已验证的内容：`TaskRetryState` schema、failureClass 4 枚举（仅 transient 自动重试）、退避序列 30s/120s/300s、master 重试调度器伪代码（5s 轮询、`state/_locks/retry-scheduler.lock` 单写者、事件先于状态翻转、`lastEventId` 幂等去重）、§17.2 重启扫描 step 6/7（failed 任务保持 failed、调度器 fiber 启动顺序）、§23.2.8a 5 类失败模式 + 对应 §19 指标 + §10.2 事件 + §20.1 测试、`POST /api/tasks/{id}/retry` 手动重试 API、§21 默认值（lock JSON 字段、shutdown timeout、Jaccard 阈值）。
- v015-v040 的所有 hypothesis（blockedReason / SSE custom / stale lock 清理 / 迁移脚本 / 测试矩阵 / circuit breaker / cancel race / plan_update 协作 / owner 校验 / Grafana 布局 / SkillManifest retry_override / 节流 / 归档 / 操作示例 / HA 运行手册 等 22 项）都不直接进 baseline；它们登记在 phase-summaries/phase-002.md 与本文件 `Synthesis Notes / Excluded Ideas` 中作为 phase-003 候选。
- baseline-v002 沿用 phase-002 guidance 的"v1 scope 收敛"原则：governance / audit API / SLA budget split / 多 provider / Plan revision patch 模式 / 多 active task / 自动 promote / 数据库审计仍为 non-goal。
- baseline 默认 critic 规则：retain rule 仍然按"至少一维度严格上升 + 不得跌至 3 以下 + 不得下降超过 1 分 + ambiguity defaults to rejected"执行；compressed baseline 是 score reset，phase-003 的版本对 baseline-v002 严格比较，不与 v014 numeric scorecard 对齐。

## Evolution Explanation

- **What improved**：phase-002 把 baseline-v001（= v002）中分散在 `TaskBudget` 字段 / §9.1 注释 / §17.3 in-flight 算法里的隐式失败重试合同，提升为：
  - 一等数据模型 `TaskRetryState`（v011）；
  - 可单测的 master 重试调度器伪代码（v012）；
  - 5 类生产失败模式的显式风险目录、对应的 5 新指标 + 3 新事件 + 4 失败模式测试（v014）。
  这让"failed-task 自动 + 手动 + 状态机拒绝"三条路径在 schema、状态机、事件、指标、测试五处保持一致；Risk 维度从 baseline-v001 的隐式约束升到全 5 显式覆盖。
- **What was rejected**：
  - v013 试图同时引入 blockedReason + SSE custom payload + 三动作，但因 Scope 维度从 5 降到 4 + 没有任何维度严格上升，被 retain rule 机械降级；它的具体内容在 v015 重新提案时也因 v014 已饱和被机械拒绝。
  - v015–v040 全部是 hypothesis 探索，因 v014 在 v014 处已 7 维全 5、机械上不可能严格上升而被 rejected。这不是内容废弃，而是 retain rule 的机械约束（参见 phase-summaries/phase-002.md）。
- **What was deferred**：blockedReason / SSE custom 事件（v013/v015）、SSE 客户端 ack（v018）、retry storm circuit breaker（v022）、retry × cancel race（v023）、retry × plan_update（v024）、owner 校验（v026）、Grafana 布局（v027）、SkillManifest retry_override（v030/v035）、retry 节流（v031）、events 归档（v034）、运维示例 / 调试手册 / HA 部署运行手册（v037-v039）、TaskList ordering 注脚（v028）、subagent retry 传播（v029）、PII 脱敏（v020）、failureClass eval（v021）、budget × retry 互斥注脚（v019/v032）。
- **建议合并入 baseline-v002 但本次未自动并入**（须手工增量在 phase-003 第一批）：v015 blockedReason + SSE / v017 stale lock 清理 / v033 迁移脚本 / v036 测试矩阵 / v025 e2e 6 步剧本。Evaluator 标记为"safe to merge once schema/state/test/recovery 全部完整"，但本次压缩为防止从 rejected 内容直接派生，仍以纯 v014 内容作为机械源。
- **Why this baseline is safer than carrying the whole candidate window forward**：
  - 避免把"机械上不能严格上升"的版本误用为下一批基线（phase-001 已发生过同类陷阱，phase-002 guidance 明确禁止）。
  - 保持 baseline 与 retain 链一致：每个 retained 版本都对前一 retained 严格上升，链路可审计。
  - hypothesis 入库到 phase-summary 与 compression.md 后，phase-003 仍可低成本调用，不丢内容。

## Compression Quality Gate

- Requirement/design consistency checked: yes — `requirement.md` 与 `design.md` 直接复制自 v014（机械合法 retain），未引入任何 cross-section 变更。
- No unresolved contradiction inherited: yes — v014 自身 7 维全 5、0 contradictions；rejected v013 / v015-v040 内容未被并入。
- v1 scope boundary checked: yes — v014 §23.1 与 phase-002 guidance "v1 收敛"一致；v016/v039 v2 多机内容、v018/v022/v031/v034 等 phase-003 候选未进 baseline。
- Acceptance and recovery behavior checked: yes — 验收 1-30 + §20.1 失败模式测试矩阵 + §17.2 重启扫描 step 6/7 + 5 类调度器失败模式恢复路径全部继承。
- Next-round hypotheses separated from baseline commitments: yes — 22 项 hypothesis 在 phase-summary `Rejected Or Deferred Ideas` 与本文件 `Synthesis Notes / Excluded Ideas` 中按版本登记；不与 baseline 文档混编。

## Synthesis Notes

- baseline-v002 的内容 == v014 内容；不做主动合并 v015-v040 hypothesis，避免引入"未严格通过 critic 的 rejected 内容"。
- phase-003 第一优先合并候选（必须先在新版本里通过 critic 才能成为 retained）：
  1. **v015 blockedReason + SSE custom 三动作**：客户端可视化 retry 状态的最小可行扩展。需要在 §10.2 ExecutorEvent union、§7.3 Task schema、§16 SSE custom 列表、§19 task_blocked_total 指标、§10.1 acceptance、§20 测试同步落地，单一维度（Recovery & observability）严格上升。
  2. **v017 §17.2 stale retry-scheduler.lock 清理伪代码**：补 §17.2 step 7；rename 为 `.stale.<token>` 留审计；写 runtime.jsonl 事件。
  3. **v033 TaskRetryState schema 迁移脚本**：扫 task.json → 复制 budget.maxRetries/attemptCount → 写 task_schema_migrated 事件 → `task.retry is null` 守门。
  4. **v036 retry 测试矩阵 12 行**：把已存在的 §20.1 / §20.2 retry 测试归集到 §20.2.1；不引入新事件 / 指标。
  5. **v025 kill-9 + retry 端到端 6 步剧本**：90s 总时延断言；接 verify 11 + retry 配额。
- 必须遵守的 baseline 约定：每个新 failure mode 必须配 1 个 §19 counter / gauge；每个新事件 kind 必须同时进 §10.2 ExecutorEvent union；每个新 schema 字段必须在 §10.1 acceptance + §20 schema 测试中各 1 条。这是 v014 §23.2.8a 已确立的合并准则。

## Excluded Ideas

未进 baseline-v002（按 v040 附录 A.4.2 backlog 与 phase-summaries/phase-002.md 完整登记）：

- v016 / v039：v2 多机部署 standby master + fencingToken HA 运行手册 — 非 v1 scope，留 v2。
- v013 / v015：blockedReason + SSE custom 三动作 — Synthesis Notes 推荐 phase-003 第一批合并；本次未直接并入。
- v018：SSE 客户端 ack — 依赖 v015 先落地。
- v019 / v032：budget_overflow × retry 互斥注脚 — phase-003 文字增量。
- v020：lastFailureReason PII 脱敏 — phase-003 §18.4 增量。
- v021：failureClass eval 4×50 数据集 — phase-003 第 4 条 eval。
- v022：retry storm circuit breaker — phase-003 retry 风暴防护主题。
- v023：retry × cancel race + task.lastUserSignalAt — phase-003 用户 UX 主题。
- v024：retry × plan_update 协作合同 — phase-003 用户 UX 主题。
- v026：POST /retry owner 校验 — phase-003 §21 行。
- v027：Grafana 5 行布局 + 3 阈值 — phase-003 运维文档。
- v028：retry 不改 TaskList orderedTaskIds 下标 — phase-003 §7.1.1 注脚。
- v029：subagent retry 传播合同 — phase-003 §11.2.1。
- v030 / v035：SkillManifest retry_override + snapshot — phase-003 质量与权限主题。
- v031：retry × notify_bound_channel 节流 — phase-003 retry 风暴主题。
- v034：events.jsonl 64MB / 30d 归档 — phase-003 候选。
- v037 / v038：retry 操作示例 + CriticalNodePolicy 调试运行手册 — phase-003 附录 A.1 / A.2。

phase-001 起承接的硬拒绝（不会被作为 hypothesis 重新提案）：多机部署、Slack/企业微信 provider、prompt 版本化、模型路由 / fallback、自动 promote、数据库审计、合并所有 jsonl 为单文件、subagent 深度 ≥ 2、独立 RetryPolicy、Plan revision patch 模式、多 active task、企业级 RBAC。

## Resume Packet

- 起点：`docs/autoresearch/tracks/claude-code/baseline-v002/`（机械源 = v014）。
- 必读：
  - `baseline-v002/requirement.md` 与 `design.md`（baseline 文档）。
  - `phase-summaries/phase-002.md`（本批方向 + Quality Signals + 22 项 backlog 完整登记）。
  - 本文件（compression.md）`Synthesis Notes / Excluded Ideas`。
  - 下一版本生成的 `cross-route-reference.md`（首次启动时由脚本注入空模板）。
  - 可选：`docs/autoresearch/guidance/phase-003.md`（如果用户写了），覆盖默认方向。
- 关键决策摘要（按重要性递减）：
  1. baseline-v002 的内容 == v014；7 维全 5；下一批的版本必须严格上升某一维度才能 retain。
  2. `TaskRetryState` 是 retain 主线核心 schema；4 事件 + 4 指标 + acceptance 21-24；failureClass 4 枚举；退避 30s/120s/300s。
  3. master 重试调度器：5s 轮询、`state/_locks/retry-scheduler.lock` 单写者、事件先于状态翻转、`lastEventId` 幂等去重。
  4. §23.2.8a 5 类调度器失败模式 + 5 指标 + 3 事件 + 验收 28-30 + §20.1 4 测试。
  5. 所有 phase-002 hypothesis 不在 baseline 中；要继承必须先在新版本里通过 critic。
- 下批起步前必跑：
  - `python3 .claude/skills/autoresearch-docs/scripts/prepare_iteration.py verify --track claude-code --batch-size <N>`，必须通过后再 `next`。
- 下批起步建议第一版本主题：v015 blockedReason + SSE custom（最小可行客户端可视化扩展，单一 R&O 维度严格上升）。
- baseline-v002 不作为未来 compression candidate；下次 compression candidate window 从 phase-003 的 ordinary 版本开始。
