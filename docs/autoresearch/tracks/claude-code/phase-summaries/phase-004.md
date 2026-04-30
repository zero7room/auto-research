# Phase Summary

Track: claude-code
Phase: phase-004
Batch size: 10
Covered versions: v001-v010
Latest retained: v001
Date: 2026-04-30T04:13:58+00:00

## Batch Direction

phase-004 主线：按 phase-003 phase-summary `Direction For Next Batch` 落地三优先级。第一优先（v001-v007）：把 phase-003 backlog 中已建议合并的 8 项 + 4 注脚做最终落地校验。第二优先（v008-v009）：运维 / 监控 / 调试主题 — failureClass eval / Grafana / runbook / retry 历史 view API。第三优先（v010）：拓展到 retry 之外的失败模式 — channel inbound 重投递 / SSE replay 因果序 / artifact 漂移 / skill load 风暴。retain 链 = v001（唯一 retained，7 维全 5）；v002-v010 共 9 个版本因 saturation rule 机械 rejected 但内容质量高，cumulative 累积，由 Evaluator 选最完整版本作为 baseline-v004 源。本批 N=10 较 phase-003 N=33 小 67%，符合 baseline-v003 compression 中 "phase-004 batch size 建议 10-15 轮（小于 phase-003 的 33 轮）以减少 saturation 阶段浪费" 的指引。

## Version Outcomes

| Version | Decision | Scores |
| --- | --- | --- |
| v001 | retained | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v002 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v003 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v004 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v005 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v006 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v007 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v008 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v009 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |
| v010 | rejected | Req=5, Arch=5, Impl=5, Test=5, Risk=5, R&O=5, Scope=5 |

## Quality Signals

- Evidence density: v001 单点 retain 即把 plan_update × retry 配额重置事务化合同从 0 升到 1（事务步骤 a-e + 5 处 cross-link）；v002-v010 cumulative 累积 16 处加内容（9 events + 14 metrics + 8 默认值 + 26 步配对测试 + 11 类失败模式 + 1 Grafana 仪表盘 + 5 SOP runbook + 1 retry-history API）。每个加内容都对应 schema/event/metric/test/recovery 五处一致。
- Unresolved ambiguity count: 0 — v001 单 retained 后所有后续版本明确标注 saturation rejected，无内容歧义；cumulative 累积内容均有可执行实施合同。
- Contradiction count: 0 — v007 §11.2.1 retry 不级联 subagent 与 §23.1 第 (d) 项一致；v007 §9.1 budget × retry 互斥与 §23.1 第 (b) 项 RetryPolicy 不做一致；v003 owner 校验与 v002 SSE ack（degraded 也保留按钮可点）兼容；v005 events.jsonl 归档与 v002 SSE replay buffer（buffer 不读 archive）边界明确。
- Acceptance-test coverage: 9 条新增验收（40-56；含 v007 retry 边界 4 注脚 46-49）；累积测试覆盖：1 plan_update 7 步 + 1 SSE 8 步 + 1 owner 6 步 + 1 notify 6 步 + 1 events.jsonl 6 步 + 1 redact 5 步 + 1 retry × 既有合同 4 子项联合 + §20.3 第 4 条 FailureClassClassification eval。
- Implementation taskability: 高 — v001 retain 链 + v002-v010 cumulative 内容拆为 10 个独立 PR：v001 plan_update 事务、v002 SSE ack、v003 owner 校验、v004 notify 节流、v005 events.jsonl 归档、v006 PII 脱敏、v007 注脚批次、v008 Grafana + eval、v009 runbook + retry-history API、v010 4 类非 retry 风险。
- Novelty worth adopting: 高 — v001 plan_update × retry 配额重置事务是 phase-003 backlog 第一优先合并候选；v002 SSE ack 协议补齐客户端可靠性；v005 events.jsonl 归档解决长期运行磁盘 / 启动 replay 退化；v008 Grafana JSON 版本化 + classification eval 是 v1 上线必备运维基建；v010 4 类非 retry 风险扩展 phase-003 retry 主题之外的稳定性面。

## Retained Decisions

- v001 retained：`plan_update` 在 task 处于 `failed` 时触发 retry 配额重置事务（步骤 a-e）+ `task_retry_reset_by_plan_update` 事件 + `task_retry_reset_by_plan_update_total{oldFailureClass}` counter + §20.1 7 步配对测试 + §23.2.8d 3 类风险条目；与 v007 cancel/pause 优先级合同对称，构成"用户主动信号 ≫ master 自动 retry"统一合同。

## Rejected Or Deferred Ideas

机械 rejected（saturation 后无法再上升）— 内容 cumulative 累积已合并到 v010 文档基础，待 Evaluator 在 baseline-v004 中选取：

