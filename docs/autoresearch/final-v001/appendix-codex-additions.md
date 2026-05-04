# 附录：codex 路线结构补丁（codex-additions）

来源：`docs/autoresearch/tracks/codex/baseline-v004/`（machine source = v009；v006 retained spine + v001 replay/state matrix + 重写 v004/v005/v007/v008/v009 候选）

合成定位：本附录是 `requirement.md` / `design.md`（claude-code 内容基）的**结构治理层补丁**。它定义了 phase-005+ 任何新候选必须通过的 readiness gate，并提供 v001 retained 主线（replay/state implementation matrix）与 v006 retained 主线（usage/context privacy + 上下文钉版）的实现切片骨架。

阅读方式：先读 `synthesis.md` 第 §3 节（acceptance 编号映射）→ 再读本附录 §1（隐私 + 上下文）→ §2（验收 A-57 至 A-67）→ §3（实现切片矩阵）→ §4（baseline-v004 composite slice map）→ §5（合成规则）。

---

## 1. UsageLedger 隐私 + ExecutorContextSnapshot 钉版（codex v006 retained）

### 1.1 数据模型

```ts
type UsageLedgerEntry = {
  id: string
  schemaVersion: number
  threadId: string
  taskId: string
  planRevisionId?: string
  kind: "llm_call" | "tool_call" | "subagent_call" | "budget_adjustment"
  provider?: string
  model?: string
  promptTokens?: number
  completionTokens?: number
  totalTokens?: number
  toolName?: string
  subagentId?: string
  estimatedCostUsd?: number
  deltaBudget?: Partial<Pick<TaskBudget, "maxDurationMs" | "maxTokens" | "maxSubagents" | "maxCostUsd">>
  actorUserId?: string
  reason?: string
  sourceEventId?: string
  createdAt: string
}

type TaskUsageProjection = {
  totalTokens: number
  totalCostUsd: number
  subagentCount: number
  elapsedMs: number
  effectiveBudget: TaskBudget
  lastLedgerEntryId?: string
}

type UsagePrivacyDiagnostic = {
  ledgerEntryId: string
  taskId: string
  rejectedField: "prompt" | "tool_args" | "tool_result" | "secret" | "pii"
  outcome: "rejected_from_projection"
  at: string
}

type ExecutorContextSnapshot = {
  taskId: string
  executorId: string
  summarySha: string
  memorySha: string
  transcriptCursor: { fileOffset: number; messageId?: string }
  eventCursor: { fileOffset: number; eventId?: string }
  pinnedAt: string
}
```

### 1.2 Usage projection 规则（强约束）

1. `runtime/usage/ledger-reader` 必须在投影前校验每条 `UsageLedgerEntry`。
2. 含 prompt 原文 / tool args / tool result / secret / PII 的 entry 在 append-only 历史中保留，但被拒绝进 `TaskUsageProjection`，并发出 `usage_ledger_privacy_rejected` 事件。
3. 重复 `sourceEventId` 在投影中被忽略，不修改 ledger 行。
4. Budget overflow replay 必须使用 accepted source event id；不得从客户端可见的 SSE payload 估算。

### 1.3 Executor context snapshot 规则（强约束）

1. Executor 启动必须在第一次 LLM / tool call 之前把 `ExecutorContextSnapshot` 写入 task runtime 元数据。
2. 运行中 executor 只读 pin 住的 `summarySha` / `memorySha`；后续 compaction 只能影响下一次 executor 启动，不得变更已加载快照。
3. 启动时 sha mismatch / 缺 cursor / compaction 进行中必须发出 `context_snapshot_rejected` 并阻断 executor 启动直至修复完成。

### 1.4 关联事件 / 指标

- 事件：`usage_ledger_privacy_rejected` / `context_snapshot_pinned` / `context_snapshot_rejected`
- 指标：`usage_ledger_privacy_rejected_total` / `usage_ledger_repair_total` / `context_snapshot_pin_total`

---

## 2. 验收 A-57 至 A-67（追加于 claude-code 主线 1-56 之后）

