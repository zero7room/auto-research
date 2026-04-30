# Research Log

Version: v003
Base version: v001
Status: rejected
Date: 2026-04-29T13:56:51+00:00

## Hypotheses

1. v002 的状态 registry 方向有价值，但没有同步 `Thread.status`、`Task.status` 和 `PlanRevision.status` unions，导致架构一致性下降。
2. 如果 registry、数据模型 unions、event union、metrics 和 tests 同步更新，状态枚举可以作为可压缩候选继续保留。
3. `needs_repair` 应成为 schema/replay 冲突的明确状态，避免被误归入可由用户解除的 `blocked`。

## Actions

- 在需求 6.5.1 增加 StateEnumRegistry，并明确状态值必须生成到 schema / OpenAPI / SSE / fixture。
- 同步更新设计 7.2 `Thread.status`、7.3 `Task.status`、7.5 `PlanRevision.status` union。
- 增加设计 9.4 StateEnumRegistry、`state_enum_unknown` event、metric 和测试要求。
- 新增验收 55-57，覆盖 registry、result acceptance 状态域和 completed 投影门禁。

## Decisions

- 只在同步数据模型 union 后重提 v002 的想法。
- `executor_finished completed` 不代表 owner 已接受结果。

## Rejected Ideas

- 不沿用 v002 中"仅新增 registry，不同步模型 union"的做法。
- 不增加新的 terminal 状态，继续使用已有 `completed` / `cancelled`。

## Cross-Route References

- Peer retry 状态建模作为原则输入：状态必须能区分 terminal、retryable、blocked、repair-needed。

## Resume Notes

- 下一轮可回到 CanonicalReplayRegister 的路径矩阵；状态 registry 已作为自洽候选写入 v003。

## Critic Verdict

- Critic scored v003 as 5/5 except Scope=4, but wrote `Decision: retained`.
- The deterministic retain gate rejects this because v001 is already 7x5 and no rubric dimension can strictly improve.
- Treat v003 as a high-quality rejected candidate for compression synthesis, especially its synchronized StateEnumRegistry model updates.
