# Phase Summary

Track: codex
Phase: phase-003
Batch size: 33
Covered versions: v001-v033
Latest retained: v001
Date: 2026-04-29T14:30:41+00:00

## Batch Direction

- 从 `baseline-v002` 开始做一致性压力测试，优先检查 event union、Task/Thread 状态、启动扫描顺序、metrics、验收编号和恢复规则。
- v001 把 `CanonicalReplayRegister`、`StartupReplayReport`、accepted cursor 和启动扫描顺序收敛成 retained 主线，并达到全维度 5。
- v002-v033 在全 5 饱和后继续探索可压缩候选：状态枚举、replay path matrix、SSE 投影、control/artifact/config/upload/tool/usage/context/subagent/guard/binding/recovery/client/openAPI/fixture/compression 等硬化切片。
- 由于 v001 已经 7 维全 5，后续候选多为 mechanical reject；它们不是自动进入 baseline 的承诺，只是供 Evaluator 压缩时挑选、改写或排除。

## Version Outcomes

| Version | Decision | Scores |
| --- | --- | --- |
| v001 | retained | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v002 | rejected | Req=4, Arch=3, Impl=4, Test=5, Risk=4, R&O=5, Scope=4 |
| v003 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=4 |
| v004 | rejected | Req=4, Arch=4, Impl=4, Test=5, Risk=5, R&O=5, Scope=4 |
| v005 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v006 | rejected | Req=4, Arch=4, Impl=4, Test=4, Risk=4, R&O=4, Scope=5 |
| v007 | rejected | Req=5, Arch=5, Impl=4, Test=4, Risk=5, R&O=4, Scope=4 |
| v008 | rejected | Req=4, Arch=4, Impl=4, Test=4, Risk=4, R&O=4, Scope=4 |
| v009 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v010 | rejected | Req=4, Arch=4, Impl=4, Test=4, Risk=4, R&O=4, Scope=4 |
| v011 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v012 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v013 | rejected | Req=4, Arch=4, Impl=4, Test=4, Risk=4, R&O=4, Scope=5 |
| v014 | rejected | Req=4, Arch=4, Impl=4, Test=4, Risk=4, R&O=4, Scope=5 |
| v015 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v016 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v017 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v018 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v019 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v020 | rejected | Req=4, Arch=4, Impl=4, Test=4, Risk=4, R&O=4, Scope=5 |
| v021 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v022 | rejected | Req=4, Arch=4, Impl=4, Test=4, Risk=4, R&O=4, Scope=5 |
| v023 | rejected | Req=4, Arch=4, Impl=3, Test=3, Risk=4, R&O=3, Scope=5 |
| v024 | rejected | Req=4, Arch=4, Impl=4, Test=4, Risk=4, R&O=4, Scope=5 |
| v025 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v026 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v027 | rejected | Req=4, Arch=4, Impl=4, Test=4, Risk=4, R&O=4, Scope=5 |
| v028 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v029 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v030 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v031 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v032 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v033 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |

## Quality Signals

- Evidence density: 高。v001 给出完整 schema、启动顺序、metrics 和测试；v003、v005、v007、v009、v015、v025、v033 等候选各自明确一个硬化方向。
- Unresolved ambiguity count: 中。v002 有状态 registry 与数据模型 union 不一致；v004 的 artifact/upload path row 与既有文件结构不完全一致；v006-v032 多数 addendum 只到候选层，缺完整 schema/state/event/metric/recovery/test 闭环。
- Contradiction count: 主要集中在 v002、v004 和 v029。v003 修正 v002 的状态 union 漂移；v004 的 path matrix 需要压缩时重写 artifact/upload 行；v029 diff 声称 endpoint table 但正文只是 general notes。
- Acceptance-test coverage: v001 的 replay fixtures 是本批最完整新增测试；v003 的 StateEnumRegistry 测试可采纳但必须同步模型 union；v005-v032 多数只提出 fixture 方向，不能直接作为 baseline 测试承诺。
- Implementation taskability: v001 最强；v003 可在重写后合成；v005/SSE、v007/control、v009/channel config、v011/tool auth、v012/usage、v013/context snapshot、v015/high-impact nonce、v025/PlanRevision archive、v032/compression checklist 具备明确切片价值但需补齐细节。
- Novelty worth adopting: 最高价值是 v001 CanonicalReplayRegister；其次是 v003 StateEnumRegistry、v005 SSE projection binding、v007 TaskControl transaction、v009 ChannelConfig recovery matrix、v012 UsageLedger projection、v013 context snapshot isolation、v015 PendingHighImpactAction、v025 PlanRevisionChange、v032 compression readiness checklist。

