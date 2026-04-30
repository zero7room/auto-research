# Phase Summary

Track: claude-code
Phase: phase-002
Batch size: 30
Covered versions: v011-v040
Latest retained: v014
Date: 2026-04-29T11:54:55+00:00

## Batch Direction

本批以"failed-task 受控重试"为主线把 baseline-v001 中分散在 `TaskBudget` 字段、§9.1 状态机注释、§17.3 in-flight 算法里的隐式重试合同提升为一等模型，并把生产化所需的失败模式、调度器实现、运维路径全部摊开：

- v011-v014 是 retain 主线：v011 引入 `TaskRetryState` schema + 4 事件 + 4 指标 + acceptance；v012 给 master 重试调度器伪代码 + 单写者锁 + 重启路径；v013 试图重新引入 blockedReason / SSE custom（被机械拒绝，因 v014 已饱和）；v014 把 5 类调度器失败模式（lock 切换、fiber stall、replay 修复、误标 failureClass、graceful shutdown）显式纳入 §23.2.8a 风险目录，全部接 §19 指标，让 Risk 维度从 4 升 5、整体 7 维全 5。
- v015-v040 是 hypothesis backlog：v014 已 7 维全 5 后任何后续版本都不能机械"严格上升"，所以全部被 critic 按 retain rule 降级为 rejected。但内容没废：22 项 hypothesis 在 v040 附录 A.4.2 做了完整登记，phase-002 Evaluator 可以从中选材合并入 baseline-v002。
- 本批没有把 governance / audit API / SLA budget split / 多 provider 等扩张内容拉进来；严格按 phase-002 guidance "v1 收敛"执行。

## Version Outcomes

| Version | Decision | Scores |
| --- | --- | --- |
| v011 | retained | Req=5, Arch=5, Impl=4, Test=5, Risk=4, R&O=5, Scope=4 |
| v012 | retained | Req=5, Arch=5, Impl=5, Test=5, Risk=4, R&O=5, Scope=5 |
| v013 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=4, R&O=5, Scope=4 |
| v014 | retained | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v015 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v016 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v017 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v018 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v019 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v020 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v021 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v022 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v023 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v024 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v025 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v026 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v027 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v028 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v029 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v030 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v031 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v032 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v033 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v034 | rejected | Req=5, Arch=5, Impl=4, Test=4, Risk=4, R&O=4, Scope=4 |
| v035 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v036 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v037 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v038 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v039 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v040 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |

## Quality Signals

- Evidence density: v014 把 v002 baseline + v011-v012 retry 主线整合为 7 维全 5 saturated baseline；v015-v040 各自附加 1-3 项 hypothesis（合计 22 项），全部以 design 章节段落或附录形式留存，可被 Evaluator 引用。
- Unresolved ambiguity count: v014 之后没有再产生未解决歧义（v011 唯一歧义"master 调度器与 nextRetryAt 交互"在 v012 §4.7.1 已解）；v013 的 blockedReason / SSE 路径是已知缺口（客户端可视化 retry 状态），尚未合并入 retain 链。
- Contradiction count: 0 — `TaskBudget.maxRetries / attemptCount` 在 v011 已迁移到 `TaskRetryState`，v033 hypothesis 给出迁移脚本；其它版本内容均与 v014 不冲突。
- Acceptance-test coverage: v014 §10.1 验收 21–30 + §20.1 测试矩阵覆盖 transient / 三非 transient / 用户手动 / 锁切换 / shutdown / replay / 误标诊断；v036 §20.2.1 12 行测试矩阵显式归集；v025 e2e kill-9 + retry 6 步剧本是端到端补充。
- Implementation taskability: v014 baseline 可拆为 5 个 PR — schema 迁移、调度器 fiber、状态机改写、metric 集成、风险章节文档；v015 / v017 / v033 / v036 backlog 各自是 1 个独立 PR。
- Novelty worth adopting: v015 blockedReason + SSE custom payload（让客户端可视化 retry 状态）、v017 stale lock 清理（生产必备）、v033 schema 迁移脚本（升级路径必备）、v036 测试矩阵 12 行（QA 必备）— 这 4 项是建议合并入 baseline-v002 的最小附加集；其它 18 项归 phase-003 候选。

## Retained Decisions

- v011 retained：`TaskRetryState` 一等记录（7 字段）+ failureClass 4 枚举（仅 transient 自动）+ 退避 30s/120s/300s + 4 事件（task_retry_scheduled / task_retry_exhausted / task_manual_retry_requested / task_state_transition_blocked）+ 4 指标 + 验收 21-24。`TaskBudget.maxRetries / attemptCount` 从 budget 移到 retry。
- v012 retained：master 重试调度器伪代码（`RUNTIME_RETRY_POLL_MS=5000`）+ `state/_locks/retry-scheduler.lock` 单写者 + 事件先于状态翻转 + `lastEventId` 幂等去重 + §17.2 重启扫描 step 6/7 + `POST /api/tasks/{id}/retry` 手动重试 API + 验收 25-27。
- v014 retained：§23.2.8a 5 类调度器失败模式 + 5 新指标（lock_stolen / lag_ms / replay_corrected / classification_warning / shutdown）+ 3 新事件（retry_scheduler_lock_stolen / task_retry_classification_warning / runtime_shutdown）+ §21 默认值 3 行（lock 字段、shutdown timeout、Jaccard 阈值）+ §20.1 4 失败模式测试 + 验收 28-30。Risk 4→5，7 维全 5。

## Rejected Or Deferred Ideas