| 编号 | 主题 | 来源 |
| --- | --- | --- |
| A-57 | SSE 续传测试必须覆盖 accepted cursor / stale event audit-only / duplicate raw event / schema invalid diagnostic-only / cursor reset 五类 fixture。 | codex 验收 57 |
| A-58 | `TaskControlChange` 测试必须覆盖 prepared 未生效 / active 未 ack / stale fencing token / cancel/revise 竞争四类失败窗口。 | codex 验收 58 |
| A-59 | `PlanRevisionChange` 测试必须覆盖 archive manifest 缺失 / 旧 artifact 移动失败 / new revision committed 但 ChangeRecord 缺失三类恢复。 | codex 验收 59 |
| A-60 | `ChannelConfigChange` 测试必须覆盖 secret rotate 崩溃窗口；任何读取 API 都不得回显 secret 明文。 | codex 验收 60 |
| A-61 | UsageLedger privacy 测试必须覆盖 prompt / tool args / tool result / secret / PII 字段拒绝；重复 `sourceEventId` 投影幂等。 | codex 验收 61 |
| A-62 | Context snapshot 测试必须证明运行中 executor 不受后续 compaction 影响；下一次 executor 启动能加载新的 SUMMARY / MEMORY sha。 | codex 验收 62 |
| A-63 | 高影响动作 nonce 测试必须覆盖 owner mismatch / target mismatch / expired nonce / double consume / natural-language-only false positive。 | codex 验收 63 |
| A-64 | 压缩候选进入 baseline 前必须通过七项 readiness checklist（owner / schema / event / metric / recovery / test / scope）；不完整候选只能进 backlog。 | codex 验收 64 |
| A-65 | Replay/register 与 StateEnumRegistry 实现前必须通过 implementation-slice matrix 检查：每个 replay recordType 和状态域都有 owner module / canonical file / schema/generated output / event/diagnostic / metric / recovery fixture / 验收映射；缺项时 runtime 构建或启动必须失败。 | codex 验收 65 |
| A-66 | Usage/context slice 必须拒绝含 prompt / tool args / tool result / secret / PII 的 ledger entry；重复 `sourceEventId` 只能投影忽略；运行中 compaction 不得改变已 pin 的 `ExecutorContextSnapshot`。 | codex 验收 66 |
| A-67 | baseline-v004 合成切片必须通过 candidate disposition gate：`ready` 可直接保留，`rewrite_required` 只能使用本附录 §4 重写后的 composite slice，`backlog` / `excluded` 不得进入 baseline 承诺。 | codex 验收 67 |

A-57 至 A-67 与 claude-code 主线 1-56 互不冲突；A-57（SSE replay 五类 fixture）与主线 41（SSE ack + replay 客户端可靠性）形成"测试 fixture 层"与"实现合同层"互补关系。

---

## 3. Phase-004 实现切片矩阵（codex v001 retained — Replay And State Registries）

baseline-v004 起，replay 与状态枚举规则收敛成实现切片，每个切片必须直接落到 owner module / canonical file / schema / 事件 / 指标 / 恢复 fixture / 验收映射。

| Slice | Owner module | Canonical files | Required schema / generated output | Event / diagnostic | Metric | Recovery fixture | Acceptance |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Replay register loader | `runtime/replay/register` | `state/replay/canonical-replay-register.json`, `state/replay/startup-replay-report.json` | `CanonicalReplayEntry`, `StartupReplayReport` | `startup_replay_conflict` | `startup_replay_record_total`, `startup_replay_conflict_total` | missing record type, duplicate projection owner, startupStep mismatch | A-51, A-52, A-53, A-54, A-65 |
| Event cursor index | `runtime/replay/event-cursor` | `tasks/<taskId>/events.jsonl`, `state/replay/event-cursor-index.json` | `EventEnvelope`, accepted cursor tuple | `schema_upgrade_warning`, diagnostic-only rejected event | `startup_replay_record_total{outcome}` | stale epoch, stale token, schema invalid, duplicate raw event | A-41, A-53, A-57, A-65 |
| State enum generator | `runtime/schema/state-enums` | `schema/state-enum-registry.json`, generated TS / OpenAPI / SSE enum artifacts | `StateEnumRegistry`, generated TypeScript union, JSON schema enum, OpenAPI enum, SSE `values` enum | `state_enum_unknown` | `state_enum_unknown_total` | unknown task / thread / revision / control / binding status | A-55, A-56, A-65 |
| State machine fixture pack | `runtime/state-machine/fixtures` | `tests/fixtures/state-machine/*.json`, `tests/fixtures/replay/*.json` | generated transition fixture manifest | `state_transition_blocked`, `state_enum_unknown` | existing state / replay counters | result-acceptance separation, `blocked` vs `needs_repair`, unknown enum | A-55, A-56, A-65 |