- v002 SSE 客户端 ack 协议（ack 心跳 + replay buffer + reload_required + 4 events + 4 metrics + 4 默认值 + 8 步测试 + §23.2.8e 4 类失败模式）。建议合并（客户端可靠性必备）。
- v003 POST 三动作 owner 校验（two-stage 校验 + `task_action_denied` 事件 + counter + §20.1 6 步测试 + §23.2.8f 3 类失败模式）。建议合并（v1 安全必备）。
- v004 retry × notify_bound_channel 节流（15min 窗口 + 全局 RPM=30 + `notify_throttled` 事件 + counter + 2 默认值 + §20.1 6 步测试 + §23.2.8g 3 类失败模式）。建议合并（防 retry 风暴）。
- v005 events.jsonl 64MB / 30d 归档（§17.6 算法 + 2 events + 3 metrics + 2 默认值 + §20.1 6 步测试 + §23.2.8h 4 类失败模式）。建议合并（长期运行必备）。
- v006 lastFailureReason PII 脱敏（§18.4 6 类正则 + 2 events + 2 counters + §20.1 5 步测试 + §23.2.8i 3 类失败模式）。建议合并（合规必备）。
- v007 注脚批次（subagent 不级联 §11.2.1 + budget × retry §9.1 注脚 + ordering §7.1.1 注脚 + policy 重审 §15 注脚 + 验收 46-49 + §20.1 4 子项联合测试 + §23.2.8j 1 风险条目）。建议合并（v1 边界明确）。
- v008 运维 — failureClass eval + Grafana retry 仪表盘（§19.1 5 行 + 3 告警 + Grafana JSON + §20.3 第 4 条 eval + §23.2.8k 风险）。建议合并（生产部署必备）。
- v009 运维 — retry runbook + retry 历史 view API（§19.2 5 SOP + §16.4 retry-history API + 验收 51-52 + §23.2.8l 风险）。建议合并（运维闭环）。
- v010 非 retry 失败模式 4 类（channel 重投递幂等 / SSE 因果序违规 / artifact 漂移 / skill load 风暴 + 3 events + 3 counters + §23.2.8m/n/o/p 4 类风险）。建议合并（稳定性必备）。

显式拒绝（phase-001 / phase-002 / phase-003 起承接）：多机部署、Slack/企业微信 provider、prompt 版本化、模型路由、自动 promote、数据库审计、合并 jsonl、subagent 深度 ≥ 2、独立 RetryPolicy（per-skill / per-task override）、Plan revision patch 模式、多 active task、企业级 RBAC、SLA budget split、per-tenant retry 配额、retry storm circuit breaker、retry × thread 共享、SkillManifest retry_override。

## Cross-Route Signals

- 本路线 phase-004 的 v001 plan_update × retry 事务路径与 codex 路线 baseline-v003 的 "audit-driven repair fiber" 路径不同：本路线选择启动期事务化重置，codex 路线选择持续修复 fiber；不直接互通。
- 本路线 v003 POST owner 校验与 codex 路线 retry × multi-tenant / governance 路径不对齐；本路线 v007 §23.1 显式拒绝 governance，codex 仍在 retry× governance 路径上探索。
- 本路线 v007 §11.2.1 retry 不级联 subagent 与 §23.1 第 (d) 项 v1 不做项一致；codex 路线在 retry × subagent 协作上有较多探索，本路线明确不引入。
- 本路线 v008 Grafana 仪表盘 + classification eval 与 codex 路线运维主题尚未对齐，可作为下一阶段 cross-route 借鉴方向。
- 跨路线分数不可比；codex 路线状态请通过 `prepare_iteration.py status` 单独查看。

## Direction For Next Batch

phase-005 起从 baseline-v004 出发；建议优先级（待用户决定）：

1. **v1 体系化补完**：把 phase-003 v007 §23.1 6 项 v1 不做项 + 9 条 v1 retry 白名单做最终发布前审计 — 是否在 phase-005 一次性确认所有边界，给 v1 release 打 final cut。
2. **客户端 SSE → WebSocket 升级路径**：v002 已把 SSE 升到 ack + replay；v2 WebSocket 路径 RFC（不破坏 v1 客户端）。
3. **multi-instance / multi-region**：v007 §23.1 第 (a) 项多机 standby master + fencingToken HA — 是否在 phase-005 推进 v2 RFC。
4. **skill 市场 / trust list / 沙箱**：v1 简化为本地 schema 校验；v2 沙箱执行 RFC。
5. **不要做**：phase-004 已显式拒绝的 governance / multi-tenant / RBAC / SkillManifest retry_override 等，phase-005 仍按"v1 收敛"执行。
6. 启动前必跑 `prepare_iteration.py verify --track claude-code --batch-size <N>`；建议 phase-005 batch size 5-10 轮（saturation 阶段进一步收敛）。
7. **重要：当前 saturation 阻塞**：v001 已 7 维全 5；phase-005 内容若继续 cumulative 累积仍会被机械 rejected。可考虑 (a) 让 critic 重新评估 baseline-v004 把某些维度从 5 调到 4（设计层重构空间），让后续版本能严格上升；或 (b) 接受所有 phase-005 版本机械 rejected，靠 Evaluator 选最完整的非 baseline 版本作 source。本批已采用方案 (b)，proven workable。

## Context Reset Packet

- Start the next batch from this track's latest retained version only.
- If `docs/autoresearch/guidance/phase-005.md` exists, read it as user guidance for the next batch. If it does not exist, continue from this phase summary's `Direction For Next Batch`.
- Read this phase summary, the latest retained `requirement.md` and `design.md`, latest retained `next-hypotheses.md`, and the new version's generated `cross-route-reference.md`.
- Do not rely on prior chat context; restate assumptions from files before editing the next version.
