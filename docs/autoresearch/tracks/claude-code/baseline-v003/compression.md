# Compression Report

Track: claude-code
Phase: phase-003
Compressed version: baseline-v003
Source version: v007
Date: 2026-04-29T16:03:11+00:00

## Candidate Window

- v001
- v002
- v003
- v004
- v005
- v006
- v007
- v008
- v009
- v010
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

## Evaluator Verdict

- Selected source version: v007
- Rationale: v007 是 phase-003 中唯一 7 维全 5 saturated 的 retained 版本，且对 baseline-v002 是纯加法（diff.md `Removed: 无`）。它已机械整合验证过的 retain 链 v001 → v002 → v003 → v005 → v007：v001 `Task.blockedReason` 4 枚举 + SSE custom + 客户端三动作契约 + `task_blocked_total / task_block_resolution_total` + 验收 31-33；v002 §17.2 step 7 stale lock 处理 + `retry_scheduler_lock_reclaimed_total / retry_scheduler_lock_stale_files` + 验收 34；v003 §17.5 `migrate_task_retry_state()` + `Task.schemaVersion: 1|2` + `task_schema_migration_total/_failed_total` + 验收 35-36；v005 §20.2 6 步 kill-9 retry recovery e2e + 90s SLA + §23.2.8c 风险条目 + `RUNTIME_RETRY_REPLAY_DEPTH=100` + 验收 37；v007 §7.3 `lastUserSignalAt/lastUserSignalKind` + §9.1 cancel/pause × retry 优先级合同 + `task_retry_skipped` 事件 + §23.1 6 项 v1 不做项 + 9 条 v1 retry 白名单 + 验收 38-39。v008-v033 全部 saturation rejected，机械上不能作为 source；选 v007 是唯一合法机械源。Scope 维度由 v007 §23.1 黑/白名单显式锁到 5，限制后续 drift。

## Composite Rules

- 本目录下的 `requirement.md` 与 `design.md` 是 phase-004 的唯一可用基线（机械源 = v007）。
- baseline-v003 仅包含 v007 retain 链已验证的内容（v001 + v002 + v003 + v005 + v007 累计）：
  - `Task.blockedReason` 4 枚举 + `Task.schemaVersion: 1|2` + `Task.lastUserSignalAt / lastUserSignalKind`；
  - `BlockedReason / failureClass / 三动作 suggestedActions` 客户端契约；
  - master 重试调度器（§4.7.1 + §17.2 step 7 stale lock + §17.5 migration + §9.1 cancel/pause priority）；
  - `task_blocked / task_block_resolved / task_retry_scheduled / task_retry_exhausted / task_manual_retry_requested / task_state_transition_blocked / retry_scheduler_lock_stolen / task_retry_classification_warning / runtime_shutdown / task_schema_migrated / task_schema_migration_failed / task_retry_skipped` 12 条事件；
  - 16 条 §19 metric（task_blocked_total / task_block_resolution_total / retry_scheduler_*_total / task_retry_classification_warning_total / task_schema_migration_*_total 等）；
  - §20.1 16 类单元测试 + §20.2 kill-9 retry recovery 6 步 e2e + §20.3 三条 agent eval；
  - §21 21 行工程默认值（含 `RUNTIME_RETRY_POLL_MS=5000`、`RUNTIME_RETRY_SHUTDOWN_TIMEOUT_MS=30000`、`RUNTIME_RETRY_REPLAY_DEPTH=100`、kill-9 e2e SLA 90s 等）；
  - §23.1 6 项 v1 不做 retry 扩展（多机 standby、独立 RetryPolicy、SLA budget split、subagent 深度 ≥ 2、circuit breaker、per-tenant 配额）+ 9 条 v1 retry 白名单；
  - §23.2.7 / §23.2.8a / §23.2.8b / §23.2.8c 4 个风险目录小节 + 验收 1-39 全部继承。
