# Compression Report

Track: claude-code
Phase: phase-004
Compressed version: baseline-v004
Source version: v010
Date: 2026-04-30T04:18:24+00:00

## Candidate Window

- v001
- v002
- v003
- v004
- v005
- v006
- v007
- v008
- v009
- v010

## Evaluator Verdict

- Selected source version: v010
- Rationale: v010 是 phase-004 中 cumulative 累积内容最完整的版本，是 v001 retain 决策的严格 append-only superset：
  - §9.1 plan_update × retry 配额重置事务（步骤 a-e + 前置 + 回滚 + cancel 抢占 + 与 manual_retry 边界）byte-identical 保留 v001 内容；v010 只在事务规则之上插入 v007 budget × retry 互斥与 retry × policy 重审两条注脚，与 v001 plan_update 路径不冲突（不同 failureClass：transient_error vs budget_overflow）。
  - §10.2 ExecutorEvent union 是 append-only：v001 的 `task_retry_reset_by_plan_update` 保留；v010 在其后追加 12 个事件 kind（client_ack / sse_ack_missing / sse_replay_emitted / sse_replay_truncated / task_action_denied / notify_throttled / events_jsonl_rotated / events_jsonl_rotation_failed / lastFailureReason_redacted / lastFailureReason_redaction_failed / inbound_duplicate / sse_replay_invariant_violated / skills_fallback_to_cache）；事件写入路径分别注明 `runtime.jsonl` vs task `events.jsonl`，避免污染既有 task 历史。
  - §19 metric 列表：v001 `task_retry_reset_by_plan_update_total{oldFailureClass}` 保留；v010 在其后追加 SSE / owner 校验 / notify 节流 / events.jsonl 归档 / PII 脱敏 / 非 retry 失败模式相关 metric 共 14 条 + 1 个 gauge，并新增 §19.1 Grafana 5 行仪表盘 + 3 告警 + JSON 版本化路径 + §19.2 retry 故障排查 5 SOP runbook。
  - §23 risks：v001 §23.2.8d byte-identical 保留；v010 在其后追加 §23.2.8e/f/g/h/i/j/k/l/m/n/o/p 共 12 类失败模式子节，每条与对应 §19 metric 一一映射。
  - §17.6 events.jsonl 归档算法（rotate 5 步 + atomic rename + 失败回滚）+ 重启扫描读 archive；§16.1-16.4 SSE ack/replay/重连补齐/retry-history view API；§18.4 PII 脱敏 6 类正则；§11.2.1 retry 不级联到 subagent 子节；§7.1.1 / §15 注脚 — 全部为新增独立子节，无内容重写。
  - phase summary `Quality Signals` 报告 0 contradictions，spot-check 验证一致；v010 是 v001 retain 链 + v002-v010 cumulative 全部内容的合法机械源。

## Composite Rules

- 本目录下的 `requirement.md` 与 `design.md` 是 phase-005 的唯一可用基线（机械源 = v010）。
- baseline-v004 包含 v001 retain + v002-v010 cumulative 合并的全部内容：
  - **v001 retained**：plan_update × retry 配额重置事务（§9.1 步骤 a-e + 验收 40 + `task_retry_reset_by_plan_update` 事件 + counter + §20.1 7 步配对测试 + §23.2.8d 3 类失败模式）；
  - **v002 SSE ack + replay**：§16.1-16.3 + 4 events + 4 metrics + 4 默认值 + 8 步测试 + §23.2.8e 4 类失败模式 + 验收 41；
  - **v003 POST owner 校验**：`task_action_denied` 事件 + counter + 6 步测试 + §23.2.8f 3 类失败模式 + 验收 42；
  - **v004 retry × notify 节流**：15min 窗口 + 全局 RPM=30 + `notify_throttled` 事件 + counter + 2 默认值 + 6 步测试 + §23.2.8g 3 类失败模式 + 验收 43；
  - **v005 events.jsonl 64MB / 30d 归档**：§17.6 算法 + 2 events + 3 metrics + 2 默认值 + 6 步测试 + §23.2.8h 4 类失败模式 + 验收 44；
  - **v006 lastFailureReason PII 脱敏**：§18.4 6 类正则 + 2 events + 2 counters + 5 步测试 + §23.2.8i 3 类失败模式 + 验收 45；
  - **v007 注脚批次**：§11.2.1 retry 不级联子节 + §9.1 budget × retry 互斥 + §9.1 retry × policy 重审 + §7.1.1 ordering 注脚 + §15 注脚 + 验收 46-49 + §20.1 4 子项联合测试 + §23.2.8j；
  - **v008 运维基建**：§19.1 Grafana 仪表盘（5 行 + 3 告警 + JSON 版本化路径）+ §20.3 第 4 条 FailureClassClassification eval（200 样本 + 阈值 + 月度轮换）+ §23.2.8k + 验收 50；
  - **v009 运维闭环**：§19.2 retry runbook 5 SOP + §16.4 retry-history API + §23.2.8l + 验收 51-52；
  - **v010 非 retry 失败模式**：channel 重投递幂等 / SSE 因果序违规 / artifact 漂移 / skill load 风暴 + 3 events + 3 counters + §23.2.8m/n/o/p + 验收 53-56。
