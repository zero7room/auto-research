# Phase Summary

Track: claude-code
Phase: phase-001
Batch size: 10
Covered versions: v001-v010
Latest retained: v002
Compressed baseline: baseline-v001
Date: 2026-04-29

## Batch Direction

本批以"补齐隐式概念 → 加风险 / 测试 / 治理 → 收敛 v1 范围"为主线：

- v001-v002 把 v0 中只有名字的对象（TaskList、ChangeRecord、ArtifactRecord、SkillManifest）升为一等数据模型，并补全 Task 状态机闭合与 §17 in-flight 算法、§19 / §20 / §23 三段配套。
- v003-v005 围绕"治理 + 审计 + 客户端可见"展开：CriticalNodePolicy 与 SkillManifest 强校验（v003）、events.jsonl schemaVersion + 60s SLA 5 段预算（v004）、ChangeRecord 冷热分层 + 统一 `/api/audit` + 治理面板（v005）。
- v006-v008 收口"运行时不确定性"：MessageGuard fallback 决策表 + eval 数据集 schema（v006）、Subagent / 工具 idempotencyClass / bash 白名单（v007）、Critic 守护机制 + Skill 同名仲裁 + 治理互斥锁（v008）。
- v009-v010 做"系统级闭环 + 收敛"：Promotion 流程 + ChannelOutbound 决策图 + SLA UX（v009）；v010 把 v007–v009 累积的多角色审批 / 自动 watchdog / 红色横幅 / 导出限流统统打包推迟到 v1.x，并给所有审计 jsonl 加统一 envelope、给 phase summary reset packet 设 8KB 上限。

## Version Outcomes

| Version | Decision | Scores |
| --- | --- | --- |
| v001 | retained | Req=4, Arch=4, Impl=4, Test=4, Risk=3, R&O=4, Scope=4 |
| v002 | retained | Req=4, Arch=4, Impl=4, Test=5, Risk=5, R&O=5, Scope=4 |
| v003 | rejected | Req=4, Arch=4, Impl=4, Test=4, Risk=4, R&O=4, Scope=4 |
| v004 | rejected | Req=4, Arch=4, Impl=4, Test=4, Risk=4, R&O=5, Scope=4 |
| v005 | rejected | Req=5, Arch=4, Impl=5, Test=5, Risk=3, R&O=3, Scope=4 |
| v006 | rejected | Req=4, Arch=4, Impl=4, Test=5, Risk=4, R&O=4, Scope=4 |
| v007 | rejected | Req=4, Arch=4, Impl=4, Test=4, Risk=4, R&O=4, Scope=4 |
| v008 | rejected | Req=4, Arch=4, Impl=4, Test=4, Risk=5, R&O=5, Scope=4 |
| v009 | rejected | Req=4, Arch=4, Impl=4, Test=4, Risk=4, R&O=4, Scope=3 |
| v010 | rejected | Req=4, Arch=4, Impl=4, Test=4, Risk=4, R&O=3, Scope=5 |

观察：

- v001-v002 是本批 validated retained；v003-v010 已按工具层 retain rule 降级为 rejected。
- v003-v010 仍可作为 hypothesis input 使用，但不能作为下一批复制基线。

## Quality Signals

- Evidence density: v002 is the strongest clean signal because it improves testability, risk, and recovery together with concrete guardrails.
- Unresolved ambiguity count: v003, v007, and v009 show retained decisions without a strict rubric improvement, so their conclusions should be treated as ambiguous until revalidated.
- Contradiction count: v005 drops recovery from 5 to 3 while claiming retained, which makes downstream phase direction unreliable.
- Acceptance-test coverage: v002 has the best validated acceptance/recovery uplift in this batch.
- Implementation taskability: v010 may contain useful scope-control ideas, but it should be mined as hypothesis input rather than used as the current baseline until the retained-rule violation chain is repaired.
- Novelty worth adopting: critic guard hardening is the highest-value next-batch idea; route content improvements are secondary until scoring discipline is stable.

## Retained Decisions

- v001-v002 validated retained：TaskList / ChangeRecord / ArtifactRecord / SkillManifest 成为一等数据模型；Task 状态机补齐 `failed → queued` 受控重试与 `task_state_transition_blocked`。
- v002 validated retained：in-flight 工具恢复采用 `idempotencyClass + preStateHashes(sha256)` 三类策略，并补齐测试、风险和恢复观测维度。
- v003-v010 的治理、审计、SLA、critic guard、promotion 和 scope-control 内容只能作为候选假设，必须在下一批重新从 v002 改写并重新通过 critic。

## Rejected Or Deferred Ideas

- 多机部署、Slack / 企业微信 provider、prompt 版本化 / 模型路由：保留 v0 暂缓清单。
- v003-v010 全部降级 rejected：不是所有想法都废弃，而是它们不能作为继承基线。
- v010 新增推迟项（Promotion 多角色审批、ChannelOutbound watchdog、SLA 红色横幅、audit 导出 / 限流 / 30d 窗口）可作为下一批 scope-control 假设重新评估。
- RetryPolicy 单独建模、Subagent 深度 ≥ 2、SkillManifest 单步重命名、给 fallback 决策表加正则模糊匹配、用数据库做审计、自动 promote、合并所有 jsonl 为单文件：仍按显式拒绝处理。

## Cross-Route Signals

- peer track（codex）latest retained 当前为 `v007`，可作为下一批只读 hypothesis input。
- 下批优先比对 codex/v007 的 failed-task retry、TaskRetryState、事件、指标和测试结构，再决定是否把 Claude rejected 版本中的治理 / 审计想法重新引入。

## Direction For Next Batch

- 第一优先：从 `baseline-v001` 重新启动，该压缩基线由 v002 生成；先强化 critic guard 和 editor 预检，确保下一批不会再把违规 retained 带入基线。
- 第二优先：参考 codex/v007，把 failed-task retry 的状态、事件、指标、测试结构纳入 Claude 路线候选。
- 第三优先：从 rejected v003-v010 中只挑 1-2 个高价值想法重新改写，建议优先 audit 限流 / 30d 窗口或 SLA 阶段诊断，不要整批搬运。
- 第四优先：所有 scope-control 想法都必须显式写 v1 / v1.x 边界，避免再次因范围扩张或恢复观测下降被拒。

## Context Reset Packet

- 起点：claude-code/baseline-v001（compressed baseline，source=v002）。
- 必读：
  - `tracks/claude-code/baseline-v001/requirement.md`、`design.md`、`compression.md`（仅指针，不在本 packet 内复制）。
  - `tracks/claude-code/v002/next-hypotheses.md`。
  - `tracks/claude-code/phase-summaries/phase-001.md`（即本文件）。
  - 下一版本生成的 `cross-route-reference.md`（首次启动时由脚本注入空模板）。
- 关键决策摘要（按重要性递减）：
  1. validated retained 到 v002 为止，v003-v010 只能作为 rejected lessons。
  2. Task 状态机闭合 + `failed → queued` 受控重试 + `task_state_transition_blocked`。
  3. in-flight 三类幂等策略 + tool descriptor `idempotencyClass` 必填。
  4. 下一批必须优先修复 critic guard，并参考 codex/v007 的失败重试结构。
- 下批起步前必跑：`prepare_iteration.py verify --track claude-code --batch-size <N>`，必须通过后再 `next`。
