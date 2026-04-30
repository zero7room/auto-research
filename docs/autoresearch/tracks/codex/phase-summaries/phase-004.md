# Phase Summary

Track: codex
Phase: phase-004
Batch size: 10
Covered versions: v001-v010
Latest retained: v006
Date: 2026-04-30T04:28:41+00:00

## Batch Direction

- 本批从 `baseline-v003` 出发，目标不是继续扩产品范围，而是把已压缩的 hardening 规则转成实现切片：owner module、canonical file、schema/event/metric、recovery fixture 和 acceptance mapping。
- 没有 `docs/autoresearch/guidance/phase-004.md`，因此按 phase-003 的方向执行：优先拆 replay/state、SSE/read model、transaction surfaces、usage/context、nonce、channel config 和 compression readiness。
- v001 与 v006 是本批有效 retained 主线：v001 让 replay/state registry 具备 implementation-slice matrix；v006 让 usage/context 风险闭环达到全 5。
- v004、v005、v007、v008、v009 具备高价值压缩素材，但由于 v006 已经全维度 5，它们无法满足 strict numeric improvement retain gate；只能由 Evaluator/压缩阶段选择性重写。

## Version Outcomes

| Version | Decision | Scores |
| --- | --- | --- |
| v001 | retained | Req=5, Arch=5, Impl=5, Test=5, Risk=4, R&O=5, Scope=5 |
| v002 | rejected | Req=3, Arch=2, Impl=3, Test=4, Risk=4, R&O=3, Scope=4 |
| v003 | rejected | Req=4, Arch=3, Impl=4, Test=4, Risk=4, R&O=4, Scope=4 |
| v004 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=4, R&O=5, Scope=4 |
| v005 | rejected | Req=4, Arch=5, Impl=5, Test=5, Risk=4, R&O=5, Scope=4 |
| v006 | retained | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v007 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v008 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v009 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v010 | rejected | Req=4, Arch=4, Impl=4, Test=4, Risk=5, R&O=5, Scope=4 |

## Quality Signals

- Evidence density: 高。v001/v006 均有 requirement+design+diff+scorecard 支撑；v004/v005/v007/v008/v009 分别给出 transaction、SSE/read-model、nonce、ChannelConfig、compression-readiness 的 schema/event/metric/test 证据。
- Unresolved ambiguity count: 中低。v002/v003 的 transaction path/event 命名存在歧义；v010 的 unmapped-candidate rule 在 requirement/design 间冲突；v004/v005/v007/v008/v009 本身无明显内部矛盾，但因评分饱和无法 retained。
- Contradiction count: 主要为 v002/v003 事务路径/事件命名冲突，以及 v010 对未列入 candidate map 的压缩资格描述不一致。
- Acceptance-test coverage: 强。v001 item 65 覆盖 implementation-slice matrix；v006 item 66 覆盖 usage/context；v007-v009 各自补充 nonce、channel config、readiness 测试素材；v010 的测试思路可用但规则需重写。
- Implementation taskability: v001 与 v006 可直接作为主线；v004/v005/v007/v008/v009 具备 taskable material，但进入 baseline 前必须改写到 retained spine 的术语、编号和一致性规则中。
- Novelty worth adopting: 最高价值是 v006 usage/context 风险闭环；其次是 v001 replay/state implementation-slice matrix、v004 task/revision transaction、v005 SSE projection、v007 nonce lifecycle、v008 channel config redaction/repair、v009 compression disposition gate。

## Retained Decisions

- v001 retained: replay/register 与 StateEnumRegistry 必须通过 implementation-slice matrix 检查；每个切片都有 owner module、canonical file、schema/generated output、event/diagnostic、metric、recovery fixture 和 acceptance mapping。
- v001 retained: `replay_register_loader`、`event_cursor_index`、`state_enum_generator`、`state_machine_fixture_pack` 是 phase-004 的第一组可分派实现切片。
- v006 retained: UsageLedger projection 必须拒绝 prompt、tool args、tool result、secret、PII；重复 `sourceEventId` 只投影忽略，不改写历史行。
- v006 retained: Executor 启动必须 pin `ExecutorContextSnapshot`；运行中 context compaction 不得改变已加载 snapshot，只能影响下一次 executor 启动。
- v006 retained: `UsagePrivacyDiagnostic`、`ExecutorContextSnapshot`、`usage_ledger_privacy_rejected`、`context_snapshot_pinned/rejected` 和对应 metrics 进入 latest retained 主线。

