# AI 自动工作流系统架构设计

版本：0.5-twin-track-baseline
日期：2026-04-29
状态：双子星螺旋式迭代基线

---

## 0. 阅读指南

- 第 1–2 章：设计目标、参考项目复用结论。
- 第 3 章：总体架构（角色化 bot-runtime）。
- 第 4 章：分层设计（Client / Gateway / Channel / Guard / ThreadLoop / Executor）。
- 第 5 章：进程内分层（ThreadLoop + Executor）。
- 第 6 章：bot-runtime 角色（master / worker / hybrid）。
- 第 7 章：核心数据模型。
- 第 8 章：文件系统结构。
- 第 9 章：状态机。
- 第 10 章：ThreadLoop ↔ Executor 通信协议。
- 第 11 章：Runtime Loop 与工具协议。
- 第 12 章：Skills 设计。
- 第 13 章：Message Guard 设计。
- 第 14 章：Channel 子系统与飞书 Provider。
- 第 15 章：CriticalNodePolicy 机制。
- 第 16 章：客户端流式协议（SSE）。
- 第 17 章：故障恢复。
- 第 18 章：安全与沙箱。
- 第 19 章：观测与审计。
- 第 20 章：测试与评测策略。
- 第 21 章：工程默认值清单。
- 第 22 章：与参考项目的复用映射。
- 第 23 章：第一版落地范围与风险。
- 附录：命名一致性约定、决策卡片速查。

---

## 1. 设计目标

本设计面向"AI 员工"式自动工作流系统。用户通过客户端或飞书等远程渠道与系统持续沟通，系统在 thread 内维护上下文、任务列表、计划、执行状态与产物。`bot-runtime` 像员工一样持续工作，按角色配置切分调度面（master）与执行面（worker）。

设计重点不是做一个远程调用 agent 的工具，而是建立一个**可持久、可观察、可确认、可变更、可恢复、可拦截的工作系统**。

核心设计原则：

- **AI 员工高自治 + 关键节点拦截**：任务确认后自主推进；只在用户配置的关键节点回到人工。
- **TaskList 唯一权威**：不维护独立 TaskQueue 数据，调度从 List 投影队列视图。
- **进程内分层**：ThreadLoop（thread 主循环，常驻轻量）+ Executor（task 执行循环，短命）；用户可在执行中随时插话。
- **bot-runtime 通用化**：单一二进制 + 配置化角色（master / worker / hybrid），单机 v1 hybrid 一键起，多机 v2 通过共享存储或 RPC 协调。
- **文件系统持久化优先**：所有关键状态（task、plan、绑定、job、policy）都落盘，进程崩溃可恢复。
- **通用 Channel + 可插拔 Provider**：飞书是第一种 provider，runtime 不直接依赖 Feishu SDK。

---

## 2. 参考项目复用结论

### 2.1 Claude Code 可复用点

`claude-code-analysis/` 提供 agent runtime 内核参考：

- Query / agent loop：模型响应、tool_use、tool_result 回流形成循环。
- Tool 协议：schema、权限、只读 / 破坏性、并发安全、UI 呈现、结果映射。
- Tool orchestration：按并发安全性分批执行工具，延迟应用上下文修改。
- Subagent / multi-agent：主 agent 派生 worker，worker 独立上下文，结果回流主线程。
- Skills：Markdown + metadata + resources 的渐进加载能力包。
- Transcript：append-only JSONL 的 session 持久化。
- Context compact：长会话压缩、状态补偿、工具 / 文件 / skill 重注入。
- Memory：文件化、多层级、可治理的记忆系统。

### 2.2 DeerFlow 可复用点

`deer-flow/` 提供产品化 super agent harness 参考：

- Harness / App 分层：agent 内核与产品入口解耦。
- Gateway + runtime 架构：非 agent API 与 agent 执行分离。
- Per-thread workspace：每个 thread 有独立 workspace / uploads / outputs。
- Middleware pipeline：thread data、uploads、sandbox、summarization、todo、memory、clarification 等横切能力插件化。
- Streaming：`values` / `messages` / `custom` 三类事件并行输出。
- Artifacts：`present_files` 将 outputs 目录产物显式展示给用户。
- IM Channels：Channel / MessageBus / ChannelStore / FeishuChannel 已覆盖远程消息接入基本形态。
- Subagent：`task` tool、后台执行、timeout、custom event 推送进度。

### 2.3 xuedian 可复用点

`xuedian/servers/bot-runtime` 提供文件系统化 `bot-runtime` 与飞书通道实现参考：

- 实例级持久化：`DATA_DIR/instances/<runtime-id>/state`，通过稳定 runtime id 与 `.lock` 保证重启恢复与单实例占用。
- Channel 状态库：channel 配置、thread binding、chat claim、webhook event、channel message、job queue 全部落盘。
- 飞书入站：webhook 签名校验、URL verification、长连接接收、消息归一化、event id 幂等。
- 飞书出站：创建群、删除群、发送消息通过 channel job runner 异步执行。
- 绑定保护：`chat-claims/<channel>/<external-chat-id>` 防止一个外部群聊绑定多个 thread。
- Guardian：bot 私聊和未绑定群只作为控制面入口，不直接进入业务 thread。
- 已绑定群路由：只有 `@bot` 或回复 bot 消息才进入业务 thread。
- 客户端配置：`apps/chat` 通过 API 代理读取 / 保存飞书配置，读取时 Secret 只返回 `hasSecret` 状态。

### 2.4 不建议照搬的部分

- 不建议第一版直接照搬完整 LangGraph Server + Gateway + Nginx 多进程部署复杂度。
- 不建议把 `taskList` 简化成 LangChain TodoList。
- 不建议完全依赖 LLM 做消息守卫；消息来源、thread 映射、幂等、权限、已确认状态必须由确定性代码处理。
- 不建议让 LarkBot 消息直接进入 runtime；必须先经过消息守卫和 thread 关联层。
- 不建议把 `xuedian` 的 Feishu 类型、job 类型和 repository 方法原样写死到核心模型中；应抽成 provider 接口。

---

## 3. 总体架构

```mermaid
flowchart LR
  Client["客户端"] --> Gateway["Gateway API"]
  Lark["Feishu / Slack / ..."] --> ChIngress["Channel Ingress"]
  Gateway --> Guard["MessageGuard"]
  ChIngress --> Guard

  Guard --> RM["bot-runtime (role=master)"]
  RM --> ThreadLoops["ThreadLoop 池<br/>(每 thread 一个)"]

  ThreadLoops --> Jobs[("data/.../jobs/<br/>文件队列")]
  Jobs --> RW1["bot-runtime (role=worker)"]
  Jobs --> RW2["bot-runtime (role=worker)"]

  RW1 --> Exec1["Executor 池"]
  RW2 --> Exec2["Executor 池"]

  Exec1 --> Tools["Tools / Skills / MCP / Subagents"]
  Exec2 --> Tools

  Exec1 --> Events[("events.jsonl<br/>事件流")]
  Exec2 --> Events
  Events --> ThreadLoops

  ThreadLoops --> Gateway
  ThreadLoops --> ChOutbound["Channel Outbound Job"]
  ChOutbound --> Lark
```

**单机部署（v1 推荐）**：`role: hybrid`，所有方框落到一个进程内，`jobs/` 退化为同进程文件传递（仍走文件以便恢复）。

**多机部署（v2）**：master 一台、worker N 台，共享 `data/instances/<runtime-id>/state/`（NFS / S3FS / 共享卷），`jobs/` 是真正的跨进程协调点。

---

## 4. 分层设计

### 4.1 Client 层

职责：

- 展示 thread 对话、TaskList、active task、plan、PlanRevision 时间线。
- 展示 runtime events、tool call、subagent、artifact。
- 提供确认交互：确认 task / plan、确认变更、关键节点审批、取消、暂停。
- 提供 channel 配置和绑定状态查看。
- 读取 channel 配置时只展示脱敏字段，Secret 只展示 `hasSecret`。

可复用 DeerFlow：

- workspace 页面结构。
- MessageList 的消息分组思路。
- TodoList / SubtaskCard 的进度展示。
- Artifact panel / artifact preview / download。
- useStream 风格的流式状态消费。

需要新增：

- 正式 TaskList 面板。
- task 草稿 / plan 草稿确认 UI。
- plan revision 时间线 + 变更历史面板。
- 消息守卫判定结果展示（含 `shortCircuited` 标记）。
- channel 配置抽屉：启用 / 禁用、provider 配置、Secret 重新输入保存。
- thread channel 绑定状态展示。
- 关键节点拦截审批 UI。

### 4.2 Gateway API 层

职责：

- 提供客户端 REST / SSE API（v2 再上 WebSocket）。
- 接收客户端消息并转交消息守卫。
- 暴露 thread / task / plan / artifact / runtime 状态查询。
- 管理模型、skills、tools、MCP、runtime 注册信息。
- 管理 channel provider 配置、绑定状态和 webhook 入口。
- 管理 CriticalNodePolicy CRUD。
- 对外屏蔽 runtime 运行形态。

可复用 DeerFlow：`/api/models`、`/api/skills`、`/api/mcp`、`/api/threads/{id}/uploads`、`/api/threads/{id}/artifacts`。

需要新增：

- `/api/users/me`
- `/api/threads/{id}/tasks`
- `/api/threads/{id}/active-task`
- `/api/tasks/{id}/plan`
- `/api/tasks/{id}/confirm`
- `/api/tasks/{id}/critical-node/approve`
- `/api/plans/{id}/confirm`
- `/api/plans/{id}/revisions`
- `/api/threads/{id}/events?cursor=<lastEventId>`（SSE）
- `/api/runtime/register`
- `/api/runtime/heartbeat`
- `/api/channels`
- `/api/channels/{provider}/config`
- `/api/channels/{provider}/webhook`
- `/api/threads/{id}/channel-bindings`
- `/api/critical-node-policies`

### 4.3 Channel Ingress 层

职责：

- 接收外部渠道（飞书、Slack 等）的 webhook / 长连接事件。
- provider 验签与 challenge 处理。
- 消息归一化为统一 `InboundMessage`。
- 按 provider event id 做幂等。
- 查找 binding，识别"是否回复 bot"防回环。
- 把 InboundMessage 与上下文（source / binding / fromUser）转给 MessageGuard。

详见第 14 章。

### 4.4 Message Guard 层

消息守卫是本项目相比 DeerFlow 必须新增的关键层。

职责：

- 来源识别：客户端 / Lark 私聊 / Lark 群聊及其他 channel provider。
- thread 关联或创建。
- 幂等处理。
- 两阶段判断：规则短路（成本控制）→ LLM 结构化分类。
- 输出 `GuardDecision`，含 `shortCircuited` 与 `ruleHits`。
- LLM 不可用时降级为纯规则 + 全部标 `chat`，并广播 `guard_degraded` 事件。

详见第 13 章。

### 4.5 ThreadLoop 层（master 角色驻留）

ThreadLoop 是 thread 维度的 actor，常驻轻量：

- 接收 inbound 事件、客户端事件、Executor 上报事件。
- 维护 thread 状态（chatting / planning / waiting_confirmation / waiting_result_acceptance / working / blocked / awaiting_critical_node / idle）。
- 对话与澄清。
- 草稿 task / plan 生成与确认门禁。
- 写 `control.json` 控制 Executor。
- 管理 PlanRevision 流转（生成新 revision、归档旧 artifact）。
- 通过 SSE 推送事件给客户端、通过 channel outbound job 推送给绑定渠道。

每个 thread 的 ThreadLoop 是单线程消费它的事件队列（飞书入站、客户端入站、Executor 上报、master 通知都进同一队列），天然串行，不需要锁。

### 4.6 Executor 层（worker 角色驻留）

Executor 是 task 维度的对象（per task），短命：

- 拉取 master 派发的 `execute_task` job，写 `lockHolder` / `leaseExpireAt`。
- 加载 task / plan / context / workspace。
- 执行 agent loop（详见第 11 章）。
- 在 skill 选择、skill action 执行、tool dispatch 前评估 CriticalNodePolicy。
- 写 events.jsonl，按 graceful 策略响应 control.json 信号。
- task 完成后写 task summary 回 thread。

### 4.7 Master 调度层（master 角色驻留）

职责：

- 管理 runtime 注册和心跳（v1 单机本身就是 runtime）。
- 从 TaskList 投影"可执行队列视图"，按 thread 维度依次取下一个 confirmed/queued task。
- 派发 `execute_task` job 到 `jobs/pending/`。
- 处理失败重试、暂停、取消。
- 收集 runtime / executor 状态，同步给 Gateway。

第一版单 runtime（hybrid），但接口预留多 worker 注册。

---

## 5. 进程内分层：ThreadLoop + Executor

### 5.1 为什么拆开

| 维度 | 拆（选择） | 不拆 / 单 loop |
|---|---|---|
| 对象划分 | thread loop（per thread）+ Executor（per task） | 单一 loop |
| LLM 上下文窗口 | thread ctx 与 task ctx 各一份 | 全混，长任务会爆 |
| 用户中途发消息 | thread loop 一直在听，立刻处理 | 单 loop 在跑工具，要插"消息处理点" |
| Executor 崩了 | thread loop 还在，task 标记 blocked 重排 | 整 thread 死 |
| 跨进程（master / worker） | 天然支持 | 不好拆 |
| 飞书 + 主子 bot 消息并发 | thread loop 单线程串行 | 抢锁 |
| 上下文压缩负担 | 自然分离 | 主动压缩 |

**选择拆开**的最强理由：用户提的两个并发场景（master 在干活时飞书用户发消息、飞书消息和主子 bot 消息同时到）在拆开模型下天然成立，不需要靠"打断 LLM"或"分布式锁"。

### 5.2 拆开的具体安排

- bot-runtime 进程内引入两类对象：`ThreadLoop`（thread 维度）和 `Executor`（task 维度）。
- task 上下文与 thread 上下文文件分离：`tasks/<task-id>/context/` 单独存。
- task 完成后 Executor 写"task summary"回 thread，长 transcript 不必倒灌。
- thread loop 始终在线接消息，Executor 短命可崩可重启。
- 与角色配置组合：master 角色进程只起 ThreadLoop 池；worker 角色进程只起 Executor 池；hybrid 角色都起。

---

## 6. bot-runtime 角色

### 6.1 角色配置

bot-runtime 是单一二进制 / 单一服务，启动时按配置切角色：

- `role: master` — 进程内只跑 ThreadLoop 池，不跑 Executor。
- `role: worker` — 进程内只跑 Executor 池，不跑 ThreadLoop。
- `role: hybrid` — 同进程内两类都跑，v1 单机部署默认。

配置项：环境变量 `BOT_RUNTIME_ROLE`，取值 `master` / `worker` / `hybrid`。

