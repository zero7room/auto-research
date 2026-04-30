# Research Log

Version: v001
Base version: baseline-v002
Status: retained
Date: 2026-04-29T13:47:42+00:00

## Hypotheses

1. baseline-v002 同时引入多类 append-only 与派生状态修复，若没有统一 replay 登记表，工程实现会在多个 reader 中重复解释事件。
2. 把启动扫描顺序、projection owner、accepted cursor 策略和修复事件登记到 `CanonicalReplayRegister`，能降低 event union / TaskList / usage ledger / compaction 之间的矛盾风险。
3. 用 `startup-replay-report.json` 给每次启动生成诊断快照，可以让测试和运维直接验证 scanned / accepted / rejected / repaired 计数。

## Actions

- 在 `requirement.md` 增加 8.6 Canonical Replay Register，明确 recordType、projectionOwner、startupStep、repairEventKind 和 acceptedCursorPolicy。
- 在验收标准新增 51-54，覆盖登记项完整性、重复 owner 冲突、startup replay report 和六类 fixture。
- 在 `design.md` 增加 `CanonicalReplayEntry` / `StartupReplayReport` schema，并把 17.2 启动扫描改为先加载 replay plan。
- 增加 replay 相关指标和测试要求。

## Decisions

- `StartupReplayReport` 是诊断快照，不是新的业务事实源。
- accepted event cursor 仍只由 EventEnvelope / fencing / schema reader 推进；stale 事件只进入 rejected 计数。

## Rejected Ideas

- 不引入数据库 migration 框架；v1 继续以文件系统和 append-only 事实源为准。
- 不把 replay report 作为恢复输入，避免诊断文件反向影响业务投影。

## Cross-Route References

- peer baseline-v002 的保守压缩策略提示本轮先做一致性压力测试，而不是继续扩大功能主题。

## Resume Notes

- 下一轮可在 replay register 之后检查状态机枚举与事件 union 是否存在遗漏。