## Retained Decisions

- v001 retained: `CanonicalReplayRegister` 成为启动恢复和投影 ownership 的主线。每个 v1 recordType 必须登记 projection owner、schema reader、startup step、repair event 和 accepted cursor policy。
- v001 retained: 启动扫描顺序调整为先加载 replay register，再执行 schema reader、EventEnvelope accepted cursor、TaskList、usage ledger、channel/config/context/policy 修复。
- v001 retained: `StartupReplayReport` 是诊断快照，不是业务事实源；append-only transcript/events/ledger/change log 仍是事实源。
- v001 retained: replay 相关验收 51-54 和 metrics `startup_replay_conflict_total`、`startup_replay_record_total` 进入主线。

## Rejected Or Deferred Ideas

- v002 rejected: StateEnumRegistry 方向有效，但未同步 `Thread.status`、`Task.status`、`PlanRevision.status` unions，导致 architecture consistency 降低。
- v003 rejected mechanically: 修复了 v002 的 union 漂移，可作为压缩素材；由于 v001 已全 5，无法按 numeric gate retained。
- v004 rejected: Replay Path Matrix 方向有价值，但 artifact/upload path rows 与既有 layout 存在歧义；压缩时只能采纳 matrix 原则，不能继承 raw rows。
- v005-v006 rejected: SSE projection 和 result acceptance API 需要完整 schema/API/precondition/idempotency/replay integration 后才可 baseline。
- v007-v010 rejected: control signal、artifact publish、channel config、upload lifecycle 均是有价值 recovery hardening，但本批 addendum 不足以直接压缩为承诺。
- v011-v018 rejected: tool authorization、usage ledger、context snapshot、subagent ledger、high-impact nonce、binding repair、dead-letter workflow、startup dependency graph 都保留为 phase-004 backlog 或压缩素材。
- v019-v024 rejected: acceptance grouping、fixture naming、dashboard、runtime fencing、MCP registry、skill registry 主要是 implementation planning / ops / registry hardening；避免直接扩大 v1 scope。
- v025-v033 rejected: PlanRevision archive、ChangeRecord consistency、budget overflow approval、notification blocking、OpenAPI preconditions、client read models、guard fallback fixtures、compression checklist、composite candidate 都只能由 Evaluator 选择性改写。

## Cross-Route Signals

- Peer `claude-code/baseline-v002` 采用保守压缩策略：只把机械安全 retained 源作为 baseline，rejected hypothesis 留入 backlog。Codex phase-003 与该信号一致，避免把 rejected addendum 原文直接并入。
- Peer retry-scheduler backlog 仍未直接进入 Codex；Codex 本批集中在 replay/state/recovery/client contract consistency。
- 双 track 的共同结论是：评分饱和后，critic 的 numeric retain gate 不足以表达所有有价值候选，压缩必须基于具体 artifact review，而不是照搬 rejected 版本。

## Direction For Next Batch

- 先生成 `baseline-v003`：机械源建议用 v001，因为它是本批唯一 retained 且完整自洽；压缩时可改写采纳 v003 的 StateEnumRegistry、v005 的 SSE projection contract、v007 的 control transaction、v009 的 channel config recovery、v012 的 usage projection、v013 的 context snapshot、v015 的 high-impact nonce、v025 的 PlanRevision archive 和 v032 的 compression checklist。
- 明确排除 raw v002、raw v004 和 raw v029 的矛盾或夸大部分；如采纳，必须重写为 schema/data model/event/metric/recovery/test 全链路一致的 baseline 文案。
- phase-004 应避免继续追加候选清单，优先把 baseline-v003 的高价值压缩素材转成实现任务边界：replay register、state registry、SSE/read model、control transaction、usage/context/subagent recovery。
- 如果没有用户额外 guidance，下一批第一轮建议做“baseline-v003 实现切片拆解”：把每个 adopted rule 映射到文件路径、owner module、schema、event、metric、fixture 和 E2E acceptance。

## Context Reset Packet

- Start the next batch from this track's latest retained version only.
- If `docs/autoresearch/guidance/phase-004.md` exists, read it as user guidance for the next batch. If it does not exist, continue from this phase summary's `Direction For Next Batch`.
- Read this phase summary, the latest retained `requirement.md` and `design.md`, latest retained `next-hypotheses.md`, and the new version's generated `cross-route-reference.md`.
- Do not rely on prior chat context; restate assumptions from files before editing the next version.
