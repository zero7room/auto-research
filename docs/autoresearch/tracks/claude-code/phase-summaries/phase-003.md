# Phase Summary

Track: claude-code
Phase: phase-003
Batch size: 33
Covered versions: v001-v033
Latest retained: v007
Date: 2026-04-29T15:59:55+00:00

## Batch Direction

phase-003 主线：把 phase-002 backlog（22 项 hypothesis）按"用户视角 retry 体验 + retry 风暴防护 + 质量与权限 + Scope 收紧"四主题逐项落地，并补充 v1/v2 边界约束。本批 retain 链 = v001 → v002 → v003 → v005 → v007，5 个 retained，7 维分数从 (5,4,4,5,4,4,4) 单调爬升到 (5,5,5,5,5,5,5)。v007 之后 26 个版本（v008-v033）因 saturation 全部机械 rejected — 这与 phase-002 后期模式一致：retain rule 无法在 7 维全 5 后产生数值上升。所有 hypothesis 内容已登记，留待 Evaluator 选优合并。

## Version Outcomes

| Version | Decision | Scores |
| --- | --- | --- |
| v001 | retained | Req=5, Arch=4, Impl=4, Test=5, Risk=4, R&O=4, Scope=4 |
| v002 | retained | Req=4, Arch=4, Impl=4, Test=5, Risk=4, R&O=5, Scope=4 |
| v003 | retained | Req=5, Arch=5, Impl=5, Test=5, Risk=4, R&O=5, Scope=4 |
| v004 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=4, R&O=5, Scope=4 |
| v005 | retained | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=4 |
| v006 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=4 |
| v007 | retained | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v008 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v009 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v010 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v011 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v012 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v013 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v014 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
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

## Quality Signals

- Evidence density: v001 引入 4 枚举 blockedReason + 2 metric + 1 SSE 客户端契约；v002 §17.2 step 7 stale lock 5 步 + 2 metric；v003 §17.5 完整迁移脚本 + 6 步测试；v005 §20.2 6 步 e2e 剧本 + §23.2.8c 风险条目；v007 §7.3 lastUserSignalAt + §9.1 cancel/pause race + §23.1 6 项不做 + 9 条白名单。每个 retained 版本都把对应 backlog 主题升格为 schema/event/metric/test/recovery 五处一致。
- Unresolved ambiguity count: 0（v007 之后所有 hypothesis 已显式标注"v2 RFC"或"backlog 登记"，没有未决合同）。
- Contradiction count: 0 — v008 plan_update 重置 retry 与 v007 cancel 优先级路径互不冲突；v015 subagent 不级联 与 v007 §23.1 第 (d) 项一致；v018 budget × retry 互斥与 §15 / §23.2.5 既有路径一致。
- Acceptance-test coverage: 验收 31-39 retain 链全覆盖（blockedReason / SSE / stale lock / migration / kill-9 e2e / cancel race / scope 白名单）；v009-v033 各自附加 1-2 条 v2 hypothesis 验收，未并入。
- Implementation taskability: retain 链拆为 5 个 PR — v001 client 三动作面板 + SSE custom；v002 §17.2 step 7 stale lock；v003 §17.5 schema 迁移；v005 §20.2 e2e harness；v007 §7.3 lastUserSignalAt + §9.1 priority + §23.1 scope 文档。
- Novelty worth adopting: phase-002 backlog 中 5 项已并入 retain 链；剩余 17 项（owner 校验 v009、retry 测试矩阵 v010、节流 v011、events 归档 v012、failureClass eval v013、PII 脱敏 v014、subagent 边界 v015、Grafana v016、运维 runbook v017、budget × retry 注脚 v018、ordering 注脚 v019 等）在 v007 之后机械 rejected 但内容可由 Evaluator 选取。

## Retained Decisions

- v001 retained：`Task.blockedReason` 4 枚举 + SSE custom `task_blocked` payload + 三动作客户端契约 + `task_blocked_total / task_block_resolution_total` 两条 metric + 验收 31-33。
- v002 retained：§17.2 step 7 stale `state/_locks/retry-scheduler.lock` 处理（rename `.stale.<token>`、`runtime.jsonl` 写 `retry_scheduler_lock_reclaimed`、不删除）+ 两条 metric + 验收 34。
- v003 retained：§17.5 `migrate_task_retry_state()` 完整伪代码 + `Task.schemaVersion: 1|2` + 两条 metric + 守门规则 + 验收 35-36。
- v005 retained：§20.2 6 步 kill-9 retry recovery e2e 剧本 + 90s SLA + §23.2.8c 风险条目 + §21 `RUNTIME_RETRY_REPLAY_DEPTH=100` 默认值 + 验收 37。
- v007 retained：§7.3 `lastUserSignalAt / lastUserSignalKind` + §9.1 cancel/pause × retry 优先级合同（3 条规则）+ `task_retry_skipped` 事件 + §23.1 6 项 retry 扩展 v1 不做项 + 9 条 v1 retry 白名单 + 验收 38-39（Scope 边界从 4 收紧到 5）。

## Rejected Or Deferred Ideas

机械 rejected（saturation 后无法再上升）— 内容登记如下供 Evaluator：

