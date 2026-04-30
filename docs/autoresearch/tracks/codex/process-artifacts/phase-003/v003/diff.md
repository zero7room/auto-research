# Semantic Diff

Base version: v001
New version: v003

## Added

- `requirement.md` 6.5.1：StateEnumRegistry 需求与 canonical state table。
- 验收 55-57：registry 覆盖、result acceptance 状态域、completed 投影门禁。
- `design.md` 9.4：StateEnumRegistry schema、projection rules、schema diff tests。
- `state_enum_unknown` ExecutorEvent、`state_enum_unknown_total` metric、StateEnumRegistry 测试族。

## Changed

- 同步更新 `Thread.status`、`Task.status`、`PlanRevision.status` unions，使它们与 registry 一致。
- 明确 `needs_repair` 用于 schema/replay 冲突，`blocked` 用于可恢复业务阻塞。

## Removed

- 无。

## Compatibility Notes

- 不删除现有状态值；新增 `needs_repair` 作为旧 reader 遇到不一致时的保守阻断状态。
- `executor_finished{outcome:"completed"}` 的用户可见含义收紧为"等待结果验收"，不改变 owner 接受后的 `completed` 终态。