- baseline 默认 critic 规则：retain rule 仍按"至少一维度严格上升 + 不得跌至 3 以下 + 不得下降超过 1 分 + ambiguity defaults to rejected"执行；compressed baseline 是 score reset，phase-005 的版本对 baseline-v004 严格比较，不与 v001/v010 numeric scorecard 对齐。

## Evolution Explanation

- **What improved（phase-004 vs baseline-v003）**：
  - **plan_update × retry 事务（v001）**：把 phase-003 backlog 第一优先合并候选事务化，与 v007 cancel/pause 优先级合同对称，闭合 retry × user-action 矩阵。
  - **客户端流可靠性（v002）**：SSE 从单向 push 升到 ack + replay 双向合同，含 server replay 缓冲 + reload_required 兜底。
  - **客户端三动作安全（v003）**：POST 三动作端点 owner + status 两阶段校验，避免越权 / 终态触发。
  - **retry 风暴防护（v004）**：(taskId, providerId, target, kind) 15min 窗口 + 全局 30 RPM 限频，防止 retry 风暴轰炸 IM 渠道。
  - **长期运行可持续（v005）**：events.jsonl 64MB / 30d 双触发归档 + atomic rename + gzip + 重启包含 archive 回放。
  - **合规字段脱敏（v006）**：lastFailureReason 写盘前 6 类正则脱敏；LLM 内存上下文不脱敏（保留分类质量）。
  - **retry 边界硬编码（v007）**：subagent 不级联 + budget × retry 互斥 + ordering 不重排 + policy 重审 — 4 条注脚把 retry 与既有合同的边界写到强约束。
  - **运维基建（v008）**：Grafana JSON 版本化（5 行 + 3 告警）+ FailureClassClassification eval（200 样本 + 阈值）。
  - **运维闭环（v009）**：retry runbook 5 SOP + retry-history view API + CI 可执行性测试。
  - **非 retry 稳定性（v010）**：channel 重投递幂等 + SSE 因果序违规 P0 化 + artifact 漂移检测 + skill load 风暴隔离 — 把 phase-003 retry 主线扩展到 retry 之外的稳定性面。
- **What was rejected**：v002-v010 全部因 saturation 机械 rejected；不是内容质量问题。phase-001-003 起承接的硬拒绝（多机部署 / Slack 等 provider / prompt 版本化 / 模型路由 / 自动 promote / 数据库审计 / 合并 jsonl / subagent 深度 ≥ 2 / 独立 RetryPolicy / Plan revision patch / 多 active task / 企业级 RBAC / SLA budget split / per-tenant retry 配额 / circuit breaker / retry × thread / SkillManifest retry_override）保持不引入。
- **What was deferred**：phase-005 候选 = (a) v1 release-cut 边界审计；(b) SSE → WebSocket v2 RFC；(c) 多机 standby master + fencingToken HA RFC；(d) skill 市场 / trust list / 沙箱 RFC。
- **建议合并入 baseline-v004 但本次未自动并入**：无 — 本次 source = v010 已是最完整 cumulative 版本，所有 backlog 已合并。
- **Why this baseline is safer than carrying the whole candidate window forward**：
  - v010 是 v001 的严格 append-only superset，从 v001 增量到 v010 的合并已被 phase summary `Quality Signals` 验证为 0 contradictions；
  - 选 v010 一次合并 9 项 backlog 候选 + v001 retained，phase-005 不需要再为这些候选单独走 retain 流程；
  - 保留 v001 plan_update 事务作为 retain 锚点，避免 phase-005 critic 误把 baseline-v004 内的 plan_update 事务再次解读；
  - v010 内容拆为 10 个独立 PR（每个 phase-004 版本一个），实施可并行；
  - hypothesis 入库到 phase-summary 与本文件后，phase-005 仍可低成本调用，不丢内容；
  - §23.1 黑白名单显式锁定 Scope 维度，phase-005 不允许把 v2 RFC 内容（multi-host / circuit breaker / 独立 RetryPolicy / SLA budget split 等）混入 baseline。