- v008-v033 的所有 hypothesis（plan_update 重置 / owner 校验 / notify 节流 / events 归档 / failureClass eval / PII 脱敏 / subagent 边界 / Grafana / runbook / budget 注脚 / ordering 注脚 等共 26 项）都不直接进 baseline；它们登记在 phase-summaries/phase-003.md 与本文件 `Synthesis Notes / Excluded Ideas` 中作为 phase-004 候选。
- baseline-v003 沿用 phase-003 v007 §23.1 的"v1 收敛"原则：governance / audit API / SLA budget split / 多 provider / Plan revision patch 模式 / 多 active task / 自动 promote / 数据库审计 / per-tenant retry 配额 仍为 non-goal。
- baseline 默认 critic 规则：retain rule 仍按"至少一维度严格上升 + 不得跌至 3 以下 + 不得下降超过 1 分 + ambiguity defaults to rejected"执行；compressed baseline 是 score reset，phase-004 的版本对 baseline-v003 严格比较，不与 v007 numeric scorecard 对齐。

## Evolution Explanation

- **What improved**：phase-003 把 baseline-v002 的"单 task retry 合同"扩展到"用户视角 retry 体验 + 升级路径 + 边界守门 + 端到端可观测"完整闭环：
  - **客户端可视化（v001）**：blockedReason 4 枚举 + SSE custom + 三动作面板，让 user 能区分 retry 等待 / 已用尽 / 等待回复 / non_idempotent in-flight 四种语义。
  - **运行时 lock 治理（v002）**：§17.2 step 7 stale lock 处理路径，从隐式约束升到可执行伪代码 + 双事件 + 两条 metric。
  - **升级路径（v003）**：§17.5 migration 脚本 + schemaVersion 守门，让 baseline-v001 → baseline-v003 升级有可审计可回滚的步骤。
  - **端到端 SLA（v005）**：§20.2 6 步 kill-9 e2e + 90s SLA 把 retry 体系最长链路写成可机器执行的剧本，§23.2.8c 风险条目把"事件领先状态 + SIGKILL"窗口风险化。
  - **用户信号 vs 自动 retry 优先级（v007）**：§7.3 lastUserSignalAt + §9.1 cancel/pause race 三条规则 + `task_retry_skipped` 事件，让"用户取消 / 暂停"优先于 master 自动重试。
  - **v1/v2 边界硬编码（v007 §23.1）**：6 项不做 + 9 条白名单把 Scope 从隐式收敛升到强约束，杜绝 phase-004 把 v2 RFC 内容混入 baseline。
- **What was rejected**：v004（重做 v010）测试矩阵、v006（重做 v022）SSE ack、v008 plan_update 重置、v009 owner 校验、v011 notify 节流、v012 events 归档、v013 failureClass eval、v014 PII 脱敏、v015 subagent 边界、v016 Grafana、v017 runbook、v018 budget 注脚、v019 ordering 注脚、v021 policy 重审 — 这 14 项不是内容废弃而是 retain rule 机械约束（v007 已 7 维全 5 saturated）。
- **What was deferred**：phase-004 第一批的强烈合并候选 = v004 / v006 / v008 / v009 / v011 / v012 / v014 / v015 / v018 / v019 / v021；phase-004 第二批运维主题 = v013 / v016 / v017 / v025 / v026。
- **建议合并入 baseline-v003 但本次未自动并入**：见 Synthesis Notes 下推荐合并清单（11 项）。本次压缩为防止从 rejected 内容直接派生，仍以纯 v007 内容作为机械源。
- **Why this baseline is safer than carrying the whole candidate window forward**：
  - 避免把"机械上不能严格上升"的版本误用为下一批基线（phase-001 / phase-002 已发生过同类陷阱，phase-003 guidance 明确禁止）；
  - 保持 baseline 与 retain 链一致：每个 retained 版本（v001 → v002 → v003 → v005 → v007）都对前一 retained 严格上升一维以上，链路可审计；
  - hypothesis 入库到 phase-summary 与 compression.md 后，phase-004 仍可低成本调用，不丢内容；
  - §23.1 黑白名单显式锁定 Scope 维度，防止 phase-004 把 v2 RFC（多机、circuit breaker、独立 RetryPolicy、SLA budget split 等）混入 baseline。

## Compression Quality Gate