### 6.2 角色间通信

master 角色与 worker 角色之间通过文件队列 `jobs/` + 事件流 `events.jsonl` 协调，不需要直接 RPC：

- 跨进程通信走持久化层：master 写"分配 task" job，worker 拉去执行；worker 写事件，master 投影到 ThreadLoop。
- v2 多机：可选用 RPC 替换文件队列（接口不变）。

### 6.3 解决两个具体并发场景

1. **master 在干活时飞书用户发消息**：master 角色的 bot-runtime 进程里 ThreadLoop 是常驻的，飞书 inbound 走 channel ingress → guard → 对应 thread 的事件队列；当时 master 即使在派活也不会阻塞此入口。
2. **飞书消息和主子 bot 消息同时到**：每个 thread 的 ThreadLoop 是单线程消费它的事件队列（飞书入站、客户端入站、Executor 上报、master 通知都进同一队列）；天然串行，不需要锁。

---

## 7. 核心数据模型

### 7.1 User（v1 新增）

```ts
type User = {
  id: string
  displayName: string
  channelIdentities: {
    feishu?: { openId: string; tenantKey?: string }
    slack?: { userId: string; teamId: string }
    email?: string
  }
  createdAt: string
  updatedAt: string
}
```

### 7.2 Thread

```ts
type Thread = {
  id: string
  ownerUserId: string
  title: string
  status:
    | "idle"
    | "chatting"
    | "planning"
    | "waiting_confirmation"
    | "working"
    | "awaiting_critical_node"
    | "waiting_result_acceptance"
    | "blocked"
    | "needs_repair"
  taskListId: string
  activeTaskId?: string         // 0..1，严格 1 个 active running
  draftTaskId?: string
  draftPlanId?: string
  channelBindingIds: string[]   // 多绑定，跨 provider 也允许
  contextSummary?: string
  createdAt: string
  updatedAt: string
}
```

### 7.2.1 TaskList

```ts
type TaskList = {
  id: string
  schemaVersion: number
  threadId: string
  taskIds: string[]              // 按 confirmedAt 追加排序
  activeTaskId?: string          // 0..1，且必须属于 taskIds
  completedTaskIds: string[]     // UI 默认折叠，仍保留历史
  cancelledTaskIds: string[]
  updatedByEventId: string
  createdAt: string
  updatedAt: string
}
```

TaskList 不替代 `Task.status`。它只保存 thread 级任务顺序和当前 active 指针，任务详情仍在 `tasks/<task-id>/task.json`。

TaskList 不变量：

- `taskIds` 不包含重复 id。
- `activeTaskId` 为空或属于 `taskIds`。
- `completedTaskIds` / `cancelledTaskIds` 必须是 `taskIds` 的子集。
- TaskList 修改必须同时追加 `task_list_changed` 事件；重启恢复时比较 `task-list.json`、事件投影和 task 文件并按第 17.2.1 节修复。

#### 7.2.2 TaskListRepair

```ts
type TaskListRepair = {
  id: string
  schemaVersion: number
  threadId: string
  reason:
    | "missing_task_in_list"
    | "dangling_task_id"
    | "duplicate_task_id"
    | "dangling_active_task"
    | "order_mismatch"
    | "draft_task_in_list"
  before: Pick<TaskList, "taskIds" | "activeTaskId" | "completedTaskIds" | "cancelledTaskIds">
  after: Pick<TaskList, "taskIds" | "activeTaskId" | "completedTaskIds" | "cancelledTaskIds">
  affectedTaskIds: string[]
  strategy: "event_projection" | "task_file_scan" | "drop_invalid_reference" | "dedupe_preserve_first"
  createdAt: string
}
```

落盘位置：`state/_diagnostics/task-list-repairs.jsonl`。修复记录 append-only，不覆盖原始 task 文件或事件文件。

### 7.3 Task

```ts
type Task = {
  id: string
  threadId: string
  ownerUserId: string             // 等于发起者 User
  confirmedByUserId?: string      // 必须等于 ownerUserId
  confirmedAt?: string
  title: string
  description: string
  status:
    | "draft"
    | "confirmed"
    | "queued"
    | "running"
    | "awaiting_critical_node"
    | "awaiting_result_acceptance"
    | "changing"
    | "blocked"
    | "failed"
    | "cancelled"
    | "completed"
    | "needs_repair"
  sourceMessageIds: string[]
  planId?: string
  activePlanRevisionId?: string
  assignedRuntimeId?: string
  assignedExecutorId?: string     // worker 角色进程内的 executor 实例 id
  budget?: TaskBudget
  retry?: TaskRetryState
  usageLedgerRef?: string
  artifactIds: string[]
  changeRecordIds: string[]
  archivedRevisionIds: string[]   // 历史 plan revision
  createdAt: string
  updatedAt: string
}

type TaskBudget = {
  maxDurationMs?: number          // 默认 4h
  maxTokens?: number              // 默认 1M
  maxSubagents?: number           // 默认 8
  maxCostUsd?: number
  maxRetries?: number             // 默认 2，仅 transient_error 自动重试
}
```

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
```

`tasks/<task-id>/usage-ledger.jsonl` 是 usage 的唯一事实源；当前用量只从 ledger 投影，不写可变累计字段。Ledger 禁止保存 prompt 原文、tool args、tool result、secret 或 PII。

```ts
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

Usage projection rules:

1. `runtime/usage/ledger-reader` validates every `UsageLedgerEntry` before projection.
2. Entries containing prompt text, tool args, tool result, secret or PII are preserved in append-only history but rejected from `TaskUsageProjection` and emit `usage_ledger_privacy_rejected`.
3. Duplicate `sourceEventId` is ignored in projection without mutating the ledger row.
4. Budget overflow replay uses the accepted source event id and never estimates from client-visible SSE payload.

Context snapshot rules:

1. Executor startup writes `ExecutorContextSnapshot` into task runtime metadata before first LLM/tool call.
2. The running executor reads only pinned `summarySha` / `memorySha`; later compaction affects only the next executor start.
3. sha mismatch, missing cursor, or compaction-in-progress at startup emits `context_snapshot_rejected` and blocks executor start until repair completes.

```ts
type TaskRetryState = {
  attemptCount: number
  maxRetries: number
  failureClass?: "transient_error" | "assertion_error" | "permission_error" | "user_cancelled"
  lastFailureReason?: string
  nextRetryAt?: string
  retryBackoffMs: number
}
```

### 7.3.1 ChangeRecord / ArtifactRecord

```ts
type ChangeRecord = {
  id: string
  schemaVersion: number
  threadId: string
  taskId: string
  ownerUserId: string
  kind: "task_update" | "plan_update" | "scope_change" | "recovery_rewrite"
  sourceMessageId: string
  guardDecisionId: string
  previousPlanRevisionId: string
  newPlanRevisionId: string
  archivedArtifactIds: string[]
  summary: string
  createdAt: string
}

type ArtifactRecord = {
  id: string
  schemaVersion: number
  threadId: string
  taskId: string
  planRevisionId: string
  path: string
  displayName: string
  mediaType: string
  sha256: string
  sizeBytes: number
  status: "active" | "archived" | "deleted"
  createdByEventId: string
  createdAt: string
  archivedAt?: string
}
```

`ChangeRecord` 使用 append-only JSONL；修正错误时追加新记录，不覆盖旧记录。`ArtifactRecord` 使用 `artifacts/<artifact-id>.json` 单文件索引，文件本体仍在 `outputs/` 或 `_archive/` 中。

#### 7.3.2 UploadRecord

```ts
type UploadRecord = {
  id: string
  schemaVersion: number
  threadId: string
  taskId?: string
  uploadedByUserId: string
  originalName: string
  mediaType: string
  sha256: string
  sizeBytes: number
  status: "quarantined" | "ready" | "rejected" | "cleaned"
  path: string
  validationReason?: string
  createdAt: string
  readyAt?: string
  rejectedAt?: string
}
```

Upload 文件布局：`user-data/uploads/_quarantine/`、`ready/`、`rejected/`。Executor 只能读取 `ready` upload；复制进 workspace 时记录 uploadId。Upload 不进入 artifact panel。

#### 7.3.3 SubagentRun / SubagentResult

```ts
type SubagentRun = {
  id: string
  schemaVersion: number
  parentTaskId: string
  parentStepId: string
  status: "running" | "completed" | "failed" | "timed_out" | "rejected"
  timeoutAt: string
  createdByEventId: string
  createdAt: string
  finishedAt?: string
}

type SubagentResult = {
  id: string
  schemaVersion: number
  subagentRunId: string
  parentTaskId: string
  summaryRef: string
  artifactRefs: string[]
  usageRef?: string
  createdAt: string
}
```

结果目录唯一为 `subagent-results/<id>.json`；不使用 `subagent-result/`。v1 默认禁止嵌套 subagent，预算超限 spawn 的 canonical 事件是 `subagent_spawn_rejected`。

#### 7.3.4 ToolAuthorizationDecision

```ts
type ToolAuthorizationDecision = {
  id: string
  schemaVersion: number
  threadId: string
  taskId: string
  toolName: string
  requestedPath?: string
  normalizedPath?: string
  decision: "allow" | "deny"
  reason?: "outside_workspace" | "destructive_without_policy" | "readonly_violation" | "invalid_path"
  sourceEventId: string
  createdAt: string
}
```

所有文件写入工具在执行前写 ToolAuthorizationDecision。deterministic deny 写 `tool_authorization_denied`，映射为 `permission_error`，不进入 transient retry。

#### 7.3.5 ContextCompaction

```ts
type ContextCompaction = {
  id: string
  schemaVersion: number
  threadId: string
  trigger: "token_window" | "transcript_count" | "task_completed" | "manual"
  sourceTranscriptCursor: { fileOffset: number; messageId?: string }
  sourceEventCursors: Record<string, { fileOffset: number; eventId?: string }>
  previousSummaryRef: string
  previousMemoryRef: string
  previousSummarySha256: string
  previousMemorySha256: string
  nextSummaryRef: string
  nextMemoryRef: string
  nextSummarySha256: string
  nextMemorySha256: string
  publishState: "prepared" | "committed" | "failed"
  failureReason?: string
  actor: "thread_loop" | "user"
  createdAt: string
  committedAt?: string
}
```

ContextCompaction 只更新 `context/SUMMARY.md` 与 `context/MEMORY.md` 派生视图；transcript、guard decisions 和 task events 仍是事实源。

### 7.4 Plan

```ts
type Plan = {
  id: string
  taskId: string
  status:
    | "draft"
    | "pending_confirmation"
    | "active"
    | "revising"
    | "superseded"
    | "completed"
  objective: string
  steps: PlanStep[]
  expectedArtifacts: string[]
  revisionIds: string[]
  createdAt: string
  updatedAt: string
}

type PlanStep = {
  id: string
  title: string
  description?: string
  status:
    | "pending"
    | "in_progress"
    | "completed"
    | "blocked"
    | "skipped"
    | "superseded"
    | "failed"
  startedAt?: string
  completedAt?: string
  evidence?: string[]
}
```

### 7.5 PlanRevision

```ts
type PlanRevision = {
  id: string
  planId: string
  taskId: string
  status: "draft" | "pending_confirmation" | "active" | "revising" | "superseded" | "completed"
  fullPlan: Plan          // 完整快照（v1 不做 patch）
  reason: string          // 为什么变更
  sourceMessageId: string
  archivedArtifactPaths: string[]   // _archive/<rev>/ 下文件
  supersededAt?: string
  createdAt: string
}
```

### 7.6 GuardDecision

```ts
type GuardDecision = {
  id: string
  schemaVersion: number
  guardVersion: string
  messageId: string
  threadId: string
  fromUserId?: string
  source: "client" | "lark_private" | "lark_group" | "slack" | string
  intent:
    | "chat"
    | "new_task"
    | "task_update"
    | "plan_update"
    | "confirm_task"
    | "confirm_plan"
    | "result_accept"
    | "result_revision"
    | "progress_query"
    | "cancel_task"
    | "irrelevant"
  targetTaskId?: string
  targetPlanId?: string
  targetApprovalId?: string
  shortCircuited: boolean    // 是否走规则短路（未过 LLM）
  decisionSource: "rule" | "llm" | "fallback_command"
  ruleHits: string[]         // 命中的规则 id
  confidence: number
  requiresUserConfirmation: boolean
  needsClarification: boolean
  reason: string
  createdAt: string
}
```

### 7.7 ChannelConfig

```ts
type ChannelConfig = {
  provider: "feishu" | "slack" | "wecom" | "email" | "custom"
  enabled: boolean
  ingress: {
    webhookEnabled?: boolean
    longConnectionEnabled?: boolean
  }
  publicFields: Record<string, string | boolean | number>
  secretRefs: Record<string, string>
  createdAt: string
  updatedAt: string
}
```

HTTP 读取配置时返回 `ChannelConfigView`，只能包含 `publicFields` 和 `hasSecret` 布尔值，不返回 Secret 明文。

```ts
type ChannelConfigChange = {
  schemaVersion: 1
  changeId: string
  provider: string
  op: "create" | "update" | "enable" | "disable" | "rotate_secret"
  actorUserId: string
  status: "prepared" | "active_written" | "committed" | "failed"
  secretVersion?: number
  secretFingerprint?: string
  preparedAt: string
  activeWrittenAt?: string
  committedAt?: string
  failureReason?: "write_failed" | "stale_event" | "secret_read_violation"
}

type ChannelConfigView = {
  provider: string
  enabled: boolean
  botName?: string
  operatorOpenId?: string
  hasSecret: boolean
  secretVersion?: number
  rotatedAt?: string
}

type ChannelConfigRepair = {
  changeId?: string
  provider: string
  reason: "prepared_without_active" | "active_without_committed" | "committed_without_event" | "stale_event"
  outcome: "failed_change" | "completed_commit" | "completed_event" | "blocked_config"
}
```

Channel config / secret 更新使用 `state/channel-config/changes/prepared/<changeId>.json` + `committed.jsonl` 事务。Secret value 只写 active config store；prepared change、committed log、事件和 HTTP 读取视图只能出现 `secretFingerprint`、`secretVersion`、`hasSecret` 或 `rotatedAt`。read API 返回 `ChannelConfigView`；任何尝试回显 secret material 的行为都写 `channel_config_secret_redacted`，但事件本身不得包含被拒绝的 secret。

### 7.8 ChannelBinding

```ts
type ChannelBinding = {
  id: string
  threadId: string
  provider: string
  externalConversationId?: string
  externalConversationType: "dm" | "group" | "topic"
  status: "binding" | "bound" | "unbinding" | "failed" | "disabled"
  createdBy: "client" | "guardian" | "runtime" | "admin"
  enabled: boolean
  notifyDefault: boolean   // notify target=all 时是否包含
  resetAfter?: string
  lastFailureReason?: string
  createdAt: string
  updatedAt: string
}
```

