# Research Log

Version: v002
Base version: v001
Status: rejected
Date: 2026-04-29T13:51:48+00:00

## Hypotheses

1. baseline-v002 已经有丰富状态机，但 task / thread / control / channel 状态散落在多处，存在状态字符串漂移风险。
2. 把状态字符串提升为 `StateEnumRegistry`，可以让 schema、reader、SSE values、状态机测试共享同一事实源。
3. 明确 `awaiting_result_acceptance` 与 `waiting_result_acceptance` 的域归属，可以防止 executor 完成后绕过结果验收。

## Actions

- 在需求 6.5.1 增加状态枚举一致性规则和最小登记表。
- 在验收 55-57 增加 registry 覆盖、result acceptance 状态域、executor_finished 投影规则。
- 在设计 9.4 增加 `StateEnumRegistry` schema、projection rules、unknown enum 处理。
- 在 ExecutorEvent union、指标和测试策略中加入 `state_enum_unknown`。

## Decisions

- `blocked` 与 `needs_repair` 分离：前者是可解除业务阻塞，后者是 replay/schema/派生状态冲突。
- `completed` 只能由 owner result acceptance 事件投影产生。

## Rejected Ideas

- 不新增 task 状态 `accepted`，避免和 result acceptance 事件重复。
- 不把 `needs_repair` 作为可调度状态；它必须阻断 Executor。

## Cross-Route References

- Peer retry backlog 仍暂不吸收；本轮延续 Codex phase-003 的 baseline-v002 一致性压力线。

## Resume Notes

- 下一轮可围绕文件路径 / owner / reader / repair metric 做登记矩阵，补齐 CanonicalReplayRegister 的实现任务切片。

## Critic Verdict

- Initial critic output was internally inconsistent: it wrote `Decision: retained`, but its own score table dropped Architecture consistency from 5 to 3 and did not improve any dimension over v001.
- Deterministic verifier rejected that retained decision under the retain gate; this version is treated as rejected.
- Next iteration should rework the enum registry idea only if it also updates the existing data-model status unions.