- Requirement/design consistency checked: yes — `requirement.md` 与 `design.md` 直接复制自 v007（机械合法 retain），未引入任何 cross-section 变更；39 条验收 + 12 个事件 kind + 16 条 §19 metric + 21 行 §21 默认值与设计文档完全对齐。
- No unresolved contradiction inherited: yes — v007 自身 7 维全 5、0 contradictions；rejected v008-v033 内容未被并入；§23.1 6 项 v1 不做项与 §10.1 验收 1-39 / §17.5 迁移路径 / §17.2 stale lock 路径无任何矛盾。
- v1 scope boundary checked: yes — §23.1 显式 6 项 retry 扩展 v1 不做项（多机 / 独立 RetryPolicy / SLA budget split / subagent 深度 ≥ 2 / circuit breaker / per-tenant 配额）+ 9 条 v1 retry 白名单把 Scope 锁到 5；phase-003 saturation 阶段所有 v2 RFC 已显式排除。
- Acceptance and recovery behavior checked: yes — 验收 1-39 + §20.1 16 类单元测试 + §20.2 kill-9 retry recovery 6 步 e2e（90s SLA）+ §17.2 stale lock 重启扫描 step 7 + §17.5 migration 6 步测试 + §23.2.8c 风险条目恢复路径全部继承。
- Next-round hypotheses separated from baseline commitments: yes — 26 项 hypothesis 在 phase-summary `Rejected Or Deferred Ideas` 与本文件 `Synthesis Notes / Excluded Ideas` 中按版本登记；不与 baseline 文档混编。

## Synthesis Notes

- baseline-v003 的内容 == v007 内容；不做主动合并 v008-v033 hypothesis，避免引入"未严格通过 critic 的 rejected 内容"。
- phase-004 第一优先合并候选（必须先在新版本里通过 critic 才能成为 retained）：
  1. **v004（重做 v010）retry 测试矩阵 12 行**：归集 §20.1 现有 retry 测试到 §20.2.1；CI gate；不引入新 schema/event/metric。
  2. **v006（重做 v022）SSE 客户端 ack 协议**：§16.1 ack 协议 + §16.2 server replay 窗口 + 3 metric (`sse_ack_missing_total / sse_replay_emitted_total / sse_replay_truncated_total`) + 3 默认值 + §20.1 测试 + 验收 38。
  3. **v008 plan_update × retry 配额重置**：§9.1 plan_update 在 failed 状态下 reset attemptCount/failureClass/nextRetryAt + `task_retry_reset_by_plan_update` 事件 + §20.1 配对测试 + 验收 40。
  4. **v009 POST 三动作 owner 校验**：`task_action_denied` 事件 + `task_action_denied_total{action, reason}` metric + 终态拒绝（completed / cancelled）路径 + §20.1 测试 + 验收 41。
  5. **v011 retry × notify_bound_channel 节流**：(taskId, providerId, target) 15min 窗口 + `notify_throttled` 事件 + `notify_throttled_total{provider, reason}` metric + §10.1 验收 42。
  6. **v012 events.jsonl 64MB / 30d 归档**：rotate 到 `events-archive/<date>.jsonl.gz` + `events_jsonl_rotated_total{taskId, reason}` + `events_jsonl_active_size_bytes` gauge + 验收 43。
  7. **v014 lastFailureReason PII 脱敏**：写盘前过 §18.4 sanitize；不影响 LLM 内存上下文。
  8. **v015 retry × subagent 不级联合同**：§11.2.1 子节明确 retry 不级联到 subagent；与 §23.1 第 (d) 项一致。
  9. **v018 budget_overflow × retry 互斥注脚**：§9.1 注脚；不引入新事件。
  10. **v019 TaskList ordering retry 不重排注脚**：§7.1.1 注脚；不引入新事件。
  11. **v021 retry × CriticalNodePolicy 重审契约**：§15 注脚；retry 重做工具调用必须重新评估 policy。
- 必须遵守的 baseline 约定：每个新 failure mode 必须配 1 个 §19 counter / gauge；每个新事件 kind 必须同时进 §10.2 ExecutorEvent union；每个新 schema 字段必须在 §10.1 acceptance + §20 schema 测试中各 1 条。这是 v014 §23.2.8a 已确立、v007 §23.1 reaffirmed 的合并准则。
- phase-004 batch size 建议 10-15 轮（小于 phase-003 的 33 轮），减少 saturation 阶段的浪费；预留 60% 轮次给 v008-v021 合并候选，30% 给运维主题（v013 / v016 / v017 / v025 / v026），10% 给非 retry 失败模式（channel inbound 重投递、SSE replay correctness、artifact 一致性、skill load 风暴）。