同一个 `provider + externalConversationId` 默认只能绑定一个 thread；该约束通过 `chat-claims/<channel-type>/<external-chat-id>` 索引保证。反向不防（一个 thread 可多个外部 chat）。

### 7.9 ChannelInboundEvent / ChannelJob

```ts
type ChannelInboundEvent = {
  id: string
  provider: string
  externalEventId: string
  externalMessageId?: string
  status: "received" | "processed" | "skipped" | "failed"
  payloadRef: string
  createdAt: string
  processedAt?: string
}

type ChannelJob = {
  id: string
  provider: string
  type: "create_conversation" | "delete_conversation" | "send_message"
  status: "pending" | "running" | "succeeded" | "failed" | "dead"
  dedupeKey?: string
  canonicalJobId?: string
  bindingId?: string
  deadLetterReason?: string
  payload: Record<string, unknown>
  result?: Record<string, unknown>
  attemptCount: number
  lastError?: string
  runAfter: string
  createdAt: string
  updatedAt: string
}
```

`send_message` 的 dedupe pointer 位于 `channel-job-dedupe/<dedupeKey>.json`，指向 `canonicalJobId`。损坏指针由启动修复写 `channel_job_dedupe_repair`，不得猜测重发。dead-letter job 写 `channel_job_dead_lettered`；failed binding 只在 `ChannelProvider.verifyConversation()` 可用后 reset。

### 7.9.1 NotifyResult

```ts
type NotifyTarget =
  | "all"
  | { provider: string }
  | { bindingId: string }

type NotifyBindingDecision =
  | "enqueued"
  | "sent"
  | "skipped_disabled"
  | "skipped_notify_default"
  | "binding_in_progress"
  | "binding_failed"
  | "binding_unavailable"

type NotifyBindingResult = {
  bindingId: string
  provider: string
  decision: NotifyBindingDecision
  jobId?: string
  reason: string
}

type NotifyResult = {
  status: "sent" | "enqueued" | "partial" | "binding_unavailable" | "binding_in_progress" | "binding_failed"
  target: NotifyTarget
  results: NotifyBindingResult[]
}
```

整体 `status` 计算规则：全部可投递 binding 都已同步发送则为 `sent`；至少一个入队且没有跳过 / 失败则为 `enqueued`；至少一个入队且还有跳过 / 失败则为 `partial`；没有任何 binding 可投递时按最高优先级失败原因返回。

### 7.10 CriticalNodePolicy

```ts
type CriticalNodePolicy = {
  id: string
  scope: "global" | "user" | "thread" | "skill"
  matcher: NodeMatcher
  action: "require_approval" | "block" | "log_only"
  ownerUserId: string
  enabled: boolean
  createdAt: string
}

type NodeMatcher =
  | { kind: "tool", toolName: string, argMatch?: Record<string, unknown> }
  | { kind: "skill", skillName?: string, riskClass?: "low" | "medium" | "high", actionName?: string }
  | { kind: "external_io", direction: "outbound", provider?: string }
  | { kind: "filesystem", op: "delete" | "overwrite", minCount?: number }
  | { kind: "budget_overflow", dim: "time" | "tokens" | "subagents" | "cost" }
  | { kind: "out_of_scope", planRevisionId: string }
```

加载顺序：global → user → thread → skill，后者覆盖前者。注入点：Executor 在 skill selection、skill action dispatch、tool dispatch 之前评估所有 policy。v1 默认值：空数组。

`kind="budget_overflow"` 的匹配上下文来自 `TaskUsageProjection` 与下一步消耗估算；它只在 `beforeBudgetedAction()` 中触发，不参与普通 tool / skill 风险匹配。

`kind="skill"` 的 schema 约束：`skillName` 与 `riskClass` 至少一个必填；`actionName` 只能和 `skillName` 或 `riskClass` 一起出现。它的匹配上下文由 skill registry 生成：

```ts
type SkillPolicyContext = {
  skillName: string
  riskClass: "low" | "medium" | "high"
  actionName?: string
  source: "public" | "custom" | "local"
  taskId: string
  planRevisionId: string
}
```

`skillName` 来自注册表稳定 key，`riskClass` 来自已通过 schema 校验的 frontmatter；缺少 `risk_class` 的 skill 在加载阶段失败，不进入 registry，也不会到达 policy 评估阶段。

### 7.10.1 PolicyChangeLog

```ts
type PolicyPublishState = "prepared" | "committed" | "failed"
type PolicyLifecycleState = "active" | "disabled" | "deleted"
type PolicyRepairState = "ok" | "pending_policy_repair"

type PersistedCriticalNodePolicy = CriticalNodePolicy & {
  lifecycleState: PolicyLifecycleState
  repairState: PolicyRepairState
  lastChangeId: string
  deletedAt?: string
}

type PolicyChangeLog = {
  schemaVersion: number
  changeId: string
  policyId: string
  op: "create" | "update" | "enable" | "disable" | "soft_delete"
  actorUserId: string
  createdAt: string
  publishState: PolicyPublishState
  before?: PersistedCriticalNodePolicy
  after?: PersistedCriticalNodePolicy
  reason?: string
}
```

发布顺序：

1. 写 `policy-changes/prepared/<change-id>.json`，`publishState="prepared"`。
2. 校验 `after.matcher`，包括 skill matcher 的 `skillName` / `riskClass` 至少一个必填。
3. 原子替换 `critical-node-policies/<policy-id>.json`，写入 `lastChangeId=<change-id>` 与 `repairState="ok"`。
4. append `policy-changes/committed.jsonl` 中的 `PolicyChangeLog{publishState:"committed"}`。
5. 写 `policy_change_committed` ExecutorEvent，供 SSE 与审计回放读取。

`soft_delete` 只把 active 文件改为 `lifecycleState:"deleted", repairState:"ok", enabled:false, deletedAt:<time>`；禁止物理删除 active 文件。`evaluatePolicies` 必须跳过 `lifecycleState!="active"`、`repairState!="ok"` 或 `enabled=false` 的 policy。

### 7.11 RuntimeRegistration

```ts
type RuntimeRegistration = {
  runtimeId: string
  serverId: string
  role: "master" | "worker" | "hybrid"
  workspaceRoot: string
  capabilities: string[]
  enabledSkills: string[]
  maxConcurrentTasks: number
  heartbeatAt: string
}
```

---

## 8. 文件系统结构

```text
data/
  instances/
    <runtime-id>/
      .lock                              # 单进程独占（v1 hybrid 模式）
      .runtime-info.json                 # role, version, startedAt, fencingTokenSeed
      state/
        users/<user-id>.json
        threads/
          <thread-id>/
            thread.json
            task-list.json
            transcript.jsonl
            guard-decisions.jsonl
            context/
              THREAD.md
              SUMMARY.md
              MEMORY.md
              compactions/
                prepared/<compaction-id>.json
                backups/<compaction-id>/SUMMARY.md.old
                backups/<compaction-id>/MEMORY.md.old
                failed.jsonl
                committed.jsonl
                events.jsonl
            drafts/
              task-draft.json
              plan-draft.json
            tasks/
              <task-id>/
                task.json
                plan.json                # = activeRevision 的快照
                plan-revisions/
                  <revision-id>.json
                change-records.jsonl
                artifacts/
                  <artifact-id>.json
                uploads/
                  <upload-id>.json
                subagents/
                  <subagent-run-id>.json
                subagent-results/
                  <subagent-result-id>.json
                events.jsonl             # Executor 写、ThreadLoop 读
                control.json             # ThreadLoop 写、Executor 读
                usage-ledger.jsonl       # UsageLedgerEntry append-only
                logs/
                context/                 # task 级上下文，独立于 thread context
                user-data/
                  workspace/             # bash 默认工作目录
                  uploads/
                    _quarantine/
                    ready/
                    rejected/
                  outputs/
                    _archive/<revision-id>/   # 旧 artifact 归档
        bindings/
          <thread-id>/<channel-type>/<binding-id>/
            active.json
            history/
        chat-claims/<channel-type>/<external-chat-id>
        channels/<channel-type>.json
        channel-config-changes/
          prepared/<change-id>.json
          committed.jsonl
          failed.jsonl
        channel-job-dedupe/<dedupe-key>.json
        channel-messages/<channel-type>/_idx
        critical-node-policies/
          <policy-id>.json
        policy-changes/
          prepared/<change-id>.json
          committed.jsonl
          failed.jsonl
        jobs/
          pending/<job-id>.json
          locked/<job-id>.json           # 含 lockHolder, leaseExpireAt
          done/<job-id>.json
          failed/<job-id>.json
          dedupe/<dedupe-key>            # idempotency
        webhooks/<channel-type>/<event-id>.json
        _diagnostics/
          task-list-repairs.jsonl
        _index/                          # 重建索引时落盘
      workspace/                         # runtime 级公共 workspace（罕用）
  skills/
    public/
    custom/
```

设计要点：

- 实例级隔离：通过 `runtimeId` 与 `.lock` 保证。
- 多绑定结构：`bindings/<thread-id>/<channel-type>/<binding-id>/`（不是单文件）。
- 不维护独立 TaskQueue 目录：`tasks/<task-id>/task.json` 是 single source of truth；调度从扫描派生。
- task 级上下文与 thread 级上下文分目录（`tasks/<task-id>/context/` vs `threads/<thread-id>/context/`）。
- 旧 artifact 归档在 `outputs/_archive/<revision-id>/`。

---

## 9. 状态机

### 9.1 Task 状态

```mermaid
stateDiagram-v2
  [*] --> draft
  draft --> confirmed: user confirm
  confirmed --> queued: master picks
  queued --> running: executor leases
  running --> awaiting_critical_node: critical-node hit
  awaiting_critical_node --> running: user approve
  awaiting_critical_node --> cancelled: user reject
  running --> blocked: ask_clarification
  blocked --> running: user reply
  running --> changing: user revise
  changing --> queued: revision confirmed (new revision becomes active)
  running --> awaiting_result_acceptance: executor_finished completed
  awaiting_result_acceptance --> completed: owner accepts result
  awaiting_result_acceptance --> changing: owner requests revision
  running --> failed
  failed --> queued: master retry transient error within budget
  confirmed --> cancelled
  queued --> cancelled
```

重试不变量：

- `completed` / `cancelled` 是吸收态，不允许进入 queued。
- `awaiting_result_acceptance` 不是 terminal，也不是 retryable failure；TaskList 修复必须保留它作为 active candidate。
- `failed -> queued` 只允许 master 调度器执行，且需要 `retry.failureClass="transient_error"`、`retry.attemptCount < retry.maxRetries`、`now >= retry.nextRetryAt`。
- `failed -> queued` 不改变 TaskList 顺序；task 仍保留原 taskId 和 active plan revision。
- 非瞬时失败或重试耗尽时写阻断事件，不再自动调度。
- `needs_repair` 不参与自动调度；只有启动修复或人工诊断明确解决 replay/schema 冲突后才能回到可调度状态。

### 9.2 Thread 状态

`idle` / `chatting` / `planning` / `waiting_confirmation` / `working` / `awaiting_critical_node` / `waiting_result_acceptance` / `blocked` / `needs_repair`

`needs_repair` 只由 replay、schema 或派生状态冲突投影产生；它不是用户业务阻塞，不能由普通回复解除。

### 9.3 Plan 状态

`draft` / `pending_confirmation` / `active` / `revising` / `superseded` / `completed`。每次变更产生新 `PlanRevision`，旧 revision.status = `superseded`。

### 9.4 确认门禁

任何正式执行都必须满足：

- `task.status` ∈ {`confirmed`, `queued`}。
- `plan.status` = `active`。
- `task.confirmedByUserId` = `task.ownerUserId`（仅发起者本人可确认）。
- task 已进入 thread.taskList。
- 存在对应的 `confirm_task` / `confirm_plan` `GuardDecision`。

不满足时 Executor 不启动，ThreadLoop 继续澄清或等待确认。

---

## 10. ThreadLoop ↔ Executor 通信协议

### 10.1 派活：master → worker

文件位置：`data/instances/<runtime-id>/state/jobs/pending/<job-id>.json`

```ts
type ExecuteTaskJob = {
  id: string
  type: "execute_task"
  taskId: string
  threadId: string
  planRevisionId: string
  assignedAt: string
  fencingToken: number     // master 单调递增
  budget?: TaskBudget
}
```

worker 拉取 → 移到 `jobs/locked/<job-id>.json` 并写 `lockHolder`、`lockedAt`、`leaseExpireAt`（默认 lease 60s，每 30s 续约）。

### 10.2 事件回流：worker → master

文件位置：`data/instances/<runtime-id>/state/threads/<thread-id>/tasks/<task-id>/events.jsonl`（append-only）