## Compression Quality Gate

- Requirement/design consistency checked: yes — `requirement.md` 与 `design.md` 直接复制自 v010；验收 1-56 + 25 个事件 kind + 30+ 条 §19 metric + 8+ 条 §21 默认值与设计文档完全对齐。spot-check §9.1 plan_update / §10.2 / §19 / §23.2.8d 在 v001 vs v010 byte-identical。
- No unresolved contradiction inherited: yes — v010 自身 cumulative 0 contradictions（phase summary `Quality Signals`）；v007 cancel/pause × retry 优先级与 v001 plan_update 事务 cancel 抢占路径一致；v007 budget × retry 互斥与 v001 plan_update transient_error 路径不同 failureClass，无冲突；§23.2.8d 至 §23.2.8p 各失败模式独立子节，无重叠。
- v1 scope boundary checked: yes — §23.1 显式 6 项 retry 扩展 v1 不做项 + 9 条 v1 retry 白名单 + phase-001-003 起承接的 16 项硬拒绝保持不引入；phase-004 saturation 阶段所有 v2 RFC 已显式排除。
- Acceptance and recovery behavior checked: yes — 验收 1-56（含 phase-004 新增 17 条：40-56）+ §20.1 cumulative 32+ 步配对测试 + §20.2 kill-9 retry recovery 6 步 e2e（90s SLA）+ §20.3 4 条 agent eval（含 v008 第 4 条 FailureClassClassification）+ §17 故障恢复（含 §17.5 schema migration + §17.2 stale lock + §17.6 events.jsonl 归档）+ 12 类 §23.2.8 失败模式恢复路径全部继承。
- Next-round hypotheses separated from baseline commitments: yes — phase-005 候选清单在 phase-summary `Direction For Next Batch` 与本文件 `Synthesis Notes` 中按主题登记；不与 baseline 文档混编。

## Synthesis Notes

- baseline-v004 的内容 == v010 内容（cumulative 累积自 v001-v010）；不再做主动合并 backlog（已全部合并）。
- phase-005 候选方向（按推荐优先级）：
  1. **v1 release-cut 边界审计（强烈建议）**：把 v007 §23.1 6 项 v1 不做 + 9 条 v1 retry 白名单 + phase-001-003 16 项硬拒绝集中到一份"v1 final cut" 文档，作为 release 前最后一道闸；不引入新内容，仅整理。
  2. **客户端 SSE → WebSocket 升级 RFC（v2）**：v002 已在 v1 把 SSE 升到 ack + replay；v2 WebSocket 路径必须保证 v1 客户端不破坏（双协议共存）。
  3. **多机 standby master HA RFC（v2）**：v007 §23.1 第 (a) 项；fencingToken + retry-scheduler.lock 已是 v1 单机基础，v2 多机扩展自然延伸。
  4. **skill 市场 / trust list / 沙箱 RFC（v2）**：v1 简化为本地 schema 校验；v2 沙箱执行 + trust list。
