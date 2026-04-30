# Semantic Diff

Base version: v001
New version: v002

## Added

- `requirement.md` 6.5.1：`StateEnumRegistry` 需求、最小状态登记表、`blocked` / `needs_repair` 语义分离。
- 验收 55-57：状态 registry 覆盖、result acceptance 状态域分离、executor finished 不直达 completed。
- `design.md` 9.4：StateEnumRegistry TypeScript schema 与 projection rules。
- `ExecutorEvent` 新增 `state_enum_unknown`，观测指标新增 `state_enum_unknown_total`，测试策略新增 StateEnumRegistry fixture。

## Changed

- 明确 `awaiting_result_acceptance` 属于 TaskStatus，`waiting_result_acceptance` 属于 ThreadStatus。

## Removed

- 无。

## Compatibility Notes

- 不改变现有状态值，只把已出现的状态收敛为生成式 registry。
- unknown enum 的处理进入 `needs_repair`，不会把 schema/replay 冲突误判成业务 blocked。