```ts
type ExecutorEvent =
  | ({ schemaVersion: number; eventId: string; kind: "executor_started"; executorId: string; fencingToken: number; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "task_list_changed"; taskListId: string; action: string; beforeActiveTaskId?: string; afterActiveTaskId?: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "tool_call"; toolName: string; argsRef: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "tool_result"; toolName: string; resultRef: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "plan_step_updated"; stepId: string; status: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "subagent_spawned"; subagentId: string; parentStepId: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "subagent_completed"; subagentId: string; summaryRef: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "subagent_timed_out"; subagentId: string; timeoutAt: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "subagent_spawn_rejected"; taskId: string; reason: "budget_exceeded" | "nested_subagent" | "limit_reached"; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "critical_node_hit"; policyId: string; matcherKind: "skill" | "tool" | "external_io" | "filesystem" | "budget_overflow" | "out_of_scope"; taskId: string; planRevisionId: string; action: string; skillName?: string; skillRiskClass?: "low" | "medium" | "high"; skillActionName?: string; toolName?: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "executor_paused"; reason: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "executor_finished"; outcome: "completed" | "failed" | "cancelled"; summaryRef: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "executor_heartbeat"; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "schema_upgrade_warning"; recordRef: string; fromVersion?: number; toVersion: number; reason: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "external_notification_unavailable"; target: NotifyTarget; importance: string; reason: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "channel_job_dead_lettered"; jobId: string; provider: string; bindingId?: string; reason: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "channel_job_dedupe_repair"; dedupeKey: string; reason: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "channel_config_prepared"; changeId: string; provider: string; op: string; actorUserId: string; secretVersion?: number; secretFingerprint?: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "channel_config_committed"; changeId: string; provider: string; op: string; actorUserId: string; secretVersion?: number; secretFingerprint?: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "channel_config_failed"; changeId: string; provider: string; op: string; reason: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "channel_config_secret_redacted"; provider: string; attemptedField: string; actorUserId?: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "channel_config_repair"; changeId?: string; provider?: string; reason: string; outcome: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "task_list_repair"; repairId: string; reason: string; affectedTaskIds: string[]; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "task_retry_scheduled"; taskId: string; attemptCount: number; nextRetryAt: string; failureClass: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "task_retry_exhausted"; taskId: string; attemptCount: number; maxRetries: number; failureClass: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "task_state_transition_blocked"; taskId: string; from: string; attemptedTo: string; reason: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "tool_authorization_denied"; decisionId: string; taskId: string; toolName: string; reason: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "upload_ready"; uploadId: string; taskId?: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "upload_rejected"; uploadId: string; reason: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "task_result_accepted"; taskId: string; guardDecisionId: string; acceptedByUserId: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "task_result_revision_requested"; taskId: string; guardDecisionId: string; requestedByUserId: string; reason: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "context_compaction_committed"; compactionId: string; trigger: string; sourceTranscriptCursor: { fileOffset: number; messageId?: string }; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "context_compaction_repair"; compactionId: string; reason: string; outcome: "failed" | "completed_commit" | "completed_event" | "rolled_back"; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "usage_budget_exceeded"; taskId: string; dimension: "time" | "tokens" | "subagents" | "cost"; projectedValue: number; limitValue: number; ledgerEntryId?: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "usage_budget_adjusted"; taskId: string; ledgerEntryId: string; actorUserId: string; reason: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "usage_ledger_privacy_rejected"; taskId: string; ledgerEntryId: string; rejectedField: "prompt" | "tool_args" | "tool_result" | "secret" | "pii"; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "context_snapshot_pinned"; taskId: string; executorId: string; summarySha: string; memorySha: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "context_snapshot_rejected"; taskId: string; executorId?: string; reason: "sha_mismatch" | "missing_cursor" | "compaction_in_progress"; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "state_enum_unknown"; recordRef: string; domain: "task" | "thread" | "plan_revision" | "control" | "channel_binding"; value: string; outcome: "needs_repair"; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "task_control_change_committed"; changeId: string; taskId: string; signal: "pause" | "resume" | "cancel" | "revise"; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "plan_revision_change_committed"; changeId: string; taskId: string; previousRevisionId: string; newRevisionId: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "high_impact_action_issued"; actionId: string; intent: string; targetType: string; targetId: string; ownerUserId: string; expiresAt: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "high_impact_action_consumed"; actionId: string; consumedByEventId: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "high_impact_action_rejected"; actionId?: string; reason: string; actorUserId?: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "high_impact_action_repaired"; actionId: string; reason: string; outcome: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "policy_change_committed"; changeId: string; policyId: string; op: string; actorUserId: string; at: string })
  | ({ schemaVersion: number; eventId: string; kind: "policy_change_repair"; repairId: string; policyId?: string; changeId?: string; reason: string; outcome: "failed_change" | "completed_commit" | "completed_event" | "blocked_policy"; at: string })
```

ThreadLoop 用 inotify / fs polling / lease watcher 监听新事件，更新 thread state、push 给客户端 / channel。

每条 raw event 进入投影前包进 `EventEnvelope`：

```ts
type EventEnvelope<T> = {
  schemaVersion: number
  eventId: string
  source: "task" | "thread" | "channel" | "context"
  threadId: string
  taskId?: string
  fencingEpoch?: number
  fencingToken?: number
  fileOffset: number
  payload: T
  accepted: boolean
  rejectedReason?: "stale_epoch" | "stale_token" | "schema_invalid"
}
```

reader 先比较 epoch，再比较 token。stale raw event 保留审计但不进入 accepted event cursor index，不推送为客户端状态变化。

### 10.2.1 事件版本兼容

`CURRENT_EVENT_SCHEMA_VERSION = 1`。事件 reader 的处理顺序：

1. 缺少 `schemaVersion` 的事件按 `0` 读取，进入 `upgradeEventV0ToV1()`。
2. `schemaVersion == CURRENT_EVENT_SCHEMA_VERSION` 时直接校验并投影。
3. `schemaVersion == CURRENT_EVENT_SCHEMA_VERSION - 1` 时执行兼容升级，并追加 `schema_upgrade_warning`。
4. `schemaVersion > CURRENT_EVENT_SCHEMA_VERSION` 时停止投影该 task 的后续事件，标记 task 为 `blocked`，等待升级 runtime。
5. 校验失败的事件不删除，记录 `schema_upgrade_warning` 和结构化日志。

事件升级只能补默认字段或重命名字段；不得在 reader 中推断业务状态。

### 10.2.2 Canonical Replay Register

为避免多个模块重复读取原始 jsonl 并产生不一致投影，runtime 启动时先加载 `state/replay/canonical-replay-register.json`：

```ts
type CanonicalReplayEntry = {
  recordType:
    | "transcript"
    | "guard_decision"
    | "executor_event"
    | "task_list"
    | "artifact_record"
    | "upload_record"
    | "usage_ledger"
    | "channel_job"
    | "channel_config_change"
    | "context_compaction"
    | "policy_change"
  sourcePathPattern: string
  projectionOwner: string
  schemaReader: string
  supportedVersions: { current: number; previous?: number }
  startupStep: number
  repairEventKind?: string
  acceptedCursorPolicy: "accepted_event_cursor" | "diagnostic_only" | "derived_state_only"
}

type StartupReplayReport = {
  runtimeId: string
  startedAt: string
  entries: Array<{
    recordType: CanonicalReplayEntry["recordType"]
    scanned: number
    accepted: number
    rejected: number
    repaired: number
    highestSchemaVersion?: number
    highestCursor?: string
  }>
  conflicts: Array<{ recordType: string; reason: string; owners?: string[] }>
}
```

启动校验顺序：

1. 校验登记表包含全部 v1 必做 `recordType`。
2. 按 `recordType` 分组，拒绝任何重复 `projectionOwner`。
3. 校验 `startupStep` 与第 17.2 节扫描顺序一致。
4. 生成只读 replay plan，再执行 schema reader / EventEnvelope / repair。
5. 写 `state/replay/startup-replay-report.json`；如果有 conflict，先写 `startup_replay_conflict` 诊断事件，再阻断 Executor 池。

`StartupReplayReport` 不是业务事实源，只是一次启动的诊断快照；事实仍以 transcript、guard-decisions、events、ledger、policy/config change log 等 append-only 文件为准。

### 10.2.3 baseline-v003 Composite Contracts

baseline-v003 keeps `CanonicalReplayRegister` as the startup spine and adds only the phase-003 candidate material that can be represented across schema, event, metric, recovery and tests.

```ts
type StateEnumRegistry = {
  taskStatus: [
    "draft",
    "confirmed",
    "queued",
    "running",
    "awaiting_critical_node",
    "awaiting_result_acceptance",
    "changing",
    "blocked",
    "failed",
    "cancelled",
    "completed",
    "needs_repair"
  ]
  threadStatus: [
    "idle",
    "chatting",
    "planning",
    "waiting_confirmation",
    "working",
    "awaiting_critical_node",
    "waiting_result_acceptance",
    "blocked",
    "needs_repair"
  ]
  planRevisionStatus: ["draft", "pending_confirmation", "active", "revising", "superseded", "completed"]
  taskControlSignal: ["pause", "resume", "cancel", "revise"]
  channelBindingStatus: ["binding", "bound", "unbinding", "failed", "disabled"]
}

type SseProjectionContract = {
  schemaVersion: number
  projectionId: string
  projectionKind: "values" | "custom" | "diagnostic"
  sourceRecordType: CanonicalReplayEntry["recordType"]
  acceptedEventId?: string
  acceptedCursor?: { fileOffset: number; eventId: string }
  payloadRef?: string
}

type PendingHighImpactAction = {
  id: string
  intent:
    | "confirm_task"
    | "confirm_plan"
    | "cancel_task"
    | "critical_node_approve"
    | "critical_node_reject"
    | "result_accept"
    | "result_revise"
    | "budget_adjust"
  targetType: "task" | "plan" | "policy" | "budget"
  targetId: string
  ownerUserId: string
  nonce: string
  expiresAt: string
  consumedByEventId?: string
}
```

`TaskControlChange`, `PlanRevisionChange`, and `ChannelConfigChange` follow the same repair posture as PolicyChangeLog: prove active write before completing commit; otherwise fail closed. Unknown state enums produce `state_enum_unknown` and project the affected task/thread to `needs_repair`, not `blocked`.

Compression readiness for future batches is a code-review gate: no candidate is promoted unless requirement and design both name its schema/data model, state transition, event, metric, startup/recovery behavior, fixture or acceptance test, and v1 scope boundary.

```ts
type CompressionCandidateDisposition = "ready" | "rewrite_required" | "backlog" | "excluded"

type CompressionReadinessGate =
  | "owner_and_files"
  | "schema_data_model"
  | "state_transition"
  | "event_or_diagnostic"
  | "metric"
  | "recovery_fixture"
  | "acceptance_and_scope"

type CompressionCandidateReadiness = {
  candidateVersion: string
  candidateTopic: string
  disposition: CompressionCandidateDisposition
  passedGates: CompressionReadinessGate[]
  failedGates: CompressionReadinessGate[]
  sourceSections: string[]
  rewriteNotes?: string
  excludedReason?: "contradiction" | "scope_expansion" | "missing_recovery" | "missing_test" | "superseded"
}
```

`phase-summaries/phase-NNN.md` records the candidate disposition table, and `baseline-vNNN/compression.md` records the final keep/rewrite/exclude decision. `ready` candidates may be synthesized directly; `rewrite_required` candidates may only contribute rewritten rules; `backlog` candidates remain hypotheses; `excluded` candidates must be named under excluded ideas. A candidate with any failed gate cannot be copied verbatim into a baseline.

### 10.2.4 Phase-004 Implementation Slice Matrix: Replay And State Registries

phase-004 的第一批实现规划从 replay / state registry 开始。目标是把 baseline-v003 的压缩规则转换为可分派到代码目录和测试 fixture 的切片。

```ts
type ImplementationSlice = {
  id: "replay_register_loader" | "event_cursor_index" | "state_enum_generator" | "state_machine_fixture_pack"
  ownerModule: string
  canonicalFiles: string[]
  schemaArtifacts: string[]
  eventKinds: string[]
  metrics: string[]
  recoveryFixtures: string[]
  acceptanceIds: number[]
}

const replayAndStateSlices: ImplementationSlice[] = [
  {
    id: "replay_register_loader",
    ownerModule: "runtime/replay/register",
    canonicalFiles: ["state/replay/canonical-replay-register.json", "state/replay/startup-replay-report.json"],
    schemaArtifacts: ["CanonicalReplayEntry", "StartupReplayReport"],
    eventKinds: ["startup_replay_conflict"],
    metrics: ["startup_replay_record_total", "startup_replay_conflict_total"],
    recoveryFixtures: ["missing_record_type", "duplicate_projection_owner", "startup_step_mismatch"],
    acceptanceIds: [51, 52, 53, 54, 65]
  },
  {
    id: "event_cursor_index",
    ownerModule: "runtime/replay/event-cursor",
    canonicalFiles: ["tasks/<taskId>/events.jsonl", "state/replay/event-cursor-index.json"],
    schemaArtifacts: ["EventEnvelope", "AcceptedCursor"],
    eventKinds: ["schema_upgrade_warning"],
    metrics: ["startup_replay_record_total"],
    recoveryFixtures: ["stale_epoch", "stale_token", "schema_invalid", "duplicate_raw_event"],
    acceptanceIds: [41, 53, 57, 65]
  },
  {
    id: "state_enum_generator",
    ownerModule: "runtime/schema/state-enums",
    canonicalFiles: ["schema/state-enum-registry.json"],
    schemaArtifacts: ["StateEnumRegistry", "generated TypeScript unions", "generated JSON schema enums", "generated OpenAPI enums", "generated SSE values enums"],
    eventKinds: ["state_enum_unknown"],
    metrics: ["state_enum_unknown_total"],
    recoveryFixtures: ["unknown_task_status", "unknown_thread_status", "unknown_plan_revision_status", "unknown_control_signal", "unknown_binding_status"],
    acceptanceIds: [55, 56, 65]
  },
  {
    id: "state_machine_fixture_pack",
    ownerModule: "runtime/state-machine/fixtures",
    canonicalFiles: ["tests/fixtures/state-machine/*.json", "tests/fixtures/replay/*.json"],
    schemaArtifacts: ["StateTransitionFixtureManifest"],
    eventKinds: ["state_transition_blocked", "state_enum_unknown"],
    metrics: ["startup_replay_record_total", "state_enum_unknown_total"],
    recoveryFixtures: ["result_acceptance_split", "blocked_vs_needs_repair", "unknown_enum_repair"],
    acceptanceIds: [55, 56, 65]
  }
]
```

Build-time checks:

1. `runtime/replay/register` validates every `recordType` from `CanonicalReplayEntry` appears exactly once and maps to one owner module.
2. `runtime/schema/state-enums` generates TypeScript unions, JSON schema enums, OpenAPI enums and SSE enum payloads from one `schema/state-enum-registry.json` input.
3. CI fails if a hand-written enum diverges from generated artifacts.
4. Runtime startup fails closed when the slice matrix lacks any event, metric, recovery fixture or acceptance mapping for an active replay/state domain.

### 10.2.5 baseline-v004 Composite Slice Map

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

Composite rules:

1. `copyPolicy: "direct"` means the candidate is already retained and can be used as the baseline spine.
2. `copyPolicy: "rewritten_only"` means the raw process version is evidence only; the baseline uses the rewritten schema/event/metric/test contract above.
3. Any candidate not represented in `baselineV004CompositeSlices` is excluded unless a later batch creates a new ordinary version with full readiness evidence.
4. Compression-readiness records are documentation process artifacts; they do not create runtime events or runtime metrics.

### 10.3 中断信号：master → worker

文件位置：`data/instances/<runtime-id>/state/threads/<thread-id>/tasks/<task-id>/control.json`（mutable）

```ts
type TaskControl = {
  signal?: "pause" | "resume" | "cancel" | "revise"
  revisionId?: string         // signal=revise 时
  signalAt: string
  signalFencingToken: number
}
```

Executor 在每次 tool call 前后检查 `control.json`，按 graceful 策略响应：

- `pause`：完成当前 tool call → 写 `executor_paused` 事件 → 释放 lock 但保留 lease。
- `cancel`：完成当前 tool call → 写 `executor_finished{outcome: cancelled}` → 释放 lock。
- `revise`：完成当前 tool call → 加载新 revision → 重新进入 loop。
- 强杀（超时回退）：master 在等待 graceful stop 超过 N 秒（默认 60s）后，把 job 标记 `failed_timeout`、强制释放 lock，等下次重排。

---

## 11. Runtime Loop 与工具协议

### 11.1 Runtime Loop