实现规则（强约束）：

1. `runtime/replay/register` 是 `CanonicalReplayRegister` 的唯一 writer；其它模块只能读取 loader 输出的 replay plan。
2. `runtime/schema/state-enums` 是状态枚举的唯一 source of truth；手写 union / OpenAPI enum / SSE values enum 视为实现错误。
3. 每个新增 `recordType` 或状态域必须同时更新本矩阵 + 设计文档 schema + 测试 fixture + 验收编号；缺任一项不得进入 active runtime。
4. `blocked` 与 `needs_repair` 区分必须在 fixture 中体现：业务可恢复阻塞走 `blocked`；replay / schema / 派生状态冲突走 `needs_repair`。

> 注：A-51 至 A-56 在 codex 验收编号体系内对应 replay / state 主题；本附录使用 A- 前缀避免与 claude-code 主线 1-56 冲突。实施时按 codex 编号 51-56 落地。

---

## 4. baseline-v004 Composite Slice Map（codex §10.2.5）

```ts
type BaselineV004Disposition = "ready" | "rewrite_required" | "backlog" | "excluded"

type BaselineV004CompositeSlice = {
  sourceVersion: string
  disposition: BaselineV004Disposition
  ownerModules: string[]
  schemas: string[]
  eventKinds: string[]
  metrics: string[]
  recoveryFixtures: string[]
  acceptanceIds: number[]
  copyPolicy: "direct" | "rewritten_only" | "excluded"
}

type TaskControlChange = {
  schemaVersion: 1
  changeId: string
  taskId: string
  signal: "pause" | "resume" | "cancel" | "revise"
  expectedFencingToken: number
  actorUserId: string
  status: "prepared" | "active_written" | "committed" | "failed"
  activeWrittenAt?: string
  committedAt?: string
  failureReason?: "stale_fencing_token" | "terminal_task" | "write_failed" | "committed_event_missing"
}

type PlanRevisionChange = {
  schemaVersion: 1
  changeId: string
  taskId: string
  previousRevisionId: string
  newRevisionId: string
  archiveManifestPath: string
  actorUserId: string
  status: "prepared" | "active_written" | "committed" | "failed"
  activeWrittenAt?: string
  committedAt?: string
  failureReason?: "archive_missing" | "active_revision_missing" | "change_record_missing" | "committed_event_missing"
}

type HighImpactActionRejectReason =
  | "owner_mismatch"
  | "target_mismatch"
  | "intent_mismatch"
  | "expired_nonce"
  | "double_consume"
  | "invalid_state"
  | "natural_language_only"

type HighImpactNonceRepair = {
  actionId: string
  reason: "consumed_without_event" | "event_without_consumed" | "expired_open_action" | "stale_event"
  outcome: "restored_open" | "completed_consume" | "expired_action" | "blocked_action"
}

const baselineV004CompositeSlices: BaselineV004CompositeSlice[] = [
  {
    sourceVersion: "v001",
    disposition: "ready",
    ownerModules: ["runtime/replay/register", "runtime/schema/state-enums", "runtime/state-machine/fixtures"],
    schemas: ["CanonicalReplayEntry", "StartupReplayReport", "StateEnumRegistry"],
    eventKinds: ["startup_replay_conflict", "state_enum_unknown"],
    metrics: ["startup_replay_record_total", "startup_replay_conflict_total", "state_enum_unknown_total"],
    recoveryFixtures: ["missing_record_type", "duplicate_projection_owner", "unknown_enum_repair"],
    acceptanceIds: [51, 52, 53, 54, 55, 56, 57, 65],
    copyPolicy: "direct"
  },
  {
    sourceVersion: "v004",
    disposition: "rewrite_required",
    ownerModules: ["runtime/task-control/change-log", "runtime/plan-revision/change-log"],
    schemas: ["TaskControlChange", "PlanRevisionChange"],
    eventKinds: ["task_control_change_committed", "plan_revision_change_committed"],
    metrics: ["task_control_change_total", "plan_revision_change_repair_total"],
    recoveryFixtures: ["prepared_without_active", "active_without_committed", "stale_fencing_token", "archive_manifest_missing", "change_record_missing"],
    acceptanceIds: [58, 59],
    copyPolicy: "rewritten_only"
  },
  {
    sourceVersion: "v005",
    disposition: "rewrite_required",
    ownerModules: ["client/projections/sse", "runtime/replay/event-cursor"],
    schemas: ["SseProjectionEnvelope", "AcceptedCursor"],
    eventKinds: ["schema_upgrade_warning"],
    metrics: ["startup_replay_record_total"],
    recoveryFixtures: ["accepted_cursor", "stale_event_audit_only", "duplicate_raw_event", "schema_invalid", "cursor_reset"],
    acceptanceIds: [41, 57],
    copyPolicy: "rewritten_only"
  },
  {
    sourceVersion: "v006",
    disposition: "ready",
    ownerModules: ["runtime/usage/ledger-reader", "runtime/usage/projection", "runtime/context/snapshot"],
    schemas: ["UsagePrivacyDiagnostic", "TaskUsageProjection", "ExecutorContextSnapshot"],
    eventKinds: ["usage_ledger_privacy_rejected", "context_snapshot_pinned", "context_snapshot_rejected"],
    metrics: ["usage_ledger_privacy_rejected_total", "usage_ledger_repair_total", "context_snapshot_pin_total"],
    recoveryFixtures: ["privacy_fields_present", "duplicate_source_event_id", "compaction_during_run", "sha_mismatch"],
    acceptanceIds: [61, 62, 66],
    copyPolicy: "direct"
  },
  {
    sourceVersion: "v007",
    disposition: "rewrite_required",
    ownerModules: ["runtime/security/high-impact-actions", "runtime/replay/high-impact-actions"],
    schemas: ["PendingHighImpactAction", "HighImpactActionRejectReason", "HighImpactNonceRepair"],
    eventKinds: ["high_impact_action_issued", "high_impact_action_consumed", "high_impact_action_rejected", "high_impact_action_repaired"],
    metrics: ["high_impact_action_issue_total", "high_impact_action_reject_total", "high_impact_action_repair_total"],
    recoveryFixtures: ["owner_mismatch", "target_mismatch", "expired_nonce", "double_consume", "natural_language_only"],
    acceptanceIds: [63],
    copyPolicy: "rewritten_only"
  },
  {
    sourceVersion: "v008",
    disposition: "rewrite_required",
    ownerModules: ["runtime/channel/config-store", "gateway/channel-config-api", "runtime/replay/channel-config"],
    schemas: ["ChannelConfigChange", "ChannelConfigView", "ChannelConfigRepair"],
    eventKinds: ["channel_config_prepared", "channel_config_committed", "channel_config_failed", "channel_config_secret_redacted", "channel_config_repair"],
    metrics: ["channel_config_change_total", "channel_config_secret_read_blocked_total", "channel_config_repair_total"],
    recoveryFixtures: ["prepared_without_active", "active_without_committed", "committed_without_event", "read_secret_violation"],
    acceptanceIds: [60],
    copyPolicy: "rewritten_only"
  },
  {
    sourceVersion: "v009",
    disposition: "rewrite_required",
    ownerModules: ["docs/autoresearch"],
    schemas: ["CompressionCandidateReadiness"],
    eventKinds: [],
    metrics: [],
    recoveryFixtures: ["ready_candidate", "rewrite_required_candidate", "backlog_candidate", "excluded_candidate"],
    acceptanceIds: [64, 67],
    copyPolicy: "rewritten_only"
  }
]
```