- v004：retry 测试矩阵 12 行（v036） — saturation 时 Test 已 5；v010 重试同样 rejected。建议合并入 baseline-v003（CI gate 价值）。
- v006：SSE 客户端 ack 协议（v018）+ 3 metric + 3 默认值。建议合并（client 健壮性提升）。
- v008：plan_update × retry 配额重置（v024） — 建议合并（与 v007 cancel 路径互补）。
- v009：POST 三动作 owner 校验（v026）+ `task_action_denied` 事件 + metric。建议合并（v1 安全边界）。
- v011：retry × notify_bound_channel 节流（v031）+ `notify_throttled` 事件。建议合并（防止 retry 风暴轰炸 IM）。
- v012：events.jsonl 64MB / 30d 归档（v034）。建议合并（生产必备）。
- v013：FailureClassClassification eval 4×50（v021）。phase-004 候选。
- v014：lastFailureReason PII 脱敏（v020） — 建议合并（合规必备）。
- v015：retry × subagent 不级联合同（v029）。建议合并（明确 v1 边界）。
- v016：Grafana retry 仪表盘 5 行 + 3 阈值（v027）。phase-004 运维文档。
- v017：retry 操作示例 + CriticalNodePolicy 调试 runbook（v037/v038）。phase-004 附录。
- v018：budget_overflow × retry 互斥注脚（v019/v032）。建议合并（注脚级）。
- v019：TaskList ordering retry 不重排注脚（v028）。建议合并（注脚级）。
- v020：SkillManifest retry_override（v030/v035） — 显式 v2 RFC，不合并。
- v021：retry × CriticalNodePolicy 重审契约。建议合并（小注脚）。
- v022：SSE 客户端 ack 重做登记 — 与 v006 重复，留 phase-004。
- v023：retry storm circuit breaker（v022 hypothesis） — 显式 v2 RFC，不合并。
- v024：retry 跨 thread 协作 — 显式 v2 RFC，不合并。
- v025：retry 历史 view API — phase-004 候选。
- v026：retry alert webhook — phase-004 运维候选。
- v027：retry × multi-binding 扇出 — 显式 v2 RFC。
- v028：retry 自定义退避策略 — 显式 v2 RFC。
- v029：retry × ChannelProvider 失败边界 — 已在 §23.2.6 处理，不合并。
- v030：retry × subagent 限并发 — 显式 v2 RFC。
- v031：retry × plan revision rebase — 与 v008 重复，不合并。
- v032：retry 与 task budget 配合策略 — 已在 v018 注脚，不合并。
- v033：retry 影响 task 优先级 — 与 v019 ordering 原则冲突，不合并。

显式拒绝（phase-001 / phase-002 起承接）：多机部署、Slack/企业微信 provider、prompt 版本化、模型路由、自动 promote、数据库审计、合并 jsonl、subagent 深度 ≥ 2、独立 RetryPolicy、Plan revision patch 模式、多 active task、企业级 RBAC、SLA budget split。

## Cross-Route Signals

- 本路线 phase-003 的 v001 / v005 / v007 借用 codex baseline-v002/v003 的"`pending_audit_repair` 状态语义"思路，但本路线选择 `Task.blockedReason` 字段而非新 status，避免触发"同一概念两种状态机"歧义。
- 本路线 v007 的 §23.1 9 条 v1 retry 白名单与 codex 路线不直接对齐：codex 仍在 retry× governance 路径上探索（multi-tenant retry 配额 / audit 审计），本路线显式拒绝。
- 本路线 §17.5 schema 迁移脚本与 codex baseline-v003 的"audit-driven repair"路径不同：本路线选择启动期一次性迁移，codex 路线选择持续修复 fiber；不直接互通。
- 跨路线分数不可比；codex 路线状态请通过 `prepare_iteration.py status` 单独查看。

## Direction For Next Batch

phase-004 起从 baseline-v003 出发；按以下优先级处理：

1. **第一优先**：把 phase-003 backlog 中已建议合并的 8 项（v004 测试矩阵 / v006 SSE ack / v008 plan_update 重置 / v009 owner 校验 / v011 notify 节流 / v012 events 归档 / v014 PII 脱敏 / v015 subagent 边界 / v018 budget 注脚 / v019 ordering 注脚 / v021 policy 重审）做最终落地校验；任何缺 schema / state / test / recovery 的项必须补全才能 retain。
2. **第二优先**：phase-004 应着重处理"运维 / 监控 / 调试"主题：v013 failureClass eval / v016 Grafana / v017 runbook / v025 retry 历史 view / v026 alert webhook。这一主题 phase-003 因 saturation 无法 retain，但是真实生产部署必需。
3. **第三优先**：拓展到 retry 之外的失败模式 — channel inbound 重投递、SSE replay、artifact consistency 漂移、skill load 风暴。
4. **不要做**：v020 / v022 / v023 / v024 / v027 / v028 / v030 / v033 显式 v2 RFC 的内容，phase-004 仍按"v1 收敛"执行。
5. 启动前必跑 `prepare_iteration.py verify --track claude-code --batch-size <N>`；每轮 critic 必须明确依据 retain rule（baseline-v003 也会 7 维全 5 saturated），需要新版本严格上升某一维度才能 retain；建议 phase-004 batch size 比 phase-003 小（10-15 轮）以减少 saturation 阶段的浪费。


## Context Reset Packet

- Start the next batch from this track's latest retained version only.
- If `docs/autoresearch/guidance/phase-004.md` exists, read it as user guidance for the next batch. If it does not exist, continue from this phase summary's `Direction For Next Batch`.
- Read this phase summary, the latest retained `requirement.md` and `design.md`, latest retained `next-hypotheses.md`, and the new version's generated `cross-route-reference.md`.
- Do not rely on prior chat context; restate assumptions from files before editing the next version.
