# Next Hypotheses

Version: v001
Base version: baseline-v002

1. 检查 Task / Thread / Plan 状态枚举与 `ExecutorEvent` union 是否完全同步，尤其是 `awaiting_result_acceptance`、`waiting_result_acceptance`、`needs_repair`、`blocked`。
2. 把 replay register 与 17.2 启动步骤做一张文件路径矩阵，验证每个 path pattern 都有 owner、reader、repair metric 和测试。
3. 压力测试 acceptance numbering：如果后续继续追加验收，考虑按主题分组，避免 50+ 条平铺导致实现任务不可拆。
