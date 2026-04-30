# Next Hypotheses

Version: v002
Base version: v001

1. 为 CanonicalReplayRegister 补一张文件路径 / projection owner / repair event / metric / test matrix，形成实现切片。
2. 检查新增 `state_enum_unknown` 是否需要进入 accepted event cursor；当前倾向作为 diagnostic event，但会投影到 `needs_repair`。
3. 检查 client SSE `values` 与 `custom` 事件是否需要单独的 schemaVersion 和 enum diff 测试。