> 注：本附录中 `acceptanceIds` 沿用 codex 路线编号（51-67），实际落到验收测试时映射为本附录 §2 的 A-51 至 A-67（A-51 至 A-56 = codex 51-56，未在 §2 表格列出但仍属同一编号体系；A-57 至 A-67 见 §2 表格）。

---

## 5. 合成规则（强约束）

1. `copyPolicy: "direct"` = 候选已 retained，可直接作为 baseline spine（v001 replay/state、v006 usage/context）。
2. `copyPolicy: "rewritten_only"` = 原始 process 版本仅作 evidence；baseline 必须使用本附录 §4 重写后的 schema / event / metric / 测试合同。
3. 任何不在 `baselineV004CompositeSlices` 中的候选默认 `excluded`，除非后续批次创建一个新的 ordinary 版本并通过 readiness gate 七项检查（owner / schema / event / metric / recovery / test / scope）。
4. Compression-readiness 记录是文档过程产物，不创建 runtime 事件或 runtime 指标（见 §4 v009 disposition）。
5. v002 / v003 的 raw transaction wording / event aliases、v010 的 unmapped-candidate exception、以及所有 provider setup / RBAC / HA / billing / governance UI / WebSocket / secret-vault 产品化范围都不进入 baseline-v004。

---

## 6. 排除清单（codex baseline-v004 显式排除，与 claude-code 黑白名单一致）

