# Phase Summary

Track: codex
Phase: phase-002
Batch size: 30
Covered versions: v011-v040
Latest retained: v015
Compressed baseline: baseline-v002 (pending compression)
Date: 2026-04-29T12:21:39+00:00

## Batch Direction

- 从 `baseline-v001` 进入 phase-002，先补齐 phase-001 阻塞项：`NodeMatcher.kind="skill"` 和 `PolicyChangeLog` 事务。
- 在 v015 达到全维度 5 后，继续按 30 轮要求探索实现边界：channel job、control signal、guard replay、artifact publish、runtime fencing、event envelope、channel config、MCP、subagent、tool authorization、uploads、result acceptance、context compaction、usage ledger。
- 因 v015 已是 7 维全 5，v016-v040 中的高质量候选多为 mechanical reject；它们仍作为 baseline-v002 的合成素材，而非 retained 链。

## Version Outcomes

| Version | Decision | Scores |
| --- | --- | --- |
| v011 | rejected | Req=3, Arch=3, Impl=3, Test=4, Risk=4, R&O=4, Scope=5 |
| v012 | rejected | Req=3, Arch=3, Impl=3, Test=5, Risk=4, R&O=4, Scope=4 |
| v013 | retained | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=4 |
| v014 | rejected | Req=4, Arch=4, Impl=4, Test=5, Risk=4, R&O=5, Scope=4 |
| v015 | retained | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v016 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v017 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v018 | rejected | Req=5, Arch=5, Impl=4, Test=5, Risk=5, R&O=5, Scope=5 |
| v019 | rejected | Req=5, Arch=4, Impl=4, Test=5, Risk=5, R&O=5, Scope=5 |
| v020 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v021 | rejected | Req=5, Arch=4, Impl=4, Test=5, Risk=4, R&O=4, Scope=5 |
| v022 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v023 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v024 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v025 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v026 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v027 | rejected | Req=4, Arch=5, Impl=5, Test=4, Risk=5, R&O=5, Scope=5 |
| v028 | rejected | Req=5, Arch=4, Impl=4, Test=5, Risk=5, R&O=5, Scope=5 |
| v029 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v030 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v031 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v032 | rejected | Req=5, Arch=4, Impl=4, Test=5, Risk=5, R&O=5, Scope=5 |
| v033 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v034 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v035 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v036 | rejected | Req=4, Arch=4, Impl=4, Test=5, Risk=5, R&O=4, Scope=5 |
| v037 | rejected | Req=5, Arch=4, Impl=4, Test=5, Risk=5, R&O=5, Scope=5 |
| v038 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=4 |
| v039 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v040 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |

## Quality Signals

- Evidence density: 高。v023-v040 中多个候选都提供完整的 schema、文件布局、事件、指标、启动修复和测试 fixture；v038-v040 分别补齐 result acceptance、context compaction、usage ledger 的闭环。
- Unresolved ambiguity count: 明确缺陷集中在少数版本：v027 的 kill -9 SLA 文案冲突、v028 的 epoch/token 比较缺口、v032 的 subagent result 路径与预算事件分裂、v036-v037 的 result acceptance schema 漏洞。
- Contradiction count: 高风险矛盾均已被后续版本修正或列入排除清单；v029 修复 v028，v033 修复 v032，v038 修复 v036/v037。
- Acceptance-test coverage: v015 保留主线已有 38 条验收；后续候选围绕 channel、control、guard、artifact、event、secret、MCP、subagent、tool auth、upload、result、context、usage 分别新增 39+ 段验收。
- Implementation taskability: v023、v029、v030、v033、v034、v035、v038、v039、v040 最适合作为压缩合成素材；每个都能拆成 schema / writer / reader / repair / metrics / tests。
- Novelty worth adopting: 最高价值是 v023 channel job 三件套、v029 event envelope、v030 channel config/secret 事务、v033 subagent result 修复、v034 tool authorization、v035 upload quarantine、v038 result acceptance、v039 context compaction、v040 usage ledger。

## Retained Decisions

- v013 retained: `NodeMatcher.kind="skill"` 成为一等 matcher，支持 `skillName`、`riskClass`、`actionName`，并在 skill selection / skill action dispatch 与 tool dispatch 区分审计。
- v015 retained: `PolicyChangeLog` 三步发布事务（prepared → active_written → committed）、`lastChangeId`、`repairState`、`policy_change_committed` / `policy_change_repair` 与恢复矩阵成为 latest retained 主线。
- v015 的全维度 5 导致后续候选无法通过 strict-improvement retain gate；这是评分机制饱和，不代表所有 rejected 内容不可用。

## Rejected Or Deferred Ideas

- 机械 rejected 但可合成：v023 ChannelJob dedupe/dead-letter/reset、v029 EventEnvelope + SSE accepted-event cursor、v030 ChannelConfig/secret transaction、v033 subagent result path/event 修复、v034 ToolAuthorizationDecision、v035 UploadRecord quarantine/ready/rejected、v038 result acceptance、v039 ContextCompaction、v040 UsageLedger。
- 必须排除或改写：v027 startup SLA 与原 kill -9 验收冲突；v028 runtime registry 的 epoch/token 比较不完整；v032 `subagent-result`/`subagent-results` 路径和 budget exceeded event 模糊；v036/v037 result acceptance 未完全同步 canonical schema。
- Scope deferred: 完整治理 UI、enterprise RBAC、provider 扩展、计费产品、多机 HA runbook、独立外部 audit API、跨 thread memory、vector DB、provider 价格同步。
- Low-score early experiments v011-v012/v014/v016-v022 可作为背景，但不应直接进入 baseline-v002，除非已被 v015 或后续安全候选覆盖。

## Cross-Route Signals

- Peer `claude-code/baseline-v002` 已完成 phase-002 压缩，采用保守策略：只把机械合法 retained 源作为 baseline，rejected hypothesis 留入 backlog。
- Codex phase-002 与 peer 的共同信号是：压缩时不能直接继承有矛盾的 rejected 内容；只有 schema/state/event/metric/test/recovery 全链路完整的 rejected 候选才可改写合成。
- Peer retry scheduler backlog 未直接进入 Codex v040；Codex 本批更偏向 channel/runtime/context/usage 边界。

## Direction For Next Batch

- 先生成 `baseline-v002`，以 v015 retain 主线为安全底座，合成 v023、v029、v030、v033、v034、v035、v038、v039、v040 中自洽且 scope 内的内容。
- baseline-v002 必须明确排除 v027/v028/v032/v036/v037 的缺陷版本，仅采用它们被后续修复后的等价规则。
- phase-003 从 `baseline-v002` 重新选单一主题迭代；不要同时扩展 result acceptance、context compact、usage ledger 三条线。
- 若无额外用户指导，phase-003 第一优先做一致性压力测试：检查 baseline-v002 中事件 union、Thread/Task 状态、启动扫描顺序、metrics、acceptance criteria 编号是否完全同步。

## Context Reset Packet

- Start the next batch from this track's latest retained version only.
- If `docs/autoresearch/guidance/phase-003.md` exists, read it as user guidance for the next batch. If it does not exist, continue from this phase summary's `Direction For Next Batch`.
- Read this phase summary, the latest retained `requirement.md` and `design.md`, latest retained `next-hypotheses.md`, and the new version's generated `cross-route-reference.md`.
- Do not rely on prior chat context; restate assumptions from files before editing the next version.
- Phase-002 compression should start from a non-compressed ordinary source selected by Evaluator; recommended safe source family is v040 as the broadest latest complete candidate, with explicit synthesis from v015 plus safe candidates listed above.