```mermaid
sequenceDiagram
  participant M as Master
  participant E as Executor
  participant FS as Workspace
  participant LLM as Model
  participant Pol as CriticalNodePolicy
  participant T as Tools
  participant TL as ThreadLoop

  M->>E: assign task (job)
  E->>FS: load thread/task/plan/context
  loop until task terminal
    E->>LLM: messages + prompt + tools
    LLM-->>E: assistant message / tool calls
    E->>Pol: evaluate policies for skill selection/action or tool call
    alt require_approval hit
      E->>FS: write critical_node_hit event
      E-->>TL: pause until control.json signal
    else block hit
      E->>FS: write critical_node_hit event, skip
    else log_only or no hit
      E->>T: validate + authorize + execute tools
      T-->>E: tool results
    end
    E->>FS: append events.jsonl / update plan
    E-->>TL: stream custom events via events.jsonl
  end
  E-->>M: task result
```

核心约束：

- skill 选择、skill action 与工具调用必须经过 schema 校验 + guardrail + CriticalNodePolicy 评估。
- 并发工具按安全性分批（read-only / concurrencySafe 可并发；写操作、破坏性操作串行）。
- 所有状态变化写入事件。
- 需要用户输入时中断，不继续猜测。
- subagent 结果回流到主 task 的 plan step。

### 11.1.1 Usage Ledger 与预算门禁

Executor 在每次可能消耗预算的动作前后更新 usage ledger：

```text
beforeBudgetedAction(task, nextActionEstimate):
  usage = project usage-ledger.jsonl
  projected = usage + nextActionEstimate
  overflow = first dimension where projected > effectiveBudget
  if no overflow: return allow

  append usage_budget_exceeded event
  decision = evaluatePolicies({ kind: "budget_overflow", dim: overflow.dimension }, task context)
  if decision.action == "require_approval":
    task.status = awaiting_critical_node
    append critical_node_hit(matcherKind="budget_overflow")
    return pause
  task.status = blocked
  append task_state_transition_blocked(reason="budget_overflow")
  return block
```

LLM / tool / subagent 完成后分别追加 `UsageLedgerEntry(kind="llm_call" | "tool_call" | "subagent_call")`。owner 手动追加预算只写 `kind="budget_adjustment"`，不修改历史用量。预算超限后，除 owner budget adjustment、cancel、critical node approval 外，不得继续发起新 LLM / tool / subagent action。

### 11.2 Tool 协议

每个工具应声明：

- `name` / `description` / `inputSchema` / `outputSchema`。
- `readOnly` / `destructive` / `concurrencySafe` / `requiresApproval`。
- `permissionCheck()` / `call()` / `resultMapper()`。

默认策略：

- 默认不可并发。
- 默认非只读。
- 默认需要经过 guardrail。
- 内置工具优先级高于外部 MCP 工具。
- 文件写入、覆盖、删除类工具必须在 `permissionCheck()` 中写 ToolAuthorizationDecision；deterministic deny 不再进入 CriticalNodePolicy，而是直接写 `tool_authorization_denied`。

### 11.3 第一版内置工具

- 文件：`read_file` / `write_file` / `list_dir` / `str_replace`。
- 命令：`bash`（默认启用，工作目录 = `tasks/<task-id>/user-data/workspace/`）。
- 产物：`present_files`（仅 outputs/ 目录可展示）。
- 交互：`ask_clarification`、`confirm_task`、`confirm_plan`、`confirm_critical_node`。
- 任务：`update_task`、`update_plan`。
- subagent：`task`。
- 通知：`notify_bound_channel`（必须传 target）。
- 检索：`tool_search`（可选）。

---

## 12. Skills 设计

Skill 是能力包，不是单个工具。

```text
skills/<category>/<skill-name>/
  SKILL.md
  references/
  scripts/
  assets/
```

Skill metadata 应包含：`name` / `description` / `when_to_use` / `allowed_tools` / `agent` 或 `persona` / `workflow` / `output_contract`。

加载策略：

- v1 默认全量加载 `skills/public/` 与 `skills/custom/`。
- 加载时只过 schema 校验（`SKILL.md` frontmatter）。
- 渐进加载：默认只注入 skill 列表与描述；命中后再读取 `SKILL.md`；`SKILL.md` 引用的资源按需读取。
- subagent 可以有自己的 skill allowlist。
- 不做 trust list / 沙箱执行（v1 选择简单方案，可通过 CriticalNodePolicy `kind: skill, riskClass: high` 或精确 `skillName` 后续约束）。

---

## 13. Message Guard 设计

### 13.1 两阶段判断

**阶段 1：确定性规则短路**（控成本 + 防群聊噪声）

| 来源 | 规则 |
|---|---|
| 已绑群消息 | 默认 `irrelevant`，`ruleHits=["bound_group_without_mention"]`，不调 LLM；进入阶段 2 仅当：`@bot`、回复 bot 出站消息、slash 命令、当前 thread `waiting_confirmation` 且发送者为 task ownerUser |
| 未绑群消息 | `irrelevant`，`ruleHits=["unbound_group"]`，除 Guardian 创建 / 绑定命令外不调 LLM |
| 飞书私聊 | 默认进入阶段 2；slash 命令先走 fallback command parser |
| 客户端 | 默认进入阶段 2；slash 命令先走 fallback command parser |

**阶段 2：LLM 结构化分类**

输出（结构化 JSON，温度 0）：

- `intent` ∈ {`chat`, `new_task`, `task_update`, `plan_update`, `confirm_task`, `confirm_plan`, `progress_query`, `cancel_task`, `irrelevant`}。
- `targetTaskId` / `targetPlanId`（可选）。
- `requiresUserConfirmation` / `confidence` / `reason`。

高影响意图阈值：

```ts
const GUARD_THRESHOLDS = {
  new_task: 0.70,
  task_update: 0.75,
  plan_update: 0.75,
  confirm_task: 0.90,
  confirm_plan: 0.90,
  cancel_task: 0.90,
  progress_query: 0.60,
}
```

当 `confirm_task`、`confirm_plan`、`cancel_task` 低于阈值，或缺少目标 id / nonce / owner 匹配时，ThreadLoop 不改变 task / plan 状态，而是写 `GuardDecision{intent:"chat", needsClarification:true}` 并提示显式命令。

### 13.2 输出 GuardDecision

每条进入系统的消息都产生一条 `GuardDecision`，含 `shortCircuited` 与 `ruleHits`，写入 `guard-decisions.jsonl`。

Rule id 必须稳定，便于 eval 与审计：

| Rule id | 触发条件 | 输出 |
|---|---|---|
| `bound_group_without_mention` | 已绑定群消息未提及 bot、未回复 bot、非 slash | `irrelevant` |
| `unbound_group` | 未绑定群普通消息 | `irrelevant` |
| `slash_confirm` | `/confirm ...` 格式合法 | `confirm_task` 或 `confirm_plan` |
| `slash_cancel` | `/cancel task ...` 格式合法 | `cancel_task` |
| `slash_status` | `/status` | `progress_query` |
| `owner_pending_confirmation` | owner 在 waiting_confirmation 下回复 | 进入 LLM 阶段 |
| `non_owner_confirmation` | 非 owner 尝试确认 | `chat` 或 `irrelevant`，`needsClarification=false` |

### 13.3 LLM 不可用 Fallback

- 退化为只走规则；能识别为 `confirm_task` / `confirm_plan` / `cancel_task` 这类显式信号的就走，否则全部标 `chat` 入 transcript。
- 系统状态广播 `guard_degraded` 事件，客户端提示用户改用显式 `/confirm` `/cancel` 命令。

Fallback command parser 只接受精确命令，不做自然语言推断：

```ts
type FallbackCommand =
  | { kind: "confirm_task"; taskId: string; nonce: string }
  | { kind: "confirm_plan"; planId: string; nonce: string }
  | { kind: "cancel_task"; taskId: string }
  | { kind: "status" }
  | { kind: "approve_critical"; approvalId: string }
  | { kind: "reject_critical"; approvalId: string }
```

解析成功后仍需执行身份和状态机校验；解析成功不等于业务状态变更成功。

### 13.4 与 Guardrail 的区别

- Message Guard 管消息入口与上下文边界。
- Guardrail（Tool Authorization）管工具调用与执行安全。
- CriticalNodePolicy 管业务级关键节点拦截。

三层不能合并。

### 13.5 群聊确认权

- `Task.confirmedByUserId` 必须等于 `Task.ownerUserId`。
- 群里其他人的"确认"信号被守卫识别为 `chat` / `irrelevant`，不进入确认门禁。

---

## 14. Channel 子系统与飞书 Provider

飞书能力落在通用 Channel 子系统中。runtime 只能通过通用工具触发通知，不直接依赖 Feishu SDK。

### 14.1 组件边界

```ts
type ChannelProvider = {
  type: string
  normalizeInbound(raw: unknown): InboundMessage | null
  verifyWebhook?(request: WebhookRequest, config: ChannelConfig): boolean
  startLongConnection?(config: ChannelConfig, ingress: ChannelIngress): Promise<void>
  createConversation?(input: CreateConversationInput): Promise<CreateConversationResult>
  deleteConversation?(input: DeleteConversationInput): Promise<void>
  sendMessage(input: SendChannelMessageInput): Promise<SendChannelMessageResult>
}
```

核心组件：

- `ChannelRegistry`：注册 `feishu` 等 provider，按 type 路由能力。
- `ChannelConfigStore`：保存配置和 Secret 引用，读取时返回脱敏视图。
- `ChannelBindingRepository`：保存 thread 与外部会话绑定，维护 active / history。
- `ExternalConversationClaim`：保证同一外部 chat / topic 不被多个 thread 同时绑定。
- `ChannelIngress`：统一处理入站消息的幂等、归一化、绑定查找和守卫转发。
- `ChannelOutboundJobRunner`：异步执行创建会话、删除会话、发送消息。
- `ChannelNotifierTool`：暴露给 runtime 的 `notify_bound_channel`，必须传 `target`。
- `Guardian`：处理 bot 私聊、未绑定群、控制命令和 thread 创建入口。

### 14.2 入站流程

```mermaid
sequenceDiagram
  participant F as Feishu
  participant P as FeishuProvider
  participant I as ChannelIngress
  participant G as MessageGuard
  participant TL as ThreadLoop
  participant J as ChannelJob

  F->>P: webhook 或长连接事件
  P->>P: verify + normalize
  P->>I: InboundMessage
  I->>I: event/message 幂等
  I->>I: 查找 binding / outbound message index
  I->>G: source + thread/binding context
  G->>TL: 写 transcript / 创建 draft / 路由 guardian
  TL->>TL: 需要执行时进入 task/plan 流程
  TL->>J: enqueue outbound reply if needed
```

已绑定群额外规则：

- 没有 `@bot` 且不是回复 bot 出站消息时，默认跳过。
- 明确触达 bot 时把消息追加到绑定 thread，并以 `sourceType=feishu_group` 执行。
- 出站消息成功后必须记录 provider message id，避免回复回环。

未绑定入口规则：

- bot 私聊进入 Guardian，可创建或查询 thread，但不能绕过 task/plan 确认。
- 未绑定群进入 Guardian，只提示绑定或创建流程，不直接创建业务 thread。

### 14.3 出站流程

```mermaid
sequenceDiagram
  participant E as Executor
  participant Tool as notify_bound_channel
  participant B as BindingService
  participant Q as ChannelJobQueue
  participant P as Provider
  participant Store as ChannelStore

  E->>Tool: message + reason + importance + target
  Tool->>B: ensure binding for target
  B-->>Tool: bound / binding_in_progress / unavailable
  Tool->>Q: enqueue send_message (per binding)
  Q->>P: provider.sendMessage
  P-->>Q: externalMessageId
  Q->>Store: persist outbound message index
```

`notify_bound_channel` 返回值（保持通用）：

- `binding_unavailable`：provider 未配置或已禁用。
- `binding_in_progress`：正在创建或绑定外部会话。
- `binding_failed`：绑定失败，可重试或人工处理。
- `sent` / `enqueued`：已进入出站队列或发送完成。

`target` 取值：

- `target: 'all'`（默认）— 通知所有 `enabled=true,status=bound,notifyDefault=true` 的 binding。
- `target: { provider: 'feishu' }` — 仅通知该 provider 的所有 binding。
- `target: { bindingId: '...' }` — 精确指定。

#### 14.3.1 多绑定目标解析

`ChannelNotifierTool` 先解析目标，再为每个候选 binding 产生 `NotifyBindingResult`：

| 条件 | `target="all"` | `target={provider}` | `target={bindingId}` |
|---|---|---|---|
| provider config disabled/missing | 跳过该 provider，decision=`binding_unavailable` | 返回 `binding_unavailable` | 返回 `binding_unavailable` |
| binding.enabled=false | decision=`skipped_disabled` | decision=`skipped_disabled` | decision=`skipped_disabled` |
| binding.notifyDefault=false | decision=`skipped_notify_default` | 允许发送 | 允许发送 |
| binding.status=`binding` | decision=`binding_in_progress` | decision=`binding_in_progress` | decision=`binding_in_progress` |
| binding.status=`failed` | decision=`binding_failed` | decision=`binding_failed` | decision=`binding_failed` |
| binding.status=`bound` | enqueue `send_message` | enqueue `send_message` | enqueue `send_message` |

目标解析伪码：

```ts
function resolveNotifyTargets(thread: Thread, target: NotifyTarget): ChannelBinding[] {
  if (target === "all") return bindings
  if ("provider" in target) return bindings.filter(b => b.provider === target.provider)
  return bindings.filter(b => b.id === target.bindingId)
}
```

`resolveNotifyTargets` 只决定需要解释的 binding 范围；每个 binding 仍必须检查 provider 配置、`enabled`、`notifyDefault` 和 binding status。被跳过的 binding 也要进入 `NotifyResult.results`，便于用户理解为什么某些群没收到消息。

高重要性通知的额外规则：

- `importance="high"` 且 `results` 中没有 `sent` / `enqueued` 时，写 `external_notification_unavailable` 事件。
- 如果通知原因是关键节点、任务失败或人工介入请求，ThreadLoop 同步把 task 标为 `blocked`，避免系统误以为已经通知到人。

### 14.4 飞书 Provider 第一版

