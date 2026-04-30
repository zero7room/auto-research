# Research Log

Version: v001
Base version: baseline-v003
Status: pending critic
Date: 2026-04-30

## Hypotheses

1. baseline-v003 的 replay 与状态枚举规则已经完整，但还缺实现切片映射；把 owner module、文件路径、schema、事件、metric、fixture 和验收编号写成矩阵会提高 implementation readiness。
2. 第一轮只处理 replay/register 和 StateEnumRegistry，不加入新产品能力，可以保持 v1 scope 不扩张。
3. 将矩阵同步写入 requirement 和 design，并新增一个验收项，可以避免 future implementation 在手写 enum 或重复 replay reader 上产生漂移。

## Actions

- Added requirement section `8.8 Phase-004 实现切片矩阵：Replay And State Registries`.
- Added design section `10.2.4 Phase-004 Implementation Slice Matrix: Replay And State Registries`.
- Added acceptance item 65 and a matching `ImplementationSlice matrix` test bullet.

## Decisions

- `runtime/replay/register` is the only writer for `CanonicalReplayRegister` and startup replay plan.
- `runtime/schema/state-enums` is the only source for TS union, JSON schema enum, OpenAPI enum and SSE values enum generation.
- The matrix is a build/startup gate: missing event, metric, fixture or acceptance mapping blocks active runtime.

## Rejected Ideas

- Deferred TaskControlChange and PlanRevisionChange schema expansion to the next round to keep this version focused.
- Did not borrow peer retry-scheduler backlog because this codex phase is about baseline-v003 implementation taskability, not retry feature scope.

## Cross-Route References

- Peer `claude-code/baseline-v003` keeps rejected hypotheses outside the baseline until a future ordinary version makes them pass critic. Codex v001 follows the same conservative posture by translating only already-adopted codex baseline-v003 replay/state rules into implementation slices.

## Resume Notes

- Next round should define exact `TaskControlChange` / `PlanRevisionChange` schemas and recovery windows using the same implementation-slice shape.