被 critic 按 retain rule（v014 已 7 维全 5）机械降级为 rejected 的内容（按 v040 附录 A.4.2 完整登记）：

- v013 / v015：`Task.blockedReason` 四枚举 + SSE custom 事件 payload + 三动作（重试 / 跳过 / 取消）— 建议合并入 baseline-v002（最小可行客户端可视化扩展）。
- v016 / v039：v2 多机部署 standby master + fencingToken — 留作 v2 hypothesis，**不并入** v1。
- v017：§17.2 stale retry-scheduler.lock 清理伪代码 — 建议合并（生产必备）。
- v018：SSE 客户端 ack 机制 — phase-003 候选。
- v019 / v032：budget_overflow × retry 互斥合同澄清 — phase-003 文字注脚。
- v020：`lastFailureReason` PII 脱敏 — phase-003 §18.4 增量。
- v021：failureClass eval 4×50 数据集 — phase-003 候选第 4 条 eval。
- v022：retry storm circuit breaker — phase-003 候选。
- v023：retry × cancel race 决策 + `task.lastUserSignalAt` — phase-003 候选。
- v024：retry × plan_update 协作合同 — phase-003 候选。
- v025：kill-9 + retry e2e 6 步剧本 — 建议合并（已存在 §20.2 增量）。
- v026：POST /retry owner 校验 — phase-003 §21 行。
- v027：Grafana 5 行布局 + 3 阈值 — phase-003 运维文档。
- v028：retry 不改 TaskList orderedTaskIds 下标 — phase-003 §7.1.1 注脚。
- v029：subagent retry 传播合同 — phase-003 §11.2.1。
- v030 / v035：SkillManifest retry_override + snapshot — phase-003 候选。
- v031：retry × notify_bound_channel 节流 — phase-003 候选。
- v033：TaskRetryState 迁移脚本伪代码 — 建议合并（升级路径必备）。
- v034：events.jsonl 64MB / 30d 归档 — phase-003 候选。
- v036：retry 测试矩阵 12 行 — 建议合并（QA 必备）。
- v037 / v038：retry 操作示例 + CriticalNodePolicy 调试运行手册 — phase-003 附录。
- v039：master HA 部署运行手册 — v2 阶段，**不并入** v1。

显式拒绝（phase-001 起承接）：多机部署、Slack/企业微信 provider、prompt 版本化、模型路由、自动 promote、数据库审计、合并 jsonl、subagent 深度 ≥ 2、独立 RetryPolicy。

## Cross-Route Signals

- 本路线 v011 借用 codex/baseline-v001 的"`TaskRetryState` 一等记录 + failureClass 4 枚举 + transient-only 自动重试 + 退避调度 + 四事件"骨架，但全部用 claude-code 命名风格重写（`task.retry`、`Task.lastUserSignalAt`、`retry_scheduler_lock_stolen`），未照搬 codex 的 `pending_audit_repair` / `PolicyChangeLog` / governance API。
- 本路线 v014 引入"`retry_scheduler.lock` JSON 字段 + lease + fencingToken"借用 codex baseline-v001 §17 fencing token 机制思路，但本路线显式列出锁文件 4 字段，与 codex 的 `.runtime-info.json fencingTokenSeed` 对齐但字段名独立。
- 本路线明确拒绝 codex baseline-v001 的 governance / audit API / SLA budget split 路径直接搬运；这些都需要先在本路线完成 schema/state/test/recovery 五处一致性后再考虑。
- 跨路线分数不可比；codex 路线状态请通过 `prepare_iteration.py status` 单独查看。

## Direction For Next Batch

phase-003 起从 baseline-v002 出发；按以下优先级处理：

1. **第一优先**：把 phase-002 backlog 中已建议合并入 baseline-v002 的 4 项（v015 blockedReason+SSE / v017 stale lock 清理 / v033 迁移脚本 / v036 测试矩阵 / 加 v025 e2e 剧本）做最终落地校验；任何缺 schema / state / test / recovery 的项必须补全才能继续 retain。
2. **第二优先**：phase-003 应着重处理与"客户端 retry 状态可见性 + 用户手动重试 UX"相关的 backlog（v018 SSE ack、v023 cancel race、v024 plan_update 协作、v026 owner 校验）。这些一起组成"用户视角下 retry 体验"主题。
3. **第三优先**：把 v022 circuit breaker、v031 notify 节流、v034 events 归档作为"retry 风暴防护"主题；它们彼此独立但互补。
4. **第四优先**：v021 failureClass eval、v030/v035 SkillManifest retry_override 是"质量与权限"主题；可与第二优先并行。
5. **不要做**：v016 / v039 v2 多机内容、v037 / v038 运维手册扩张；都是 v2 阶段或 v1 之外的 ops 内容，phase-003 仍按 phase-002 guidance "v1 收敛"执行。
6. 启动前必跑 `prepare_iteration.py verify --track claude-code --batch-size <N>`；每轮 critic 必须明确依据 retain rule（baseline-v002 也会在某些维度饱和），需要新版本严格上升某一维度才能 retain。

## Context Reset Packet

- Start the next batch from this track's latest retained version only.
- If `docs/autoresearch/guidance/phase-003.md` exists, read it as user guidance for the next batch. If it does not exist, continue from this phase summary's `Direction For Next Batch`.
- Read this phase summary, the latest retained `requirement.md` and `design.md`, latest retained `next-hypotheses.md`, and the new version's generated `cross-route-reference.md`.
- Do not rely on prior chat context; restate assumptions from files before editing the next version.