- 配置字段：`enabled`、`botAppId`、`botAppSecret`、`botSigningSecret`、`botName`、`operatorOpenId`。
- 配置读取：返回 `enabled`、`botAppId`、`botName`、`operatorOpenId`、`hasBotAppSecret`、`hasBotSigningSecret`（不回显 Secret 明文）。
- webhook：校验 `x-lark-request-timestamp` / `x-lark-request-nonce` / `x-lark-signature`，支持 URL verification。
- 长连接：使用飞书 WS client 作为可选 ingress adapter；与 webhook 同 provider 不同 ingress。
- 消息归一化：第一版仅支持 `im.message.receive_v1` 文本消息，提取 `chatId` / `chatType` / `messageId` / `mentionsBot` / `replyToMessageId` / 纯文本。
- 出站：创建群、删除群、发送文本。
- 绑定状态：`binding` / `bound` / `unbinding` / `failed` / `disabled`。
- `operatorOpenId` 映射到 `User.id`（通过 `User.channelIdentities.feishu.openId`）。

### 14.5 飞书产品要求

- 客户端可开启 / 关闭飞书能力，关闭后 webhook 与长连接不应继续处理业务消息。
- 可从 thread 创建或绑定远程群聊。
- 可在执行重要阶段主动同步到绑定群，但不刷 token / 日志。
- 群聊中的自然讨论默认不进入任务上下文。
- 群聊新需求仍走 task/plan 草稿与用户确认。
- runtime 通知外部渠道只能通过 `notify_bound_channel`。
- 客户端应能看到 thread 的 channel 绑定状态。

---

## 15. CriticalNodePolicy 机制

### 15.1 评估时机

Executor 在 skill selection、skill action dispatch、tool dispatch 前调用 `evaluatePolicies(subject, context)`：

1. 加载 policies 按优先级合并（global → user → thread → skill，后者覆盖前者）。
2. 命中条件：matcher 匹配本次 subject 的属性；`kind="skill"` 只消费 `SkillPolicyContext`，`kind="tool"` 只消费 tool call。
3. 命中后按 action 执行：
   - `require_approval` → 写 `critical_node_hit` 事件 → `task.status = awaiting_critical_node` → 中止本次 skill action 或 tool call → 等 `control.json signal=resume / cancel`。
   - `block` → 写事件、跳过本次 skill action 或 tool call、继续 loop。
   - `log_only` → 写事件、继续 skill action 或 tool call。

`critical_node_hit` 对 skill matcher 的事件载荷必须包含 `matcherKind="skill"`、`skillName`、`skillRiskClass`、可选 `skillActionName`、`policyId`、`taskId`、`planRevisionId` 与 `action`。`matcherKind="budget_overflow"` 时必须包含 overflow dimension、projectedValue、limitValue 和触发的 `usage_budget_exceeded.eventId`。如果 high-risk skill 在选择阶段被 `require_approval` 拦截，Executor 不读取 `SKILL.md` 引用的额外资源、不执行 action、不创建下游 tool call。用户审批通过后，Executor 重新加载当前 registry 条目并重新评估 action 级 policy，防止审批期间 policy 或 skill metadata 发生变化。

### 15.2 配置生效

- `data/instances/<runtime-id>/state/critical-node-policies/<policy-id>.json` 是单文件配置。
- 客户端通过 `/api/critical-node-policies` 增删改，但服务端必须走 PolicyChangeLog 发布事务；不得直接覆盖 active policy 文件。
- Executor 在每次评估前重读（或文件 mtime 缓存），无需重启服务。

### 15.3 v1 默认值

- 空数组：v1 不强制任何关键节点拦截。
- 用户跑起来后按需新增。

---

## 16. 客户端流式协议

- **主通道**：SSE，路径 `/api/threads/{id}/events?cursor=<lastEventId>`。
- **备用通道**：WebSocket（v2 再上）。
- **事件源**：直接读 accepted event cursor index；索引由 `tasks/<task-id>/events.jsonl`、`context/compactions/events.jsonl`、channel/config/policy audit events 与 thread 级广播事件投影重建。
- **断线续传**：客户端发起请求时带 `cursor=<lastEventId>`；服务端从 accepted cursor index 中该 id 之后回放。raw fileOffset 只作重建索引输入，不直接作为客户端权威 cursor。
- **事件分类**：
  - `messages`：对话 token 流。
  - `values`：thread / task / plan 状态快照。
  - `custom`：业务事件（task_started / plan_revised / guard_decision / critical_node_hit / context_compaction_committed / usage_budget_exceeded / guard_degraded ...）。

---

## 17. 故障恢复

### 17.1 .lock 与 fencing token

- v1 hybrid 模式：进程启动时获取 `.lock`（`flock` 或类似机制），读取或写入 `.runtime-info.json` 中的 `fencingTokenSeed`，每次派 job 时 `++fencingToken`。
- 进程崩溃后：`.lock` 自然释放；下一个进程启动检测 `.runtime-info.json` 的 `lastSeenAt`，超过 lease（默认 30s）则视为前任已死，递增 `fencingTokenSeed` 起新一轮。
- 多机模式：`.lock` 由共享存储（NFS lock / Redis lock / etcd lease）实现；fencing token 防止 stale worker 写入。

### 17.2 重启扫描

```
on bot-runtime startup:
  1. 锁定 .lock，加载 .runtime-info.json
  2. 加载 CanonicalReplayRegister，确认所有 v1 recordType 只有一个 projectionOwner
  3. 初始化 schema readers，确认支持版本范围：当前版本与最近一个旧版本
  4. 按 replay plan 扫 events.jsonl / guard-decisions.jsonl / task-list.json / artifact / upload / usage ledger records，执行只读 schema 校验与兼容升级投影
  5. 重建 accepted event cursor index，拒绝 stale epoch/token 事件进入状态投影
  6. 执行 TaskList 修复：比较 task-list.json、tasks/<task-id>/task.json、task_list_changed 事件投影
  7. 扫 usage-ledger.jsonl，重建 TaskUsageProjection 并校验是否存在未处理 budget overflow
  8. 扫 jobs/locked/，对每个 job：
        - 若 leaseExpireAt 已过 → 标 failed_timeout 移到 failed/，task.status 回 confirmed
        - 否则保留（worker 还在跑）
  9. 扫 channel-job-dedupe/ 与 failed bindings，修复 broken pointer 并按 verifyConversation 执行 reset
  10. 扫 channel-config-changes/，补 commit 或标 failed，保证 Secret 不回显
  11. 扫 webhooks/<channel-type>/，超过 N 天的 dedupe 记录清理
  12. 扫 chat-claims/，对每条对应的 binding 校验 thread/task 是否存在；不存在 → 标 orphan
  13. 扫 tasks/，对 status=running 但无活跃 lease 的 task → 标 blocked
  14. 扫 threads/*/context/compactions/，按 ContextCompaction 恢复矩阵修复或回滚异常摘要
  15. 扫 critical-node-policies/ 与 policy-changes/，按 PolicyChangeLog 恢复矩阵修复或阻断异常 policy
  16. 写 startup-replay-report.json；若无 replay conflict，启动 ThreadLoop / Executor 池（按 role）
```

schema 校验发现未知高版本确认 / 取消 / 外发事件时，ThreadLoop 不执行对应状态投影，避免旧 runtime 误处理新语义。

#### 17.2.0 Composite 修复原则

- 修复不得调用 LLM 或重新生成业务内容，只能根据 append-only 记录、sha、cursor 和备份文件完成 commit / failed / rollback。
- usage ledger 重复 `sourceEventId` 只在投影时忽略，不改写历史行；非 owner budget adjustment 被忽略并写结构化日志。
- context compaction 修复覆盖 prepared 无草稿、prepared 未替换、已替换未 committed、committed 缺事件、新摘要校验失败五类 fixture。
- channel config、PolicyChangeLog、artifact publish、context compaction 都采用"已证明 active 写入则补 committed，否则标 failed 或阻断"的保守策略。

#### 17.2.1 TaskList 修复算法

```text
repairTaskList(thread):
  diskList = read task-list.json or empty list
  taskFiles = read tasks/*/task.json
  eventProjection = project task_list_changed events by eventId order
  confirmed = taskFiles where status != draft and confirmedByUserId exists

  candidateOrder =
    if eventProjection has every confirmed task then eventProjection.order
    else sort confirmed by confirmedAt, then createdAt, then taskId

  remove ids not in taskFiles
  remove draft task ids
  dedupe preserving first occurrence
  activeTaskId =
    diskList.activeTaskId if it exists, is non-terminal, and appears in candidateOrder
    else first task with status in {confirmed, queued, running, blocked, awaiting_critical_node, awaiting_result_acceptance}
    else undefined

  if candidate differs from diskList:
    write repaired task-list.json atomically
    append TaskListRepair to _diagnostics/task-list-repairs.jsonl
    append task_list_repair event to the affected thread event stream
```

修复原则：

- append-only 事件优先于可变 `task-list.json`；事件不足时使用 task 文件的 `confirmedAt`。
- 修复只改变 TaskList 投影，不改写 `task.json` 的业务状态。
- `completed` / `failed` / `cancelled` 保留在 `taskIds` 中，但不能成为 `activeTaskId`。
- 如果发现同一个 taskId 指向多个不同 task 文件，标记 thread `blocked`，不自动合并。

#### 17.2.2 PolicyChangeLog 修复算法

```text
repairPolicyChanges(instance):
  activePolicies = read critical-node-policies/*.json by policyId
  prepared = read policy-changes/prepared/*.json by changeId
  committed = read policy-changes/committed.jsonl by changeId

  for prepared change not in committed:
    active = activePolicies[change.policyId]
    if active.lastChangeId != change.changeId:
      append failed.jsonl with publishState="failed"
      append policy_change_repair(reason="prepared_without_active", outcome="failed_change")
      continue
    append committed.jsonl with publishState="committed"
    append policy_change_repair(reason="active_without_commit", outcome="completed_commit")

  for committed change without policy_change_committed event:
    append policy_change_committed event
    append policy_change_repair(reason="missing_commit_event", outcome="completed_event")

  for active policy with lifecycleState="deleted" and enabled=true:
    atomically set enabled=false, repairState="ok"
    append policy_change_repair(reason="deleted_policy_enabled", outcome="blocked_policy")

  for active policy whose lastChangeId is absent from committed:
    atomically set repairState="pending_policy_repair"
    append policy_change_repair(reason="unknown_active_change", outcome="blocked_policy")
```

修复矩阵允许补齐已生效但未提交的 commit，因为 active 文件已经带 `lastChangeId`；除此之外，修复只允许让 policy 更保守：禁用、阻断或标记 failed。不得在没有 active.lastChangeId 证据时自动启用或放宽任何 policy。

### 17.3 in-flight tool call

- Executor 在每次 tool call 前后写 events.jsonl（call、result）。
- 崩溃后下一任 Executor 加载 events.jsonl：
  - 最后一条是 `tool_call` 但没有匹配 `tool_result` → 视为 in-flight。按 tool 的幂等性策略处理：
    - 只读工具：直接重做。
    - 写工具：检查目标文件是否已修改（哈希对比 / 状态读取），有变化则跳过、无变化则重做。
    - 不可幂等（如对外发消息）：标 `task.status=blocked`，等用户介入。

### 17.4 双重确认幂等

- confirmation 携带 nonce + 状态机检查；已 confirmed 状态忽略二次 confirm。
- 同一 webhook event id 重复投递时，inbound 幂等保证只产生一次 `GuardDecision`。

### 17.5 失败任务有界重试

```text
maybeRetryFailedTask(task, now):
  if task.status != "failed": return no-op
  if task.retry.failureClass != "transient_error":
    emit task_state_transition_blocked(reason="non_retryable_failure")
    return blocked
  if task.retry.attemptCount >= task.retry.maxRetries:
    emit task_retry_exhausted
    return blocked
  if now < task.retry.nextRetryAt:
    return wait
  task.retry.attemptCount += 1
  task.retry.nextRetryAt = now + backoff(attemptCount)
  task.status = "queued"
  emit task_retry_scheduled
```

失败分类：

| failureClass | 示例 | 自动重试 |
|---|---|---|
| `transient_error` | lease 过期、worker 崩溃、临时网络错误 | 是 |
| `assertion_error` | 确认门禁不满足、schema 校验失败 | 否 |
| `permission_error` | 工具权限被拒、CriticalNodePolicy block | 否 |
| `user_cancelled` | 用户取消或拒绝关键节点 | 否 |

默认退避：第 1 次 30s，第 2 次 120s，第 3 次及以后 300s。v1 默认 `maxRetries=2`，所以最多自动重试两次。

---

## 18. 安全与沙箱

### 18.1 bash 工具

- 默认启用，工作目录 = `tasks/<task-id>/user-data/workspace/`。
- 不限命令白名单（用户授权高自治）。
- 通过环境变量 + `chdir` 限制；不上 docker / firejail（v1 选择简单方案）。
- 写入限制：默认只能写 `tasks/<task-id>/user-data/workspace/` 与 `outputs/`；试图写 `tasks/` 之外的路径时由文件系统包装层拒绝（不靠 OS 权限）。
- 后续要做沙箱：增加 CriticalNodePolicy `kind: tool, toolName: bash, action: require_approval` 即可。

### 18.2 Skill 加载

- 默认全量加载 `skills/public/` 与 `skills/custom/`。
- 加载时只过 schema 校验。
- 不做 trust list / 沙箱执行；Skill 可读取 `references/` 下任意文件。
- 后续要做 trust：增加 CriticalNodePolicy `kind: skill, riskClass: high, action: require_approval` 或精确 `skillName` policy 即可；裸 `kind: skill` 非法。

### 18.3 MCP

- 默认可启用，配置写在 `instances/<runtime-id>/state/mcp/<mcp-id>.json`。
- 启动时按配置 spawn / connect。
- 权限继承本地进程，不做 sandbox。

### 18.4 Secret 与 PII 脱敏

- transcript / events.jsonl 写入前过 `sanitize()` 函数：
  - 检测 Lark token / Slack token / API key / email / phone 模式 → 替换为 `<redacted:secret>` / `<redacted:pii>`。
  - 不影响内存中的 LLM 上下文（LLM 需要原文工作）。
- HTTP 日志 / 控制台日志默认脱敏。

### 18.5 外发回环防护

- 出站消息成功后必须记录 provider `message id`。
- inbound 时若 `replyToMessageId` 命中本系统出站记录，标记为 `replyToBot`，配合规则短路避免回环。

---

## 19. 观测与审计

- **日志**：结构化 JSON 日志，字段 `runtimeId / role / threadId / taskId / executorId / fencingToken / eventKind / durationMs / ...`。
- **Trace**：OpenTelemetry，跨 master / worker 的 trace 通过 `traceparent` 透传到 `jobs/<job-id>.json`。
- **指标**：
  - `task_created_total` / `task_confirmed_total` / `task_completed_total` / `task_failed_total`。
  - `executor_active_count`（gauge）。
  - `guard_short_circuit_ratio`（counter / counter）。