## Excluded Ideas

未进 baseline-v003（按 phase-summaries/phase-003.md 完整登记，按 v033/research-log.md 留备）：

- v020 SkillManifest `retry_override`（v030/v035）— v007 §23.1 第 (b) 项显式 v1 不做；不进 baseline，不进 phase-004。
- v023 retry storm circuit breaker（v022）— v007 §23.1 第 (e) 项显式 v1 不做；不进 baseline，不进 phase-004。
- v024 retry 跨 thread 协作 — v1 thread 隔离原则下不允许；v2 RFC。
- v027 retry × multi-binding 扇出 — multi-channel coordination 复杂度，v2 RFC。
- v028 retry 自定义退避策略 — 与 §21 固定 30/120/300s 三段退避冲突，v2 RFC。
- v030 retry × subagent 限并发 — 与 v007 §23.1 第 (d) 项重叠；v2 RFC。
- v033 retry 影响 task 优先级 — 与 §6.3 + v019 TaskList 顺序原则冲突，不并入。
- v022 SSE 客户端 ack 重做 — 与 v006 重复；只保留 v006 形态作为 phase-004 候选 #2。
- v029 retry × ChannelProvider 失败边界 — 已在 §23.2.6 处理；不需要新章节。
- v031 retry × plan revision rebase — 与 v008 重复；只保留 v008 形态。
- v032 retry × task budget 配合策略 — 已在 v018 注脚覆盖；不需要新章节。

phase-001 / phase-002 起承接的硬拒绝（不会被作为 hypothesis 重新提案）：多机部署、Slack/企业微信 provider、prompt 版本化、模型路由 / fallback、自动 promote、数据库审计、合并所有 jsonl 为单文件、subagent 深度 ≥ 2、独立 RetryPolicy、Plan revision patch 模式、多 active task、企业级 RBAC、SLA budget split、per-tenant retry 配额、retry circuit breaker、retry × thread 共享。

## Resume Packet

- 起点：`docs/autoresearch/tracks/claude-code/baseline-v003/`（机械源 = v007）。
- 必读：
  - `baseline-v003/requirement.md` 与 `design.md`（baseline 文档）。
  - `phase-summaries/phase-003.md`（本批方向 + Quality Signals + 26 项 backlog 完整登记）。
  - 本文件（compression.md）`Synthesis Notes / Excluded Ideas`。
  - 下一版本生成的 `cross-route-reference.md`（首次启动时由脚本注入空模板）。
  - 可选：`docs/autoresearch/guidance/phase-004.md`（如果用户写了），覆盖默认方向。
- 关键决策摘要（按重要性递减）：
  1. baseline-v003 的内容 == v007；7 维全 5；下一批的版本必须严格上升某一维度才能 retain。
  2. retry 体系：4 枚举 blockedReason + schemaVersion=2 + lastUserSignalAt + 12 事件 + 16 metric + 39 验收 + §17.5 migration + §17.2 step 7 stale lock + §20.2 90s e2e SLA + §23.1 6 项不做 + 9 条白名单。
  3. 用户路径：客户端三动作面板（retry/skip/cancel）+ POST API + `task_blocked` SSE custom + `task_block_resolved` 事件先于状态翻转。
  4. 调度器：5s 轮询 + `state/_locks/retry-scheduler.lock` 单写者 + lease 60s + fencingToken + graceful shutdown 30s + replay depth 100 + classification warning Jaccard < 0.5。
  5. 所有 phase-003 v008-v033 hypothesis 不在 baseline 中；要继承必须先在新版本里通过 critic。
- 下批起步前必跑：
  - `python3 .claude/skills/autoresearch-docs/scripts/prepare_iteration.py verify --track claude-code --batch-size <N>`，必须通过后再 `next`。
- 下批起步建议第一版本主题：v008 plan_update × retry 配额重置（与 v007 cancel/pause priority 对称，单一 Architecture 维度严格上升的最强候选）；如果 phase-004 指南另有方向以指南为准。
- baseline-v003 不作为未来 compression candidate；下次 compression candidate window 从 phase-004 的 ordinary 版本开始。