## Rejected Or Deferred Ideas

- v002 rejected: TaskControlChange/PlanRevisionChange 方向有效，但 canonical paths、`control.json.activeChangeId` 和 event union 关系不完整。
- v003 rejected: 修复了部分 task-local path，但 committed event names 在 requirement/design 之间冲突。
- v004 rejected by verification gate: transaction-contract material 自洽，可作为 `rewrite_required` 压缩素材；不要继承早期冲突 alias。
- v005 rejected by verification gate: SSE/read-model projection contract 可作为 `rewrite_required` 素材；WebSocket 和更大客户端框架范围继续排除。
- v007 rejected by score saturation: 高影响动作 nonce issue/consume/replay repair 有价值；治理 UI、RBAC、外部 audit API 继续排除。
- v008 rejected by score saturation: ChannelConfigChange secret rotation、redacted read API、replay repair 有价值；不得把 secret material 写入 events、committed logs 或 diagnostics。
- v009 rejected by score saturation: compression readiness/disposition gate 有价值；作为压缩流程规则使用，不作为 runtime product behavior。
- v010 rejected: candidate-map 概念有用，但 unmapped-candidate handling 在 requirement/design 之间冲突；压缩时只能重写“候选地图”原则，不能复制原文。

## Phase-004 Compression Candidate Map

| Candidate | Disposition | Compression use |
| --- | --- | --- |
| v001 Replay/state implementation slices | ready | Keep as retained replay/state implementation-slice spine. |
| v004 TaskControlChange / PlanRevisionChange transactions | rewrite_required | Rewrite task-local transaction identity, committed events and fail-closed repair; exclude ambiguous aliases/paths. |
| v005 SSE/read-model projection | rewrite_required | Rewrite accepted cursor, projection envelope and diagnostic-only reducer rules; exclude WebSocket/client expansion. |
| v006 Usage/context implementation slices | ready | Keep as latest retained risk-coverage spine. |
| v007 High-impact nonce lifecycle | rewrite_required | Rewrite owner/target/nonce/state checks and replay repair; exclude governance UI/RBAC/audit API. |
| v008 ChannelConfigChange secret/read/repair | rewrite_required | Rewrite redacted read and repair rules; exclude provider setup and secret-vault product scope. |
| v009 Compression readiness disposition gate | rewrite_required | Use disposition language in compression report; do not model as runtime behavior. |
| v010 Candidate map | rewrite_required | Use as synthesis aid only after fixing the unmapped-candidate conflict. |

## Cross-Route Signals

- Peer `claude-code` 已经完成 `baseline-v004`，说明双路线都进入 phase-004 压缩边界；Codex 不应继续普通轮次扩散。
- Peer 路线的保守压缩策略与 Codex 本批一致：全 5 饱和后，后续候选要作为 Evaluator material，而不是绕过 retain gate。
- 未采用 peer 文本；peer 仅作为节奏和保守性信号。

## Direction For Next Batch

- 先生成 `baseline-v004`：建议 Evaluator 优先以 v006 作为 mechanical source，因为它是 latest retained 且全维度 5；压缩时可重写吸收 v001、v004、v005、v007、v008、v009、v010 的自洽部分。
- `baseline-v004` 必须保留 v006 usage/context 主线，并将 v001 replay/state matrix 作为 implementation readiness 主线补入。
- 对 rejected material 只做显式重写：transaction、SSE、nonce、channel config、readiness/disposition gate 必须跨 requirement/design/schema/event/metric/test 一致后才能进入 baseline。
- phase-005 若无用户新 guidance，应从 `baseline-v004` 继续做实现 task map：把 retained/compressed 切片分配到 repo 模块、fixture 目录、OpenAPI/SSE/schema 输出和验收测试顺序。

## Context Reset Packet

- Start the next batch from this track's latest retained version only.
- If `docs/autoresearch/guidance/phase-005.md` exists, read it as user guidance for the next batch. If it does not exist, continue from this phase summary's `Direction For Next Batch`.
- Read this phase summary, the latest retained `requirement.md` and `design.md`, latest retained `next-hypotheses.md`, and the new version's generated `cross-route-reference.md`.
- Do not rely on prior chat context; restate assumptions from files before editing the next version.