- `critical_node_hit_total`（labeled by policy）。
- `critical_node_policy_match_total`（labeled by matcherKind, action）。
- `policy_change_total`（labeled by op, publishState）。
- `policy_change_repair_total`（labeled by reason, outcome）。
- `tool_call_duration_ms`（histogram, labeled by tool）。
- `schema_upgrade_warning_total`（labeled by recordType, fromVersion, reason）。
- `channel_notify_result_total`（labeled by provider, decision, importance）。
- `external_notification_unavailable_total`（labeled by importance, reason）。
- `task_list_repair_total`（labeled by reason, strategy）。
- `task_retry_total`（labeled by failureClass, outcome）。
- `task_retry_exhausted_total`（labeled by failureClass）。
- `channel_job_dead_letter_total`（labeled by provider, reason）。
- `channel_job_dedupe_repair_total`（labeled by reason）。
- `channel_config_change_total`（labeled by provider, op, outcome）。
- `channel_config_secret_read_blocked_total`（labeled by provider）。
- `channel_config_repair_total`（labeled by reason, outcome）。
- `subagent_spawn_rejected_total`（labeled by reason）。
- `tool_authorization_denied_total`（labeled by toolName, reason）。
- `upload_ready_total` / `upload_rejected_total`（labeled by mediaType, reason）。
- `task_result_accepted_total` / `task_result_revision_requested_total`。
- `context_compaction_total`（labeled by trigger, outcome）。
- `context_compaction_repair_total`（labeled by reason, outcome）。
- `usage_tokens_total`（counter, labeled by provider, model）。
- `usage_cost_usd_total`（counter, labeled by provider, model）。
- `usage_budget_exceeded_total`（labeled by dimension, action）。
- `usage_budget_adjusted_total`（labeled by actorType）。
- `usage_ledger_repair_total`（labeled by reason, outcome）。
- `usage_ledger_privacy_rejected_total`（labeled by rejectedField）。
- `context_snapshot_pin_total`（labeled by outcome）。
- `startup_replay_conflict_total`（labeled by recordType, reason）。
- `startup_replay_record_total`（labeled by recordType, outcome=scanned|accepted|rejected|repaired）。
- `state_enum_unknown_total`（labeled by domain, value）。
- `task_control_change_total`（labeled by signal, outcome）。
- `plan_revision_change_repair_total`（labeled by reason, outcome）。
- `high_impact_action_issue_total`（labeled by intent）。
- `high_impact_action_reject_total`（labeled by reason）。
- `high_impact_action_repair_total`（labeled by reason, outcome）。
- **审计文件**：`guard-decisions.jsonl` + `events.jsonl` + `task.json` 的版本历史共同构成审计依据。

---

## 20. 测试与评测策略

### 20.1 单元 / 集成

- 数据模型 schema validation：100% 覆盖。
- 文件系统状态库 read / write / index：覆盖正常 + 并发 + 部分写入。
- TaskList 修复测试：构造缺 task、多 task、重复 id、dangling active、顺序错乱、draft 混入六类 fixture；断言修复后的 task-list.json、`task_list_repair` 事件、`task_list_repair_total` 指标一致。
- 失败重试测试：覆盖 transient 未达上限、transient 已达上限、assertion_error、permission_error、completed/cancelled 吸收态、`nextRetryAt` 未到期六类 fixture。
- CriticalNodePolicy skill matcher 测试：覆盖按 `riskClass=high` 拦截、按 `skillName` 拦截、按 `skillName+actionName` 拦截、缺少 `risk_class` 的 skill 不进入 registry、skill 与 tool policy 同时命中时审计记录可区分五类 fixture。
- PolicyChangeLog 测试：覆盖 create/update/enable/disable/soft_delete 五类动作，断言 prepared、active.lastChangeId、committed.jsonl、`policy_change_committed` 事件一致。
- PolicyChangeLog 修复测试：覆盖 prepared 无 active、active 无 committed、committed 无事件、deleted policy 仍 enabled、unknown active lastChangeId 五类 fixture，断言异常 policy 不参与 `evaluatePolicies`。
- ChannelJob 测试：覆盖 send_message dedupe、dead-letter、failed binding reset、broken pointer repair 和高重要性通知失败。
- EventEnvelope / SSE 测试：覆盖 stale epoch、stale token、accepted cursor replay、cursor reset 和 raw event 保留审计。
- ChannelConfigChange 测试：覆盖 create/update/enable/disable/rotate_secret、Secret 不回显、prepared/active/committed 修复。
- Subagent 测试：覆盖预算超限 spawn reject、timeout、禁止嵌套、summary-only result、`subagent-results/` 唯一路径。
- ToolAuthorizationDecision 测试：覆盖 workspace 内写入、越界写入、只读违规、deny 不进入 retry。
- UploadRecord 测试：覆盖 quarantine、ready、rejected、cleaned、artifact panel 隔离。
- Result acceptance 测试：覆盖 executor completed 后等待、owner accept、non-owner reject、revision requested、timeout no-auto-complete、TaskList repair 保留 active。
- ContextCompaction 测试：覆盖 token_window、transcript_count、task_completed、manual 四类触发及五类恢复 fixture。
- UsageLedger 测试：覆盖 LLM token、tool cost、subagent count、manual adjustment、重启投影、预算超限和隐私字段拒绝。
- Usage/context slice 测试：覆盖重复 `sourceEventId` 幂等、含 prompt/tool args/tool result/secret/PII 的 ledger entry 投影拒绝、运行中 compaction 不改变 pinned snapshot、sha mismatch 阻断启动。
- CanonicalReplayRegister 测试：覆盖缺登记项、重复 projection owner、startupStep 顺序不一致、schema 高版本阻断、stale token 不推进 cursor、TaskList 派生文件与 append-only 投影冲突、usage ledger 重复 sourceEventId。
- StateEnumRegistry 测试：覆盖 task/thread/result-acceptance 状态分离、unknown enum → needs_repair、executor_finished 不直达 completed、schema/OpenAPI/SSE values 枚举一致性。
- ImplementationSlice matrix 测试：覆盖 replay/state 四个切片的 owner module、canonical file、schema artifact、event、metric、fixture 和 acceptance 映射；缺任一映射时构建失败。
- Compression readiness 测试：覆盖 `ready`、`rewrite_required`、`backlog`、`excluded` 四类候选；断言缺 owner/schema/event/metric/recovery/test/scope 任一 gate 时不得进入 baseline 原文。
- baseline-v004 composite slice 测试：覆盖 `copyPolicy=direct` 与 `copyPolicy=rewritten_only`；断言 rewrite-only candidate 只能使用 `BaselineV004CompositeSlice` 中列出的 schema/event/metric/fixture，不得复制 raw rejected wording。
- SSE projection 测试：覆盖 accepted cursor、stale event audit-only、duplicate raw event、schema invalid diagnostic-only、cursor reset。
- TaskControlChange / PlanRevisionChange 测试：覆盖 prepared 未生效、active 未 ack、stale fencing token、archive manifest 缺失、ChangeRecord 缺失。
- HighImpactAction nonce 测试：覆盖 owner mismatch、target mismatch、expired nonce、double consume 和 natural-language-only false positive。
- ChannelProvider 接口：每个 provider 必须有正常 + 错误 + 幂等 + 限流测试。
- 状态机：每条转移路径必须有测试。

### 20.2 端到端（E2E）

- 用 mock 飞书 webhook 触发完整 inbound → guard → confirm → execute → outbound 流。
- runtime 重启恢复测试：注入"杀进程"后启动新进程，断言 task 继续。

### 20.3 Agent eval（必须）

三条关键路径强制覆盖：

1. **MessageGuard eval**：固定 200 条消息样本（含模糊确认、无关闲聊、变更请求、查询进度等），LLM 输出与人工标注的 intent 一致率 ≥ 90%。
2. **TaskConfirmation eval**：模拟 50 条候选 task draft，验证 owner 用户的"确认 / 拒绝 / 修改"信号能正确驱动状态机。
3. **PlanRevision eval**：模拟 30 个变更场景（小修、大改、推倒重来），验证 plan revision 生成合理、旧 artifact 正确归档。

eval 用 deer-flow 的 evals 模式参考；结果落 `tests/evals/results/<date>/`。

MessageGuard eval 额外要求：

- 样本文件使用 JSONL，每行包含 `source`、`threadState`、`fromUserRole`、`text`、`expectedIntent`、`expectedRuleHits`、`expectedDecisionSource`。
- `confirm_task`、`confirm_plan`、`cancel_task` false positive = 0；宁可澄清，不可误确认或误取消。
- bound group 噪声短路率 = 100%，且不产生 LLM 调用。
- fallback command parser 正负样本各不少于 30 条。
- CI 失败时输出混淆矩阵和前 20 条错误样本。

---

## 21. 工程默认值清单

| 项 | 默认值 |
|---|---|
| Executor 中断方式 | graceful（等当前工具完成）+ 60s 超时强杀 |
| ThreadLoop ↔ Executor 通信 | 文件队列 `jobs/` + `events.jsonl` 流 + per-thread 内存事件总线 |
| 客户端流式 | SSE，cursor 续传 |
| Lock | flock（v1 hybrid）/ NFS lock 或 Redis lease（v2 多机） |
| Lease 时长 | Executor 30s 心跳，60s 失效 |
| Fencing token | 单调递增整数，源于 `.runtime-info.json` |
| 模型预算 task 默认 | maxDurationMs=4h, maxTokens=1M, maxSubagents=8 |
| 双重确认幂等 | confirmation 携带 nonce + 状态机检查（已 confirmed 状态忽略二次 confirm） |
| 确认超时 | v1 不超时，由用户主动取消 |
| Plan revision 形态 | full rewrite |
| Plan revision 链 | 线性，按时间编号 |
| Notify target 默认 | `target: 'all'`，但 LLM prompt 鼓励显式选 |
| MessageGuard LLM | 结构化 JSON 输出，温度 0；fallback 为纯规则 + 全部标 `chat` |
| transcript 脱敏 | 写入前 regex sanitize（Lark / Slack token、API key、email、phone） |
| 日志格式 | JSON，带 runtimeId / role / threadId / taskId / fencingToken |
| Trace 透传 | OTel traceparent 写进 `jobs/<job-id>.json` |
| 测试覆盖 | 数据模型 schema 100%；状态机每条转移；三条关键路径强制 agent eval |

---

## 22. 与参考项目的复用映射

| 我们的能力 | 可参考来源 | 复用方式 |
|---|---|---|
| agent loop | Claude Code QueryEngine / DeerFlow lead_agent | 复用 loop 思想，结合本项目 task / plan 状态 |
| tool 协议 | Claude Code Tool | 复用 schema、安全、并发标记 |
| tool 调度 | Claude Code toolOrchestration | 复用分批并发策略 |
| thread workspace | DeerFlow Paths / ThreadDataMiddleware | 直接复用目录模型并扩展 task / plan |
| artifact | DeerFlow present_files / artifact API | 直接复用 outputs-only 展示原则 |
| subagent | Claude Code AgentTool / DeerFlow task_tool | 复用隔离上下文、timeout、event |
| skills | Claude Code Skills / DeerFlow skills | 复用渐进加载与文件结构 |
| memory / context | Claude Code memdir / DeerFlow MemoryMiddleware | 复用文件化和摘要注入 |
| transcript | Claude Code sessionStorage | 复用 append-only JSONL |
| 实例级文件系统状态 | xuedian bot-runtime | 复用 `instances/<runtime-id>/state`、锁、恢复扫描思想 |
| 通用 Channel 状态库 | xuedian ChannelRepository | 抽象成 provider 无关的配置、绑定、事件、消息、job 存储 |
| 飞书 provider | xuedian Feishu webhook / 长连接 / client | 改造成 ChannelProvider 的一个实现 |
| 绑定和 chat claim | xuedian bindings / chat-claims | 复用一外部会话一 thread 的约束和恢复校验 |
| 出站 job | xuedian ChannelJobRunner | 改造成 provider 无关的 channel job runner |
| notify_bound_channel | xuedian notify_bound_channel | 保留通用工具形态，去除 Feishu 专名，必须传 target |
| Guardian | xuedian GuardianService | 复用控制面入口思想 |
| Middleware Pipeline | DeerFlow | 引入 MessageGuardMiddleware / TaskConfirmationMiddleware / PlanRevisionMiddleware / CriticalNodePolicyMiddleware |
| 消息守卫 | 本项目新增 | 规则短路 + LLM 结构化 |
| TaskList / PlanRevision / CriticalNodePolicy | 本项目新增 | 不能用 TodoList 替代 |

---

## 23. 第一版落地范围与风险

### 23.1 落地范围

第一版必做：

- 文件系统状态库与 ID 规范（含 `.lock`、`.runtime-info.json`、fencing token）。
- User / Thread / Task / Plan / PlanRevision / GuardDecision / ChannelConfig / ChannelBinding / CriticalNodePolicy 数据模型。
- bot-runtime 单机 hybrid 角色。
- 进程内分层：ThreadLoop（per thread）+ Executor（per task）。
- task / plan 草稿与确认门禁（仅 owner user）。
- TaskList 唯一权威，调度从 List 投影队列视图。
- append-only transcript / events.jsonl / guard-decisions.jsonl。
- 基础工具协议（read_file / write_file / list_dir / str_replace / bash / present_files / ask_clarification / confirm_task / confirm_plan / confirm_critical_node / update_task / update_plan / task / notify_bound_channel）。
- 客户端对话 + TaskList + active task + plan + 变更历史 + artifact + Channel 配置。
- 通用 channel 配置、多绑定、入站幂等、出站 job、脱敏配置 API。
- 飞书 provider 的 webhook、长连接、文本消息、群聊路由、Guardian、Operator OpenId 映射。
- 消息守卫两阶段判断 + LLM fallback。
- CriticalNodePolicy 加载、评估与 `awaiting_critical_node` 状态机。
- SSE 流式协议 + cursor 续传。
- 故障恢复：lock + fencing token + 重启扫描 jobs/locked。
- Secret / PII 脱敏。
- 三条关键路径 agent eval。

第一版暂缓（v0.4 / v1.x）：

- 多机部署（master / worker 物理分离 + 共享存储 / RPC）。
- 完整 MCP 管理 / Skill 市场 / Skill trust list。
- Plan revision 支持 patch（小变更不全量重写）。
- 关键节点策略图形化配置面板。
- 多 active task。
- 数据保留与清理策略（GDPR / 磁盘满）。
- prompt 版本化、模型路由 / fallback / 速率限制。
- 国际化（zh / en）。
- Slack、企业微信、邮件等多 provider。
- 企业级权限。

### 23.2 主要风险

#### 23.2.1 TaskList 与 TodoList 混淆

TodoList 是执行步骤可视化；TaskList 是用户确认后的正式工作清单。必须独立建模，不能用 TodoList 替代。

#### 23.2.2 消息守卫过度依赖 LLM

