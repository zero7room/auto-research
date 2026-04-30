# Semantic Diff

Base version: baseline-v002
New version: v001

## Added

- `requirement.md` 8.6 `CanonicalReplayRegister`：统一登记 v1 recordType、projection owner、startup step、repair event 和 accepted cursor 策略。
- 验收 51-54：登记项完整性、重复 owner 冲突、startup replay report、六类 replay fixture。
- `design.md` 10.2.2：`CanonicalReplayEntry` 与 `StartupReplayReport` schema。
- 观测指标 `startup_replay_conflict_total`、`startup_replay_record_total` 与 CanonicalReplayRegister 测试要求。

## Changed

- `design.md` 17.2 启动扫描顺序改为先加载 replay register，再执行 schema reader、event cursor、TaskList、usage ledger、channel/config/context/policy 修复。

## Removed

- 无。

## Compatibility Notes

- 不改变业务状态机或已有文件格式；新增 replay register 是启动前校验与诊断层。
- `startup-replay-report.json` 不作为事实源，避免破坏 append-only 审计模型。