- 多机部署（master / worker 物理分离）。
- Slack / 企业微信 / 邮件等多 provider 全量实现。
- prompt 版本化、模型路由 / fallback / 速率限制。
- 自动 promote、数据库审计、合并 jsonl 为单文件。
- subagent 深度 ≥ 2、独立 RetryPolicy（per-skill / per-task override）、Plan revision patch 模式。
- 多 active task、企业级 RBAC、SLA budget split、per-tenant retry 配额。
- retry storm circuit breaker、retry × thread 共享、SkillManifest retry_override。
- governance UI、外部 audit API、provider setup flows、secret-vault 产品化范围。
- WebSocket 扩展（v2 RFC）、HA、billing、retry feature 扩展。

任何后续 v2 RFC 必须在独立 track（`tracks/v2-rfc/...`）中提案，不允许 backport 进 v1 baseline。

---

## 7. 与 claude-code 主线的合成边界

- claude-code §16.1-16.3 SSE ack + replay 是 v1 实现合同（双向握手协议）；本附录 §4 v005 SseProjectionEnvelope / AcceptedCursor 是 schema 锚点；A-57 是测试 fixture。三者共生，不冲突。
- claude-code §9.1 plan_update × retry 配额重置事务（步骤 a-e）是 v1 实现合同；codex 的 audit-driven repair fiber 是 v2 RFC 候选（见 synthesis.md §5），不进 v1 baseline。
- claude-code §17.6 events.jsonl 64MB / 30d 归档与 codex composite slice 中的 event cursor index 不冲突：归档算法属于 v005 cumulative 实施合同；event cursor index 属于 replay/state 实现矩阵；两者通过 `tasks/<taskId>/events.jsonl` 同一 canonical 文件协作。
- claude-code §18.4 lastFailureReason 6 类 PII 脱敏与本附录 §1.2 UsageLedger 隐私拒绝不冲突：前者作用于 `lastFailureReason` 字段写盘前；后者作用于 `UsageLedgerEntry` 投影前；两者覆盖不同字段。

合成边界声明：本附录是 **structural patch**，不替换 `requirement.md` / `design.md` 主线；它在主线之上叠加 readiness gate / composite slice / privacy / context pinning 治理层。任何主线规则（claude-code 主线 1-56）与本附录 A-57 至 A-67 之间的实施冲突必须在 v2 RFC 中解决，不允许 v1 阶段双向修改。