LLM 可用于语义分类，但幂等、状态机、确认门禁必须由代码保证；LLM 不可用时必须有 fallback 路径。

#### 23.2.3 上下文污染

群聊噪音、多个任务、变更对话容易污染 active task。需要 thread / task / plan 分层上下文 + 规则短路 + 仅 owner user 确认门禁。

#### 23.2.4 运行时恢复不足

只存内存状态会导致重启后无法继续工作。必须坚持文件系统持久化、append-only event、lease + fencing token。

#### 23.2.5 Subagent 失控

需要限制并发数、禁止递归派生、设置 timeout，并把子任务结果纳入主 plan。可通过 CriticalNodePolicy `kind: budget_overflow` 兜底。

#### 23.2.6 Channel 与业务逻辑耦合

如果 Feishu 类型 / job 类型 / 配置字段直接进入核心 task / plan / runtime 模型，后续扩展其他沟通渠道会反复返工。provider 细节必须收敛在 ChannelProvider 内部。

#### 23.2.7 高自治默认下的安全边界

bash / skill / MCP 默认全开 + 关键节点空清单意味着 v1 高度信任用户。生产部署前应至少配置：

- 写操作走文件系统包装层限制目录。
- 关键 production 数据库 / API 通过 CriticalNodePolicy `kind: external_io` 拦截。
- 模型 token 与执行时长走 `budget_overflow` 兜底。

---

## 附录 A — 命名一致性约定

| 旧术语 | 本文档新术语 | 说明 |
|---|---|---|
| LarkBot（产品概念） | LarkBot | 仅作产品概念词，不出现在工程代码 |
| LarkBot（工程术语） | Feishu Provider | 工程层面统一叫 provider |
| bot-runtime-master（独立组件） | bot-runtime (role=master) | 不再是独立组件，是角色 |
| bot-runtime（执行面） | bot-runtime (role=worker) 或 hybrid | 角色化 |
| Channel Gateway | Channel Ingress | 与 Outbound 对偶 |
| Control Plane | master role 的 ThreadLoop 池 | 同义合并 |
| TaskQueue（数据） | （删除） | 改为 master 投影视图，不写盘 |
| TaskQueue（口语） | "调度视角的任务队列" | 仍可用作口语 |
| ThreadAgent（早期讨论用语） | ThreadLoop | 实现层正式命名 |

---

## 附录 B — 决策卡片速查

> 用于快速回看每个决策的关键论据。

- **身份**：v1 用 User 单层即可；Org / Tenant 是非目标。
- **群聊确认**：仅发起者；其他人发"确认"按 chat 处理；防上下文污染。
- **active 并发**：严格 1；其余 confirmed 任务 queued；AI 员工语义最自然。
- **List / Queue**：只 List，Queue 是投影；防双写陷阱。
- **bot-runtime 形态**：通用服务 + role 配置；master / worker 通过文件队列 + 事件流协调；解决"用户随时插话"和"多路并发"。
- **thread loop ↔ executor**：拆开；thread loop 常驻轻量、executor 短命；用户两个具体场景在拆开模型下天然成立。
- **变更 archive**：归档可查；主视图清爽；变更历史面板可恢复；AI 员工不偷偷丢东西。
- **多 channel 绑定**：允许多绑定；notify 必须传 target。
- **守卫降级**：规则短路 + 重点过 LLM；防群聊噪声 + 控成本；LLM 挂走纯规则。
- **自治原则**：高自治 + 关键节点；bash / skill / MCP 全开。
- **关键节点 v1**：空清单 + 扩展点（CriticalNodePolicy）；用户跑起来再加。

---

## 附录 C — 文档 AutoResearch Skill 设计

### C.1 设计目标

文档 AutoResearch Skill 负责持续升级本项目需求文档与设计文档。它继承 `autoresearch` 的闭环思想，但把"实验代码 + 指标"替换为"文档版本 + critic 评分"。

系统采用双子星路线：Codex 和 Claude Code 各自维护版本序列，可以同时运行、互相参考，但不能共享复制基线、评分基线或写入同一个 index/state 文件。

```mermaid
flowchart LR
  Pair["init-pair 建立双路线基线"] --> Track["识别当前 track"]
  Track --> Batch["读取 batch size(默认 10)"]
  Batch --> Base["读取本路线 latest retained"]
  Base --> Peer["读取 peer floor/latest retained"]
  Peer --> Hypothesis["生成本轮假设"]
  Hypothesis --> Version["创建 tracks/<track>/vNNN"]
  Version --> Edit["改写完整 requirement/design"]
  Edit --> Support["写 log/diff/next/cross-ref"]
  Support --> Critic["独立 critic 评分"]
  Critic --> Keep{"Decision"}
  Keep -->|retained| Retain["本路线 retained"]
  Keep -->|rejected| Reject["保留 rejected 目录"]
  Retain --> Boundary{"batch 边界?"}
  Boundary -->|no| Next["继续本路线下一轮"]
  Boundary -->|yes| Phase["写 phase summary + 压缩基线"]
  Phase --> Stop["暂停等待用户方向"]
  Reject --> Base
```

### C.2 Skill 入口与路线映射

项目内同时提供两个入口：

- `.agents/skills/autoresearch-docs/`：面向 Codex 风格 agent，默认写 `docs/autoresearch/tracks/codex/`。
- `.claude/skills/autoresearch-docs/`：面向 Claude Code 风格 agent，默认写 `docs/autoresearch/tracks/claude-code/`。

两个入口保持同名、同描述、同脚本、同引用文档。后续更新 skill 时必须同步两份，避免不同 agent 执行出不一致的版本策略。

### C.3 目录结构

```text
docs/autoresearch/
  guidance/
    phase-002.md
    phase-003.md
    phase-004.md
  tracks/
    codex/
      index.md
      state.json
      phase-summaries/
      initial-v000/
      v001/
      ...
      v010/
      baseline-v001/
      process-artifacts/
        phase-001/
    claude-code/
      index.md
      state.json
      phase-summaries/
      initial-v000/
      v001/
      ...
      v010/
      baseline-v001/
      process-artifacts/
        phase-001/
```

`tracks/<track>/` 是唯一写入位置。不存在全局 `docs/autoresearch/index.md` 或 `docs/autoresearch/state.json`，也不允许在 `docs/autoresearch/` 根目录直接放置版本目录。

`docs/autoresearch/guidance/phase-NNN.md` 是可选的用户方向文件，由用户在大轮次开始前写入。两条路线只读该目录，不在循环中改写它。`phase-002.md` 指导会产出 `baseline-v002` 的 batch；文件不存在时不阻塞执行，agent 回退读取上一阶段总结的 `Direction For Next Batch` 和最新压缩基线的 `Resume Packet`。

### C.4 脚本职责

`scripts/prepare_iteration.py` 是确定性目录管理脚本，避免 agent 每轮手写目录逻辑。

命令：

- `init-pair [--source <dir>] [--batch-size <N>]`：一次性创建 Codex 与 Claude Code 两条路线的 `initial-v000` 基线；如果其中一条完整基线已存在，则跳过已有基线并补齐缺失 peer。
- `init --track codex|claude-code [--source <dir>] [--batch-size <N>]`：只创建指定路线基线，不隐式写入 peer route。
- `next --track codex|claude-code [--batch-size <N>]`：从指定路线 latest retained 复制完整文档，创建下一个 `vNNN/`。如果 latest version 是 rejected，不会继承 rejected 内容；如果 latest 非基线版本还没有有效 critic decision，或 batch summary 到期，则拒绝继续。
- `phase-summary --track codex|claude-code [--batch-size <N>]`：在每个 batch 完成后创建 `tracks/<track>/phase-summaries/phase-NNN.md`。
- `compress --track codex|claude-code --source-version <vNNN> [--batch-size <N>]`：在阶段总结后创建 `baseline-vNNN/` 压缩基线；拒绝把已压缩 baseline 再次作为 source。
- `verify --track codex|claude-code [--batch-size <N>]`：检查指定路线文件契约、所有非基线版本 critic scorecard、retained 评分规则、阶段总结与 skill 双副本同步。
- `index --track codex|claude-code [--batch-size <N>]`：重建指定路线的 `tracks/<track>/index.md`，并刷新 `tracks/<track>/state.json`。
- `status [--batch-size <N>]`：只读输出两条路线版本列表、latest retained、阶段总结状态与分数，不写任何文件。

脚本只管理目录和文件骨架，不替 agent 写研究判断。文档质量提升仍由 agent 根据 skill 循环完成。

### C.5 状态文件

每条路线有独立状态：

```json
{
  "track": "codex",
  "activeVersion": "initial-v000",
  "baseVersion": "project-root",
  "latestRetainedVersion": "initial-v000",
  "updatedAt": "2026-04-29T00:00:00+00:00",
  "versionCount": 1,
  "batchSize": 10,
  "completedIterations": 0,
  "closedIterations": 0,
  "completedPhases": 0,
  "currentBatch": 1,
  "iterationsInCurrentBatch": 0,
  "guidancePhase": "phase-001",
  "guidancePath": null,
  "guidancePresent": false,
  "phaseSummaryDue": null,
  "compressionDue": null,
  "consecutiveRejected": 0,
  "consecutiveFlatRetained": 0
}
```

`tracks/<track>/state.json` 是该路线的恢复提示。真正权威是该 track 下存在的版本目录和每个版本内的 `scorecard.md`。

### C.6 保留与拒绝策略

保留条件（必须同时满足）：

- 仅与本路线上一 retained 版本比较。
- 至少一个评分维度严格上升。
- 没有维度下降超过 1 分。
- 没有维度跌至 3 以下。
- 评分由独立 critic 子 agent 给出，编辑者不得自评。

拒绝版本仍保留目录。拒绝原因写入 critic 产出的 `scorecard.md`，编辑者只能在后续新版本回应，不得改写当前版本的 scorecard。

### C.7 跨路线参考策略

两条路线速度可能不同，因此不做版本号一一对应。每轮生成 `cross-route-reference.md`：

- `Peer latest retained`：另一条路线最新 retained，用于吸收新想法。
- `Peer floor retained`：另一条路线中 phase/timeline 顺序小于等于本路线 base version 的 latest retained，用于同阶段比较；普通 `vNNN` 每个 phase 会重置，不能只看裸版本号。
- `Adopted From Peer`：本轮采纳的 peer 想法。
- `Deferred Or Rejected From Peer`：本轮暂缓或拒绝的 peer 想法。

跨路线参考只进入 hypothesis。复制基线、评分基线、retained 判定都必须保持 track-local。

### C.8 Batch 与阶段总结

每次启动只执行一个 batch。默认 batch size 为 10；如果启动话术指定轮数，则该轮数覆盖默认值。agent 必须把同一个 `--batch-size <N>` 传给 `init-pair`、`next`、`index`、`verify`、`status`、`phase-summary` 和 `compress`。

每个 batch 完成后写入：

```text
docs/autoresearch/tracks/<track>/phase-summaries/phase-NNN.md
docs/autoresearch/tracks/<track>/baseline-vNNN/
```

每个 batch 开始前可选读取：

```text
docs/autoresearch/guidance/phase-NNN.md
```

其中 `phase-NNN` 与目标压缩基线编号一致，例如 `phase-002.md` 指导生成 `baseline-v002`。该文件推荐包含 `Carry Forward`、`Priority Focus`、`Explore But Control Scope`、`Do Not Do`、`Selection Criteria` 和 `Compression Requirements`。缺失 guidance 不算错误。

`baseline-vNNN` 的 N 是 phase 编号。普通 `vNNN` 是 phase-local 过程编号，每个新大轮次从 `v001` 重新开始；例如 `v001-v010` 压缩为 `baseline-v001` 后，下一批普通版本仍从 `v001` 开始。

压缩基线包含完整 `requirement.md`、完整 `design.md`、`scorecard.md`（`Decision: baseline`）和 `compression.md`。`compression.md` 必须记录候选窗口、Evaluator 选择、复合规则、进化说明、质量门禁、排除项和下一批恢复包。当前 batch 的普通版本目录是过程产物，默认由 `compress` 清理；需要短期审计时才使用 `--keep-process`，此时脚本将过程目录移动到 `process-artifacts/phase-NNN/`，让下一批可以重新从 `v001` 创建。

阶段总结必须包含：

- 本批方向。
- 版本结果表。
- retained 决策。
- rejected / deferred 想法。
- cross-route signals。
- 下一批方向。
- context reset packet。

下一批启动时优先读取当前 batch guidance（如果存在）、最新阶段总结、最新压缩基线 `compression.md` 和本路线 latest retained 文档。不得依赖上一批聊天历史承载需求或设计决策。

### C.9 Critic 子 agent 评分流程

```mermaid
flowchart LR
  Editor["Editor agent (主上下文)"]
  Editor -->|改写完整 requirement/design| EditDocs["tracks/<track>/vNNN/{requirement,design}.md"]
  Editor -->|写支持文件| EditSupport["research-log / diff / next / cross-ref"]
  Editor -->|派发 sub-agent| Critic["Critic agent (新上下文)"]
  Critic -->|只读| ReadSet["本路线 vNNN/{requirement,design,diff}<br/>本路线上一 retained/{requirement,design,next-hypotheses}"]
  Critic -->|只写| ScoreFile["vNNN/scorecard.md"]
  ScoreFile -->|retained| NextIter["继续本路线下一轮"]
  ScoreFile -->|rejected| RejectLog["编辑者把 Reason 追加到 research-log"]
  RejectLog --> NextIter
```

派发 critic 时，编辑者只能传：

- 当前 track。
- 新版本目录绝对路径。
- 本路线上一 retained 版本目录绝对路径。
- rubric、score anchors、retain rule。
- "ambiguity defaults to rejected" 提示。

不得传：聊天历史、本轮 hypotheses、本轮 research-log、本轮 next-hypotheses、本轮 cross-route-reference、peer-route 解读、任何期望分数暗示。

### C.10 运行风险信号

以下信号只写入 `research-log.md`，不得自动停下或询问：

- 连续 3 个 retained 版本所有维度评分都未上升。
- 连续 5 个版本被 critic 拒绝。
- 总版本数达到 50。

这些信号只能提高可观测性，不能变成默认 stop condition。batch 边界是计划内阶段暂停，不属于风险早停。

### C.11 与项目根文档的关系

AutoResearch 版本目录是研究区。项目根 `requirement.md` 和 `design.md` 是当前主线文档。两者之间不自动双写。

当用户明确要求推广某一版本时，才执行 promote：

1. 选定 `docs/autoresearch/tracks/<track>/vNNN/`。
2. 将该目录下 `requirement.md` 与 `design.md` 覆盖项目根同名文件。
3. 在 `tracks/<track>/index.md` 或 track-local `promotion-log.md` 记录 promoted 版本。
4. 保留原版本目录不变。