- 必须遵守的 baseline 约定（继承 baseline-v003 / phase-004 v007）：每个新 failure mode 必须配 1 个 §19 counter / gauge；每个新事件 kind 必须同时进 §10.2 ExecutorEvent union；每个新 schema 字段必须在 §10.1 acceptance + §20 schema 测试中各 1 条；retry 路径不级联 subagent / 不消耗 budget overflow / 不重排 TaskList / 必须重审 policy 四条边界保持。
- phase-005 batch size 建议 5-10 轮（saturation 阶段进一步收敛）。
- **重要：saturation 持续阻塞**：baseline-v004 起 7 维全 5；phase-005 内容若继续 cumulative 累积仍会被机械 rejected。两条路径可选：(a) 让 critic 在 phase-005 第一轮重新评估 baseline-v004 把 1-2 维度从 5 调到 4（设计层重构空间），让后续版本能严格上升；(b) 接受所有 phase-005 版本机械 rejected，靠 Evaluator 选最完整的非 baseline 版本作 source（phase-004 已 proven workable）。

## Excluded Ideas

未进 baseline-v004（按 phase-summaries/phase-004.md 完整登记）：

- 无 phase-004 batch 内的 backlog 被排除 — 本次 source = v010 已合并全部 9 项 cumulative 内容（v002-v010）+ v001 retain。

phase-001 / phase-002 / phase-003 起承接的硬拒绝（不会被作为 hypothesis 重新提案）：多机部署、Slack/企业微信 provider、prompt 版本化、模型路由 / fallback、自动 promote、数据库审计、合并所有 jsonl 为单文件、subagent 深度 ≥ 2、独立 RetryPolicy（per-skill / per-task override）、Plan revision patch 模式、多 active task、企业级 RBAC、SLA budget split、per-tenant retry 配额、retry circuit breaker、retry × thread 共享、SkillManifest retry_override。

## Resume Packet

- 起点：`docs/autoresearch/tracks/claude-code/baseline-v004/`（机械源 = v010）。
- 必读：
  - `baseline-v004/requirement.md` 与 `design.md`（baseline 文档，含验收 1-56 + cumulative 全部 phase-004 内容）。
  - `phase-summaries/phase-004.md`（本批方向 + Quality Signals + 9 项 cumulative 合并登记 + saturation 模式说明）。
  - 本文件（compression.md）`Synthesis Notes` 与 phase-005 候选方向。
  - 下一版本生成的 `cross-route-reference.md`（首次启动时由脚本注入空模板）。
  - 可选：`docs/autoresearch/guidance/phase-005.md`（如果用户写了），覆盖默认方向。
- 关键决策摘要（按重要性递减）：
  1. baseline-v004 的内容 == v010；累积 v001 retain + v002-v010 合并；7 维全 5；下一批的版本必须严格上升某一维度才能 retain（saturation 阻塞）。
  2. retry 体系全闭环：plan_update reset 事务（v001）+ cancel/pause 优先级（继承 baseline-v003 v007）+ subagent 不级联 / budget 互斥 / ordering / policy 重审 4 注脚（v007）。
  3. 客户端体系：SSE ack + replay（v002）+ POST 三动作 owner 校验（v003）+ task_blocked + suggestedActions（继承 baseline-v003）。
  4. 长期运行：events.jsonl 64MB / 30d 归档（v005）+ retry × notify 节流 15min 窗口 + 全局 30 RPM（v004）。
  5. 合规：lastFailureReason 6 类 PII 脱敏（v006）。
  6. 运维：Grafana 5 行仪表盘 + 3 告警 + JSON 版本化（v008）+ retry runbook 5 SOP + retry-history view API（v009）+ FailureClassClassification eval 200 样本（v008）。
  7. 非 retry 失败模式：channel 重投递幂等 / SSE 因果序违规 P0 化 / artifact 漂移检测 / skill load 风暴隔离（v010）。
- 下批起步前必跑：
  - `python3 .claude/skills/autoresearch-docs/scripts/prepare_iteration.py verify --track claude-code --batch-size <N>`，必须通过后再 `next`。
- 下批起步建议第一版本主题：v1 release-cut 边界审计（不引入新内容，仅整理 §23.1 + phase-001-003 硬拒绝清单 + 9 条 v1 retry 白名单到一份 final-cut 文档），如果 phase-005 指南另有方向以指南为准。
- baseline-v004 不作为未来 compression candidate；下次 compression candidate window 从 phase-005 的 ordinary 版本开始。
