# AI 自动工作流系统架构设计

版本：claude-code/phase-003/v007
日期：2026-04-29
状态：迭代中（v007 — retry × cancel race + `Task.lastUserSignalAt` + Scope 显式收紧）

> v007 设计层主题：新增 `Task.lastUserSignalAt` 字段、cancel 优先级合同、`task_retry_skipped` 事件；§23.1 Scope 章节显式列出 6 项 retry 扩展为 v1 不做项（Scope 边界从 4 收紧到 5）。继承 v005 全部决策。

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
- 维护 thread 状态（chatting / planning / waiting_confirmation / working / blocked / awaiting_critical_node / idle）。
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
- 在每次 tool dispatch 前评估 CriticalNodePolicy。
- 写 events.jsonl，按 graceful 策略响应 control.json 信号。
- task 完成后写 task summary 回 thread。

### 4.7 Master 调度层（master 角色驻留）

职责：

- 管理 runtime 注册和心跳（v1 单机本身就是 runtime）。
- 从 TaskList 投影"可执行队列视图"，按 thread 维度依次取下一个 confirmed/queued task。
- 派发 `execute_task` job 到 `jobs/pending/`。
- 重试调度器（v012 显式）：固定周期扫描 `status=failed` 任务，根据 `task.retry.nextRetryAt` 决定 requeue。
- 处理暂停、取消信号。
- 收集 runtime / executor 状态，同步给 Gateway。

第一版单 runtime（hybrid），但接口预留多 worker 注册。

#### 4.7.1 重试调度器伪代码（v012）

```text
# master 进程内独立 fiber，每 RUNTIME_RETRY_POLL_MS 毫秒触发一次（默认 5000ms）
loop forever:
  acquire lock state/_locks/retry-scheduler.lock  # v1 hybrid 是 flock；v2 多机用共享锁
  candidates = scan tasks where status == "failed"
  candidates = sort_by(task -> task.retry.nextRetryAt asc)   # 升序，老任务优先
  for task in candidates:
    if task.retry is null:
      continue                                                # 缺省 retry 视为 attemptCount=0,maxRetries=2,但缺 failureClass 不能重试
    if task.retry.failureClass != "transient_error":
      ensure_event_once(task, "task_retry_exhausted",
                        reason="non_transient",
                        failureClass=task.retry.failureClass)  # 幂等：已写过则跳过
      continue
    if task.retry.attemptCount >= task.retry.maxRetries:
      ensure_event_once(task, "task_retry_exhausted",
                        reason="max_retries",
                        failureClass="transient_error")
      continue
    if task.retry.nextRetryAt is null or now() < task.retry.nextRetryAt:
      continue                                                # 还没到时间
    # 满足重试条件
    new_attempt = task.retry.attemptCount + 1
    event = append_event(task, "task_retry_scheduled",
                          attemptCount=new_attempt,
                          maxRetries=task.retry.maxRetries,
                          failureClass="transient_error",
                          nextRetryAt=task.retry.nextRetryAt)
    if append_event failed:
      log_error; continue                                     # 不静默丢弃
    task.retry.attemptCount = new_attempt
    task.retry.lastEventId = event.id
    task.status = "queued"
    persist(task)                                             # task.json 与事件原子顺序：先事件后 task
  release lock
  sleep RUNTIME_RETRY_POLL_MS
```

要点：

- 事件顺序：先写 `task_retry_scheduled` 事件，再翻 `task.status = queued`；崩溃后下一任 master 用事件流重建状态，且事件已存在的 task 不会被重复重试。
- `ensure_event_once`：以 `(taskId, lastEventId)` 去重，避免在 transient_error 上反复写 `task_retry_exhausted`。
- `nextRetryAt = null` 等同于"未排重试"，需要由 Executor 在写 `executor_finished{outcome=failed}` 时一并填入（见 §10.2 增强）。
- 多 master 共存：`state/_locks/retry-scheduler.lock` 的持有者同时只能有一个；锁失效（lease 60s）由 fencing token 兜底。
- 用户手动重试不走此路径：`/api/tasks/{id}/retry` 直接写 `task_manual_retry_requested` 事件并把 `task.retry.attemptCount = 0` 后翻状态，不与轮询调度共享 attemptCount 配额。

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

### 7.1.1 TaskList（v001 新增显式 schema）

```ts
type TaskList = {
  id: string
  threadId: string
  orderedTaskIds: string[]   // 按用户确认时间线性追加；重启可由 tasks/ 扫描重建
  createdAt: string
  updatedAt: string
}
```

落盘位置：`state/threads/<thread-id>/task-list.json`。重启时由 `tasks/` 子目录按 `task.confirmedAt` 升序重建并和落盘文件做一致性校验，不一致则触发 `task_list_repair` 事件。

### 7.1.2 ChangeRecord（v001 新增显式 schema）

```ts
type ChangeRecord = {
  id: string
  taskId: string
  oldPlanRevisionId: string
  newPlanRevisionId: string
  triggerMessageId: string
  triggerUserId: string
  guardDecisionId: string
  userOriginalText: string
  llmSummary: string
  archivedArtifactPaths: string[]   // 仅记录路径，artifact 状态由 ArtifactRecord 维护
  createdAt: string
}
```

落盘位置：`state/threads/<thread-id>/tasks/<task-id>/change-records/<change-id>.json`。append-only，不可重写。

### 7.1.3 ArtifactRecord（v001 新增显式 schema）

```ts
type ArtifactRecord = {
  id: string
  taskId: string
  planRevisionId: string
  relativePath: string        // outputs/ 或 _archive/<rev>/ 下相对路径
  sizeBytes: number
  mimeType: string
  sha256: string
  status: "active" | "archived"
  archivedAt?: string
  createdAt: string
  updatedAt: string
}
```

落盘位置：`state/threads/<thread-id>/tasks/<task-id>/artifacts/<artifact-id>.json`。归档时仅更新 `status` 与 `relativePath`，文件实体由 PlanRevision 流程移动到 `_archive/<revisionId>/`。

### 7.1.4 SkillManifest（v001 新增显式 schema）

```ts
type SkillManifest = {
  name: string                                    // kebab-case，全局唯一
  description: string                             // ≤ 200 字符
  whenToUse: string
  allowedTools: string[]                          // 可空数组
  agent?: string                                  // agent 与 persona 二选一必填
  persona?: string
  workflow?: string
  outputContract?: string
  version: string                                 // semver
  riskClass: "low" | "medium" | "high"
}
```

校验失败处理：runtime 启动时对每个 `skills/**/SKILL.md` 解析 frontmatter，未通过 schema 校验的 skill 不进入注册表，并写入：

```ts
type SkillsLoadError = {
  kind: "skills_load_error"
  skillPath: string
  reason: string
  field: string | null
  at: string
}
```

到 `state/_diagnostics/skills.jsonl`，客户端可通过 `/api/skills?status=error` 查询失败列表。

### 7.2 Thread

```ts
type Thread = {
  id: string
  ownerUserId: string
  title: string
  status:
    | "chatting"
    | "planning"
    | "waiting_confirmation"
    | "working"
    | "blocked"
    | "awaiting_critical_node"
    | "idle"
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

### 7.3 Task

```ts
type Task = {
  id: string
  threadId: string
  ownerUserId: string             // 等于发起者 User
  confirmedByUserId?: string      // 必须等于 ownerUserId
  title: string
  description: string
  status:
    | "draft"
    | "confirmed"
    | "queued"
    | "running"
    | "awaiting_critical_node"
    | "blocked"
    | "changing"
    | "completed"
    | "failed"
    | "cancelled"
  sourceMessageIds: string[]
  planId?: string
  activePlanRevisionId?: string
  assignedRuntimeId?: string
  assignedExecutorId?: string     // worker 角色进程内的 executor 实例 id
  budget?: TaskBudget
  retry?: TaskRetryState           // v011 新增；缺省视为 attemptCount=0, maxRetries=2
  artifactIds: string[]
  changeRecordIds: string[]
  archivedRevisionIds: string[]   // 历史 plan revision
  blockedReason?: BlockedReason   // v001 phase-003 新增；status ∈ {blocked, failed} 时必填
  schemaVersion: 1 | 2            // v003 phase-003 新增；2 表示包含 TaskRetryState；缺失或解析失败按 1 处理
  lastUserSignalAt?: string       // v007 phase-003 新增；ISO timestamp，cancel/pause/revise 信号写 control.json 时同步刷新
  lastUserSignalKind?: "cancel" | "pause" | "revise"  // v007 phase-003 新增；最近一次用户信号的类型
  createdAt: string
  updatedAt: string
}

type BlockedReason =
  | "retry_pending"                 // failed + retry.failureClass=transient_error + nextRetryAt 未到
  | "retry_exhausted"               // failed + retry.attemptCount>=maxRetries 或非 transient
  | "awaiting_user_action"          // blocked 由 ask_clarification 或 stalled 触发，等用户回复
  | "non_idempotent_tool_in_flight" // blocked 由 §17.3 in-flight non_idempotent 检测触发

type TaskBudget = {
  maxDurationMs?: number          // 默认 4h
  maxTokens?: number              // 默认 1M
  maxSubagents?: number           // 默认 8
  maxCostUsd?: number
}

type TaskRetryState = {
  attemptCount: number                              // 当前已用自动重试次数（用户手动重试会重置为 0）
  maxRetries: number                                // 默认 2；仅对 transient_error 失败有效
  failureClass?:
    | "transient_error"
    | "assertion_error"
    | "permission_error"
    | "user_cancelled"
  lastFailureAt?: string
  lastFailureReason?: string                        // 短文本，长版进 events.jsonl
  nextRetryAt?: string                              // 下次允许 master 重新派发的时间；缺失视为不重试
  lastEventId?: string                              // 关联最近一条 task_retry_scheduled / task_retry_exhausted
}
```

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
  status: "active" | "superseded"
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
    | "progress_query"
    | "cancel_task"
    | "irrelevant"
  targetTaskId?: string
  targetPlanId?: string
  shortCircuited: boolean    // 是否走规则短路（未过 LLM）
  ruleHits: string[]         // 命中的规则 id
  confidence: number
  requiresUserConfirmation: boolean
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
  payload: Record<string, unknown>
  result?: Record<string, unknown>
  attemptCount: number
  lastError?: string
  runAfter: string
  createdAt: string
  updatedAt: string
}
```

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
  | { kind: "external_io", direction: "outbound", provider?: string }
  | { kind: "filesystem", op: "delete" | "overwrite", minCount?: number }
  | { kind: "budget_overflow", dim: "time" | "tokens" | "subagents" | "cost" }
  | { kind: "out_of_scope", planRevisionId: string }
```

加载顺序：global → user → thread → skill，后者覆盖前者。注入点：Executor 在 tool dispatch 之前评估所有 policy。v1 默认值：空数组。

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
            transcript.jsonl
            guard-decisions.jsonl
            context/
              THREAD.md
              SUMMARY.md
              MEMORY.md
            drafts/
              task-draft.json
              plan-draft.json
            tasks/
              <task-id>/
                task.json
                plan.json                # = activeRevision 的快照
                plan-revisions/
                  <revision-id>.json
                events.jsonl             # Executor 写、ThreadLoop 读
                control.json             # ThreadLoop 写、Executor 读
                logs/
                context/                 # task 级上下文，独立于 thread context
                user-data/
                  workspace/             # bash 默认工作目录
                  uploads/
                  outputs/
                    _archive/<revision-id>/   # 旧 artifact 归档
        bindings/
          <thread-id>/<channel-type>/<binding-id>/
            active.json
            history/
        chat-claims/<channel-type>/<external-chat-id>
        channels/<channel-type>.json
        channel-messages/<channel-type>/_idx
        critical-node-policies/
          <policy-id>.json
        jobs/
          pending/<job-id>.json
          locked/<job-id>.json           # 含 lockHolder, leaseExpireAt
          done/<job-id>.json
          failed/<job-id>.json
          dedupe/<dedupe-key>            # idempotency
        webhooks/<channel-type>/<event-id>.json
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

### 9.1 Task 状态（v001 闭合）

```mermaid
stateDiagram-v2
  [*] --> draft
  draft --> confirmed: user confirm
  draft --> cancelled: user discard draft
  confirmed --> queued: master picks
  confirmed --> cancelled: user cancel
  queued --> running: executor leases
  queued --> cancelled: user cancel
  running --> awaiting_critical_node: critical-node hit
  awaiting_critical_node --> running: user approve
  awaiting_critical_node --> cancelled: user reject
  running --> blocked: ask_clarification or executor stalled
  blocked --> running: user reply
  blocked --> cancelled: user cancel
  blocked --> failed: lease expired with no recovery
  running --> changing: user revise
  changing --> queued: revision confirmed
  changing --> cancelled: user cancel during revision
  running --> completed
  running --> failed
  failed --> queued: master retry within budget
```

v001 显式声明的不变量：

- 终止状态 `completed` / `failed` / `cancelled` 是吸收态；任何转移路径不得让任务从这三个状态中走出（除了 `failed → queued` 的有限重试，且重试由 master 而非用户触发）。
- 取消信号可以从任何非终止状态进入 `cancelled`；但已 `completed` 的任务不能"撤销完成"。
- 状态转移日志按 `task_state_transition` 事件写入 events.jsonl，字段 `from / to / reason / actor / at`。

v011 把 `failed → queued` 重试合同从 `TaskBudget` 字段挪到独立的 `TaskRetryState` 中，并在状态机层显式约束：

- `failed → queued` 仅由 master 调度器触发，前置条件全部满足时才执行：
  - `task.retry.failureClass = "transient_error"`，且
  - `task.retry.attemptCount < task.retry.maxRetries`（默认 maxRetries=2），且
  - `now >= task.retry.nextRetryAt`。
- 触发时 master 在写状态转移之前先写 `task_retry_scheduled` 事件并把 `attemptCount += 1`，再把任务重新放回 TaskList 投影队列。
- 失败属于 `assertion_error / permission_error / user_cancelled` 时不写 `task_retry_scheduled`，状态停留在 `failed`，并写一条 `task_retry_exhausted{reason: "non_transient"}`。
- `attemptCount >= maxRetries` 的 transient 失败也走 `task_retry_exhausted{reason: "max_retries"}`，不再继续 requeue。
- 任何来自 `failed` 但目标不是 `queued` 的转移请求（例如试图直接回到 `running` 或写到 `completed`）必须被拒绝，写 `task_state_transition_blocked{from: "failed", to: <attempted>}`。
- 用户显式重试（客户端 / `/retry` 命令）走单独通道：把 `retry.attemptCount` 重置为 0、清空 `failureClass / nextRetryAt`，写 `task_manual_retry_requested` 事件后再走 `failed → queued`，与自动重试不混用 retry 配额。
- （v007 新增）cancel × retry 竞态：master 在 `failed → queued` 转移前必须比较 `task.lastUserSignalAt` 与 `task.retry.lastFailureAt`：
  1. 如果 `lastUserSignalAt > lastFailureAt` 且 `lastUserSignalKind = "cancel"`，cancel 信号已经覆盖 retry：master 不调度，写 `task_retry_skipped{reason: "user_cancel_supersedes"}`，并保持 task 在 `failed`（cancel 路径会另行把状态改为 `cancelled`）。
  2. 如果 `lastUserSignalAt > lastFailureAt` 且 `lastUserSignalKind = "pause"`，pause 信号挂起 retry：master 不调度，写 `task_retry_skipped{reason: "user_pause_active"}`；resume 后下一轮调度可继续。
  3. 否则正常走 retry 调度。

### 9.2 Thread 状态

`chatting` / `planning` / `waiting_confirmation` / `working` / `blocked` / `awaiting_critical_node` / `idle`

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
  | { kind: "executor_started", executorId, fencingToken, at }
  | { kind: "tool_call", toolName, argsRef, at }
  | { kind: "tool_result", toolName, resultRef, at }
  | { kind: "plan_step_updated", stepId, status, at }
  | { kind: "subagent_spawned", subagentId, parentStepId, at }
  | { kind: "subagent_completed", subagentId, summaryRef, at }
  | { kind: "critical_node_hit", policyId, action, at }
  | { kind: "executor_paused", reason, at }
  | { kind: "executor_finished", outcome: "completed" | "failed" | "cancelled", summaryRef, at }
  | { kind: "executor_heartbeat", at }
  | { kind: "task_retry_scheduled", taskId, attemptCount, maxRetries, failureClass, nextRetryAt, at }
  | { kind: "task_retry_exhausted", taskId, attemptCount, maxRetries, failureClass, reason: "max_retries" | "non_transient", at }
  | { kind: "task_manual_retry_requested", taskId, requestedByUserId, at }
  | { kind: "task_state_transition_blocked", taskId, from, to: string, attemptedActor, reason, at }
  | { kind: "retry_scheduler_lock_stolen", previousHolder, currentHolder, fencingToken, at }
  | { kind: "task_retry_classification_warning", taskId, attemptCount, similarity, hint, at }
  | { kind: "runtime_shutdown", role: "master" | "worker" | "hybrid", reason: "signal" | "timeout", at }
  | { kind: "task_blocked", taskId, blockedReason: BlockedReason, suggestedActions: ("retry"|"skip"|"cancel")[], at }
  | { kind: "task_block_resolved", taskId, blockedReason: BlockedReason, action: "retry"|"skip"|"cancel", actorUserId, at }
  | { kind: "task_schema_migrated", taskId, fromVersion: 1, toVersion: 2, migratedFields: string[], at }
  | { kind: "task_schema_migration_failed", taskId, fromVersion: 1, toVersion: 2, errorClass: "io_error"|"schema_invalid"|"concurrent_write", at }
  | { kind: "task_retry_skipped", taskId, reason: "user_cancel_supersedes" | "user_pause_active", lastUserSignalAt, attemptCount, at }
```

ThreadLoop 用 inotify / fs polling / lease watcher 监听新事件，更新 thread state、push 给客户端 / channel。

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
    E->>Pol: evaluate policies for tool call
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

- 工具调用必须经过 schema 校验 + guardrail + CriticalNodePolicy 评估。
- 并发工具按安全性分批（read-only / concurrencySafe 可并发；写操作、破坏性操作串行）。
- 所有状态变化写入事件。
- 需要用户输入时中断，不继续猜测。
- subagent 结果回流到主 task 的 plan step。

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
- 不做 trust list / 沙箱执行（v1 选择简单方案，可通过 CriticalNodePolicy `kind: skill` 后续约束）。

---

## 13. Message Guard 设计

### 13.1 两阶段判断

**阶段 1：确定性规则短路**（控成本 + 防群聊噪声）

| 来源 | 规则 |
|---|---|
| 已绑群消息 | 默认 `ignore`（写 transcript，不进上下文）；进入阶段 2 仅当：`@bot`、回复 bot 出站消息、slash 命令、当前 thread `waiting_confirmation` 且发送者为 task ownerUser |
| 未绑群消息 | 完全 `ignore`（除非来自 Guardian 的"创建/绑定"流程命令） |
| 飞书私聊 | 默认进入阶段 2 |
| 客户端 | 默认进入阶段 2 |

**阶段 2：LLM 结构化分类**

输出（结构化 JSON，温度 0）：

- `intent` ∈ {`chat`, `new_task`, `task_update`, `plan_update`, `confirm_task`, `confirm_plan`, `progress_query`, `cancel_task`, `irrelevant`}。
- `targetTaskId` / `targetPlanId`（可选）。
- `requiresUserConfirmation` / `confidence` / `reason`。

### 13.2 输出 GuardDecision

每条进入系统的消息都产生一条 `GuardDecision`，含 `shortCircuited` 与 `ruleHits`，写入 `guard-decisions.jsonl`。

### 13.3 LLM 不可用 Fallback

- 退化为只走规则；能识别为 `confirm_task` / `confirm_plan` / `cancel_task` 这类显式信号的就走，否则全部标 `chat` 入 transcript。
- 系统状态广播 `guard_degraded` 事件，客户端提示用户改用显式 `/confirm` `/cancel` 命令。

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

- `target: 'all'`（默认）— 通知所有 active binding。
- `target: { provider: 'feishu' }` — 仅通知该 provider 的所有 binding。
- `target: { bindingId: '...' }` — 精确指定。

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

Executor 在每次 tool dispatch 前调用 `evaluatePolicies(toolCall, context)`：

1. 加载 policies 按优先级合并（global → user → thread → skill，后者覆盖前者）。
2. 命中条件：matcher 匹配本次 tool call 的属性。
3. 命中后按 action 执行：
   - `require_approval` → 写 `critical_node_hit` 事件 → `task.status = awaiting_critical_node` → 中止本次 tool call → 等 `control.json signal=resume / cancel`。
   - `block` → 写事件、跳过本次 tool call、继续 loop。
   - `log_only` → 写事件、继续 tool call。

### 15.2 配置生效

- `data/instances/<runtime-id>/state/critical-node-policies/<policy-id>.json` 是单文件配置。
- 客户端通过 `/api/critical-node-policies` 增删改。
- Executor 在每次评估前重读（或文件 mtime 缓存），无需重启服务。

### 15.3 v1 默认值

- 空数组：v1 不强制任何关键节点拦截。
- 用户跑起来后按需新增。

---

## 16. 客户端流式协议

- **主通道**：SSE，路径 `/api/threads/{id}/events?cursor=<lastEventId>`。
- **备用通道**：WebSocket（v2 再上）。
- **事件源**：直接读 `tasks/<task-id>/events.jsonl` + thread 级广播事件，按时间戳合并。
- **断线续传**：客户端发起请求时带 `cursor=<lastEventId>`；服务端从该 id 之后的事件回放（events.jsonl 提供 fileOffset 索引）。
- **事件分类**：
  - `messages`：对话 token 流。
  - `values`：thread / task / plan 状态快照。
  - `custom`：业务事件（task_started / plan_revised / guard_decision / critical_node_hit / guard_degraded / task_blocked / task_block_resolved ...）。
- **`task_blocked` payload 客户端契约**：客户端收到 SSE `custom: task_blocked{taskId, blockedReason, suggestedActions}` 后必须按 `suggestedActions` 渲染按钮：`retry_exhausted` 仅启用 `cancel`；`retry_pending` 启用 `cancel` 并在 `nextRetryAt` 倒计时显示；`awaiting_user_action` 与 `non_idempotent_tool_in_flight` 启用三动作。用户点击后 client 走 `POST /api/tasks/{id}/retry`、`POST /api/tasks/{id}/skip`、`POST /api/tasks/{id}/cancel`；server 在写状态翻转前先 append `task_block_resolved` 事件。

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
  2. 扫 jobs/locked/，对每个 job：
        - 若 leaseExpireAt 已过 → 标 failed_timeout 移到 failed/，task.status 回 confirmed
        - 否则保留（worker 还在跑）
  3. 扫 webhooks/<channel-type>/，超过 N 天的 dedupe 记录清理
  4. 扫 chat-claims/，对每条对应的 binding 校验 thread/task 是否存在；不存在 → 标 orphan
  5. 扫 tasks/，对 status=running 但无活跃 lease 的 task → 标 blocked
  6. 扫 tasks/，对 status=failed 的 task：保持 failed，不预先 requeue；retry.nextRetryAt 缺失时也不补，等 §4.7.1 调度器在下一周期处理（v012）
  7. 扫 state/_locks/retry-scheduler.lock：若文件存在但 `lockHolderRuntimeId` 与当前 runtimeId 不同 且 `now > leaseExpireAt`：
        - 把原文件 rename 为 `retry-scheduler.lock.stale.<oldFencingToken>`（保留至少 7 天供审计）
        - 写一条 `runtime.jsonl` 事件 `retry_scheduler_lock_reclaimed{previousHolder, previousFencingToken, leaseExpireAt, currentRuntimeId, at}`
        - 写一条 `retry_scheduler_lock_stolen{previousHolder, currentHolder=currentRuntimeId, fencingToken=newFencingToken}` 事件（与 §4.7.1 保持一致）
        - 不删除 stale 文件；运维通过 `cleanup_stale_locks` 周期任务清理过期 stale 文件（默认 30 天）
  8. 启动 ThreadLoop / Executor 池（按 role）+ 重试调度器 fiber（master 角色，v012）
```

### 17.3 in-flight tool call（v001 算法明确）

- Executor 在每次 tool call 前后写 events.jsonl（call、result）。`tool_call` 事件必须携带：
  - `toolName`、`callId`、`argsRef`、`preStateHashes: { [path: string]: string }` —— 写工具调用前对每个目标路径计算 sha256；只读工具该字段为空对象。
  - `idempotencyClass`：`read_only` / `idempotent_write` / `non_idempotent`（如 `notify_bound_channel`、`bash` 默认归 `non_idempotent`，可在 tool descriptor 中提升为 `idempotent_write`）。
- 崩溃后下一任 Executor 加载 events.jsonl 重建：
  1. 找最后一条 `tool_call`，若已有同 `callId` 的 `tool_result` → 跳过，进入下一步推理。
  2. 否则视为 in-flight，按 `idempotencyClass` 处理：
     - `read_only`：直接重做，无需校验。
     - `idempotent_write`：对每个 `preStateHashes[path]` 重新计算当前 sha256；若全部一致则重做（写入未发生），任何一个不一致则跳过该 tool call 并写 `tool_call_skipped{reason: "preStateHashMismatch"}` 事件。
     - `non_idempotent`：直接 `task.status = blocked`，写 `executor_blocked{reason: "non_idempotent_tool_in_flight", callId}`，等用户在客户端选择"重试 / 跳过 / 取消"。
- in-flight 检测必须在 Executor 进入新 loop 之前完成；不允许跳过。该流程构成验收标准 11 的实现基础。

### 17.5 TaskRetryState schema 迁移（phase-003 v003 新增）

```
fn migrate_task_retry_state() -> MigrationReport:
  on bot-runtime startup, after step 7 stale lock handling, before step 8 fiber start:
    let migrated = 0
    let failed = 0
    for each task_dir in tasks/<task-id>/:
      let task = read_json(task_dir + "task.json")
      if task.schemaVersion >= 2 and task.retry is present:
        continue                                 # already migrated
      try:
        # 字段映射：旧 budget 字段被允许保留以避免对其它代码路径的破坏，retry 是新一等记录
        new_retry = {
          attemptCount: task.budget?.attemptCount ?? 0,
          maxRetries: task.budget?.maxRetries ?? 2,
          failureClass: null,
          lastFailureAt: null,
          lastFailureReason: null,
          nextRetryAt: null,
          lastEventId: null,
        }
        # 单 task 写入是文件级原子（write to .tmp + rename），不需要分布式锁
        atomic_write(task_dir + "task.json", task with {
          retry: new_retry,
          schemaVersion: 2,
          updatedAt: now()
        })
        append_event(task_dir + "events.jsonl", {
          kind: "task_schema_migrated",
          taskId: task.id,
          fromVersion: 1, toVersion: 2,
          migratedFields: ["retry", "schemaVersion"],
          at: now(),
        })
        metric_inc("task_schema_migration_total", { fromVersion: 1, toVersion: 2 })
        migrated += 1
      catch err:
        # 不阻塞启动；保留原 task.json，等下一轮迁移
        append_event(task_dir + "events.jsonl", {
          kind: "task_schema_migration_failed",
          taskId: task.id,
          fromVersion: 1, toVersion: 2,
          errorClass: classify(err),
          at: now(),
        })
        metric_inc("task_schema_migration_failed_total", { errorClass: classify(err) })
        failed += 1
    return MigrationReport { migrated, failed }
```

合同：

- 迁移脚本是幂等的：第二次启动时所有 schemaVersion=2 task 直接跳过；只对仍是 schemaVersion=1 的 task 重做。
- master §4.7.1 重试调度器在每轮扫描前检查 `task.schemaVersion`：< 2 时跳过该 task（不写 retry 事件、不变更状态），由迁移脚本下一轮处理。这避免在迁移未完成时把未带 retry 的 task 误重试。
- failed 迁移不阻塞 runtime 启动：runtime 仍正常服务，failed task 在下一轮迁移再尝试，运维通过 `task_schema_migration_failed_total` 监控。

### 17.4 双重确认幂等

- confirmation 携带 nonce + 状态机检查；已 confirmed 状态忽略二次 confirm。
- 同一 webhook event id 重复投递时，inbound 幂等保证只产生一次 `GuardDecision`。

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
- 后续要做 trust：增加 CriticalNodePolicy `kind: skill, action: require_approval` 即可。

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
  - `task_created_total` / `task_confirmed_total` / `task_completed_total` / `task_failed_total` / `task_cancelled_total`。
  - `task_retry_scheduled_total`（labeled by `failureClass`）。v011 取代 baseline-v001 的合并版 `task_retry_total`，准确区分调度发生与未发生。
  - `task_retry_exhausted_total`（labeled by `failureClass`、`reason=max_retries|non_transient`）。v011 新增。
  - `task_manual_retry_total`（labeled by `requestedByUserId`）。v011 新增；与自动重试分开统计。
  - `task_state_transition_blocked_total`（labeled by `from`、`to`、`attemptedActor`）。v011 新增。
  - `retry_scheduler_lock_stolen_total`（labeled by `previousHolder`）。v014 新增；监控双 master 切换。
  - `retry_scheduler_lock_reclaimed_total`（labeled by `cause=stale_lease|orphan_holder`）。phase-003 v002 新增；区分启动期回收路径与运行期 lease 抢占。
  - `retry_scheduler_lock_stale_files`（gauge）。phase-003 v002 新增；监控 `state/_locks/retry-scheduler.lock.stale.*` 数量，> 5 时触发清理告警。
  - `task_schema_migration_total`（labeled by `fromVersion`、`toVersion`）。phase-003 v003 新增；统计每次启动迁移的 task 数量，可在版本升级窗口内观察迁移波。
  - `task_schema_migration_failed_total`（labeled by `errorClass=io_error|schema_invalid|concurrent_write`）。phase-003 v003 新增；监控迁移失败的 task 数与原因，> 0 时阻塞下一次部署。
  - `retry_scheduler_lag_ms`（gauge）。v014 新增；fiber heartbeat 与当前时间差。
  - `retry_scheduler_replay_corrected_total`。v014 新增；重启回放修复 task_retry_scheduled-but-not-persisted 的次数。
  - `task_retry_classification_warning_total`（labeled by `taskId`）。v014 新增；误标 failureClass 风暴诊断。
  - `runtime_shutdown_total`（labeled by `role=master|worker|hybrid`、`reason=signal|timeout`）。v014 新增；graceful 退出可观测。
  - `task_blocked_total`（labeled by `blockedReason`）。phase-003 v001 新增；按四枚举聚合阻塞分布。
  - `task_block_resolution_total`（labeled by `blockedReason`、`action=retry|skip|cancel`）。phase-003 v001 新增；验证三动作面板用户决策路径是否被使用。
  - `executor_active_count`（gauge）。
  - `guard_short_circuit_ratio`（counter / counter）。
  - `critical_node_hit_total`（labeled by policy）。
  - `tool_call_duration_ms`（histogram, labeled by tool）。
  - `tool_call_skipped_total`（labeled by `reason=preStateHashMismatch|non_idempotent|...`）。
  - `task_list_repair_total`（v002 新增；重启扫描修复 TaskList 与磁盘不一致的次数）。
  - `artifact_consistency_warning_total`（v002 新增；ArtifactRecord 与磁盘文件实体不一致计数，labeled by `kind=missing|extra|sha256_mismatch`）。
  - `skills_load_error_total`（v002 新增；按 `field` 维度标注失败原因）。
- **审计文件**：`guard-decisions.jsonl` + `events.jsonl` + `task.json` 的版本历史 + `state/_diagnostics/skills.jsonl` + `change-records/<id>.json` 共同构成审计依据。

---

## 20. 测试与评测策略

### 20.1 单元 / 集成

- 数据模型 schema validation：100% 覆盖；针对 v001 新增的 TaskList / ChangeRecord / ArtifactRecord / SkillManifest，每个 schema 至少 1 条正样本通过、每个必填字段至少 1 条缺失负样本被拒绝、每个枚举字段（如 `ArtifactRecord.status`、`SkillManifest.riskClass`）覆盖越界负样本。
- 文件系统状态库 read / write / index：覆盖正常 + 并发 + 部分写入；新增"TaskList 与 `tasks/` 子目录一致性"用例（缺 task / 多 task / 顺序错乱）必须触发 `task_list_repair`。
- ArtifactRecord 一致性扫描：构造 `missing` / `extra` / `sha256_mismatch` 三类故障，断言 `artifact_consistency_warning` 事件按 `kind` 区分写出。
- ChannelProvider 接口：每个 provider 必须有正常 + 错误 + 幂等 + 限流测试。
- 状态机：v011 §9.1 中每条边都必须有测试；额外覆盖：
  - `failed → queued` 自动路径仅在 `failureClass="transient_error"` 且 `attemptCount < maxRetries` 且 `now >= nextRetryAt` 同时成立时触发；否则吸收并写 `task_retry_exhausted` 或 `task_state_transition_blocked`。
  - 给定 `failureClass="assertion_error" / "permission_error" / "user_cancelled"` 的失败任务，断言 master 不调用 requeue、`attemptCount` 不增长、不写 `task_retry_scheduled`。
  - `attemptCount = maxRetries` 边界：第 maxRetries 次失败必须写 `task_retry_exhausted{reason: "max_retries"}` 并保持 `failed`。
  - 用户显式重试：`task_manual_retry_requested` 必须把 `attemptCount` 重置为 0、清空 `failureClass / nextRetryAt`，与自动重试不复用 retry 配额。
  - `completed` / `cancelled` 接收任意转移请求时必须写 `task_state_transition_blocked` 并保持原状态。
  - `non_idempotent` 工具崩溃恢复时必须从 `running` 转入 `blocked` 并暴露给客户端。
- TaskRetryState schema：每个字段必须有正样本与缺失负样本；`failureClass` 越界、`maxRetries < 0`、`attemptCount > maxRetries` 必须被 schema validator 拒绝。
- 退避调度：构造一个 transient_error 任务连续失败 3 次，断言 `nextRetryAt` 退避序列等于 30s / 120s / 300s（容差 ±2s）；第 3 次失败必须写 `task_retry_exhausted`。
- 重试调度器（v012）：fake clock 触发轮询周期，断言：
  1. 单 task 在 `now < nextRetryAt` 时不被 requeue；越过 `nextRetryAt` 的下一轮被 requeue 且事件先于状态翻转。
  2. 多 task 候选按 `nextRetryAt` 升序处理；同一时间窗口内老任务优先 requeue。
  3. 事件 append 失败时 task.status 不能翻；事件成功且 task.status 翻转失败时下次轮询能恢复（用 `lastEventId` 幂等去重）。
  4. 多 master 模拟：两个 fiber 抢 `state/_locks/retry-scheduler.lock`，断言只有一个 fiber 写 `task_retry_scheduled`，另一个空跑。
- 用户手动重试 API（v012）：`POST /api/tasks/{id}/retry` 在 `failureClass=assertion_error` 时仍可成功；断言 `attemptCount` 重置为 0、新事件 `task_manual_retry_requested` 写入。
- 锁租约抢占（v014）：mock 两个 master fencing token A=1 / B=2，A 持锁但卡在 fiber，到期后 B 抢锁；断言 `retry_scheduler_lock_stolen` 事件写入、A 检测到 fencing token 落后后立即停止写 `task_retry_scheduled`。
- graceful shutdown（v014）：master 收到 SIGTERM 时正在写第 3 个 `task_retry_scheduled`；断言所有 3 个任务都 persist 到 queued、`runtime_shutdown{reason: "signal"}` 写入、lock 释放，整体耗时 < `RUNTIME_RETRY_SHUTDOWN_TIMEOUT_MS`。
- 误标 failureClass 诊断（v014）：构造一个任务两次 transient_error 重试，第一次 reason 是 "lease expired"，第二次是 "schema validation failed"；断言 Jaccard similarity < 0.5、`task_retry_classification_warning` 事件写入、metric 加一。
- replay 修复（v014）：模拟"已写 task_retry_scheduled 但 task.json 未翻 queued"的崩溃，新 master 启动后断言能从事件流回放修复，并写 `retry_scheduler_replay_corrected_total += 1`。
- blockedReason 一致性（phase-003 v001）：构造每条 `failed/blocked` 转移路径，断言 `task.blockedReason` 与触发原因匹配（transient_error + retry 未到 → `retry_pending`；max_retries / 非 transient → `retry_exhausted`；ask_clarification → `awaiting_user_action`；§17.3 `non_idempotent` → `non_idempotent_tool_in_flight`）；缺失时必须写 `task_state_transition_blocked{reason: "missing_blocked_reason"}`。
- task_blocked 事件 payload（phase-003 v001）：每个 blockedReason 必须给出对应的 `suggestedActions`（`retry_exhausted` → `["cancel"]`；`retry_pending` → `["cancel"]`；`awaiting_user_action` / `non_idempotent_tool_in_flight` → `["retry","skip","cancel"]`）；客户端断言 SSE custom 事件按上述映射启用按钮。
- 三动作 API（phase-003 v001）：`POST /api/tasks/{id}/skip`、`POST /api/tasks/{id}/cancel` 与现有 `POST /api/tasks/{id}/retry` 在 server 端必须先写 `task_block_resolved` 再翻状态；断言 `task_block_resolution_total` 三 label 各自有非零计数。
- stale 锁清理（phase-003 v002）：fake clock 推进让 `state/_locks/retry-scheduler.lock.leaseExpireAt < now`，启动新 runtime；断言：
  1. 原 lock 文件被 rename 为 `retry-scheduler.lock.stale.<oldFencingToken>`，文件实体保留可读。
  2. `runtime.jsonl` 写 `retry_scheduler_lock_reclaimed{cause: "stale_lease"}` 一条。
  3. `events.jsonl` 写 `retry_scheduler_lock_stolen` 一条（cause 字段不重复）。
  4. `retry_scheduler_lock_reclaimed_total{cause="stale_lease"} += 1`，`retry_scheduler_lock_stale_files` gauge += 1。
  5. 新 runtime 持有新 lock 文件 `state/_locks/retry-scheduler.lock`，fencingToken 严格大于 stale 文件中的旧 token。
- cancel × retry race（phase-003 v007）：mock 一个 transient_error 失败 task（lastFailureAt=t1），写 cancel 信号到 control.json（lastUserSignalAt=t2 > t1）；fake clock 推进过 nextRetryAt；断言 master 不调度、`task_retry_skipped{reason: user_cancel_supersedes}` 一条、task.status 仍 failed（直到 cancel 路径异步翻 cancelled）；对照组：lastUserSignalAt=t0 < t1 时 master 正常 requeue。
- pause × retry race（phase-003 v007）：同上，lastUserSignalKind=pause；断言 `task_retry_skipped{reason: user_pause_active}`；resume 后下一轮调度恢复。
- TaskRetryState schema 迁移（phase-003 v003）：构造一个 baseline-v001 风格的 `task.json`（无 retry 字段、无 schemaVersion，`budget.maxRetries=3`、`budget.attemptCount=1`）。启动新 runtime，断言：
  1. `task.json` 现在包含 `retry: { attemptCount: 1, maxRetries: 3, ...其它 null }` 与 `schemaVersion: 2`；
  2. 该 task `events.jsonl` 写一条 `task_schema_migrated{fromVersion: 1, toVersion: 2, migratedFields: ["retry", "schemaVersion"]}`；
  3. `task_schema_migration_total{fromVersion: 1, toVersion: 2} += 1`；
  4. 第二次启动同一 runtime 时该 task 不再被迁移（脚本幂等），`task_schema_migration_total` 不增长；
  5. 注入 IO 失败：mock `atomic_write` 抛 `EACCES`，断言 `task_schema_migration_failed{errorClass: "io_error"}` 写入、metric `task_schema_migration_failed_total += 1`，runtime 启动不阻塞，task 仍是 schemaVersion=1；
  6. master 调度器在 schemaVersion=1 task 上的扫描必须跳过（不写 retry 事件、不变更状态）。

### 20.2 端到端（E2E）

- 用 mock 飞书 webhook 触发完整 inbound → guard → confirm → execute → outbound 流。
- runtime 重启恢复测试：注入"杀进程"后启动新进程，断言 task 继续。
- **kill-9 retry recovery 剧本**（phase-003 v005 新增，6 步），覆盖 master 在写完 `task_retry_scheduled` 但未翻 task.status 时被 kill -9 的崩溃窗口：

  | 步 | 动作 | 断言 |
  |---|---|---|
  | 1 | 启动 master，注入一个 transient_error 失败任务，让 fiber 写 `task_retry_scheduled{attemptCount=1, nextRetryAt=now+30s}` 但中断 task.json 写入；fake clock 推进过 nextRetryAt | events.jsonl 含 `task_retry_scheduled`；task.status 仍 `failed` |
  | 2 | 对 master 进程发 `kill -9`（不走 SIGTERM 路径） | master 退出；不写 `runtime_shutdown` |
  | 3 | 启动新 master（使用相同 runtimeId 工作区） | §17.2 step 7 处理 stale lock：rename `.stale.<token>`、写 `retry_scheduler_lock_reclaimed{cause: stale_lease}` 与 `retry_scheduler_lock_stolen` |
  | 4 | 新 master fiber 启动后回放最近 `task_retry_scheduled`，发现 task.status 仍 `failed` | replay 路径执行 `persist(task.status=queued)`；写 `retry_scheduler_replay_corrected_total += 1`；不写第二条 `task_retry_scheduled`（lastEventId 幂等去重） |
  | 5 | worker 接管 task，重做 in-flight 工具，task.status 翻 `running → completed` | 验收 11 in-flight 流程；events.jsonl 含 `executor_finished{outcome: completed}` |
  | 6 | 全程 wall-clock 计时：从 step 2 kill -9 到 step 5 completed | < 90000 ms（90s）；超时 fail，CI 阻塞发布 |

  剧本在 CI 中作为 `e2e/retry_kill9_recovery.spec.ts`（或等价框架）实现，独立于 §20.2.1 单元矩阵；运行时 mock fake clock 与 SIGKILL 注入器。

### 20.3 Agent eval（必须）

三条关键路径强制覆盖：

1. **MessageGuard eval**：固定 200 条消息样本（含模糊确认、无关闲聊、变更请求、查询进度等），LLM 输出与人工标注的 intent 一致率 ≥ 90%；intent 维度 micro-F1 ≥ 0.85；低于阈值时阻塞发布并回归 prompt / few-shot。
2. **TaskConfirmation eval**：模拟 50 条候选 task draft，验证 owner 用户的"确认 / 拒绝 / 修改"信号驱动状态机；owner 与非 owner 的"确认信号"分别 ≥ 95% 与 0% 进入正式确认门禁。
3. **PlanRevision eval**：模拟 30 个变更场景（小修、大改、推倒重来），断言每条变更产生 `ChangeRecord`、新 `PlanRevision`，且旧 ArtifactRecord 的 `status` 全部转 `archived`、对应 `archivedArtifactPaths` 与磁盘 `_archive/<rev>/` 一一对齐。

eval 用 deer-flow 的 evals 模式参考；结果落 `tests/evals/results/<date>/`，每次运行写入 `summary.json`（pass / fail / metrics），失败时上抛 CI。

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
| 重试调度器轮询 | `RUNTIME_RETRY_POLL_MS` 默认 5000；锁路径 `state/_locks/retry-scheduler.lock`，lease 60s；候选按 `nextRetryAt` 升序处理（v012） |
| 用户手动重试 API | `POST /api/tasks/{id}/retry`，写 `task_manual_retry_requested` 后重置 `task.retry.attemptCount=0`、`failureClass=null`、`nextRetryAt=null`，再翻 `failed → queued`（v012） |
| 重试调度器锁字段 | `state/_locks/retry-scheduler.lock` 文件 JSON：`{lockHolderRuntimeId, acquiredAt, leaseExpireAt, fencingToken}`，lease 默认 60s（v014） |
| 重试调度器 graceful shutdown | `RUNTIME_RETRY_SHUTDOWN_TIMEOUT_MS=30000`；超时强制退出并把 lock 文件标记 stale（v014） |
| failureClass 误标诊断 | 连续 2 次 transient_error 重试且 `lastFailureReason` Jaccard token similarity < 0.5 时写 `task_retry_classification_warning`（v014） |
| retry replay 深度 | `RUNTIME_RETRY_REPLAY_DEPTH=100`：fiber 启动时回放最近 100 条 `task_retry_scheduled`，对 task.retry.lastEventId 不匹配的执行 persist(queued)（phase-003 v005） |
| kill-9 retry e2e SLA | 端到端 90s（90000 ms）：从 SIGKILL 到 task=completed 的 wall-clock 上限，由 §20.2 剧本断言（phase-003 v005） |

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
- User / Thread / TaskList / Task / Plan / PlanRevision / ChangeRecord / ArtifactRecord / SkillManifest / GuardDecision / ChannelConfig / ChannelBinding / CriticalNodePolicy 数据模型。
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
- （phase-003 v007 显式收紧）retry 机制扩展项 — 任何一项都需开新 RFC，不在 v1：
  - 多机 standby master + fencingToken HA 部署。
  - 独立 RetryPolicy（per-skill / per-task override）。
  - SLA budget split（把 retry 时间从 task budget 拆出来计算）。
  - retry 跨 subagent 深度 ≥ 2 传播。
  - retry storm 自动节流 / circuit breaker（v008 hypothesis，v007 不引入）。
  - per-tenant retry 配额、retry 任务数据库审计、retry 跨 thread 共享 quota。

v1 的 retry 约束清单（白名单视图）— 仅以下行为允许出现在 phase-003 任何版本：

1. 单机 hybrid master + 单写者锁（`state/_locks/retry-scheduler.lock`）。
2. transient_error 自动重试，attemptCount ≤ 2，退避 30s/120s/300s。
3. 用户显式重试（API / 客户端按钮）重置 attemptCount。
4. cancel / pause 信号优先于 retry（v007 §9.1）。
5. blockedReason 四枚举展示给客户端（v001）。
6. stale lock 启动期清理（v002 §17.2 step 7）。
7. schemaVersion 守门 + 一次性迁移脚本（v003 §17.5）。
8. kill-9 e2e 90s SLA（v005 §20.2）。
9. 与之相关的 §19 metric 与 §10.1 验收。

任何超出该清单的 retry 行为都属于 v2 / 后续 RFC。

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

#### 23.2.7 v001 引入的数据完整性失败模式（v002 新增）

引入 TaskList / ChangeRecord / ArtifactRecord / SkillManifest 后，新增 4 类失败模式必须被监控与回归：

- TaskList 与 `tasks/` 子目录漂移：进程崩溃在写 `task-list.json` 与建 task 子目录之间会出现"目录有 task / list 没记录"或反之。重启扫描必须触发 `task_list_repair`，并通过验收 18 兜底。
- ChangeRecord append-only 写失败：磁盘满或权限异常导致 ChangeRecord 写不进去时，必须把 task 置 `blocked` 并阻断 PlanRevision 生效，避免出现"变更已应用但无审计"。
- ArtifactRecord 与文件实体不一致：归档过程中文件移动失败、外部修改 outputs 目录、sha256 漂移；用 `artifact_consistency_warning` 暴露给运维与客户端。
- SkillManifest 校验风暴：单个 skill 元数据写错可能误报多类失败；frontmatter 校验必须按 skill 文件粒度独立失败，不影响其它 skill 加载。

#### 23.2.8a 重试调度器引入的新失败模式（v014）

v011/v012 把 `failed → queued` 的失败重试合同从注释升格为带状态、退避、单写者锁的服务后，新增了五类与 retry 调度器相关的失败模式，必须显式监控并具备恢复路径：

- **scheduler 锁租约过期但 fiber 仍存活**：v012 §4.7.1 中 `state/_locks/retry-scheduler.lock` 的 lease 默认 60s。GC 暂停、磁盘抖动、长 syscall 都可能让旧 master 持锁但 fiber 卡住；新 master 启动时按 `now > leaseExpireAt` 抢锁后写 `retry_scheduler_lock_stolen{previousHolder, currentHolder, fencingToken}` 事件，原 fiber 检测到自己 fencing token 落后必须立即停止写 `task_retry_scheduled` 事件并退出，避免双 master 同时 requeue。
- **调度器 fiber stall**：fiber 卡在某次 `persist(task)` 上时整个 retry 路径会停摆。增加 `retry_scheduler_heartbeat_at` 字段（每轮扫描结束写时间戳）；监控指标 `retry_scheduler_lag_ms`（now - heartbeat）>= 30s 时升级告警。
- **append `task_retry_scheduled` 成功但 task.json 翻状态失败**：v012 §4.7.1 用 `lastEventId` 幂等去重，但需要在每次 fiber 启动时回放最近一条 `task_retry_scheduled`，确认对应任务已经处于 `queued`，否则重新执行 persist。指标 `retry_scheduler_replay_corrected_total` 暴露此恢复次数。
- **误标 failureClass**：assertion_error 被 Executor 误标为 transient_error 会持续重试直到 maxRetries 用完，浪费预算。v014 引入诊断：连续两次 transient_error 重试且 `lastFailureReason` 文本相似度 < 0.5（用 simple Jaccard token similarity）时写 `task_retry_classification_warning` 事件，运营从 `task_retry_classification_warning_total` 看到风暴；不自动改判，由人工把 failureClass 升级为 assertion_error。
- **graceful shutdown 中途异常**：master 进程收到 SIGTERM 时如果尚有未完成的 `task_retry_scheduled` 写入，必须先完成那一轮事件 + 状态翻转才释放锁，超过 `RUNTIME_RETRY_SHUTDOWN_TIMEOUT_MS`（默认 30000）后强制退出，并把 lock 文件标记 stale 让下一任 master 清理。

每条失败模式必须在 §19 指标列表中各自暴露至少一个 counter / gauge：`retry_scheduler_lock_stolen_total / retry_scheduler_lag_ms / retry_scheduler_replay_corrected_total / task_retry_classification_warning_total / runtime_shutdown_total{role}`，作为下一阶段评测的可观测锚点。

#### 23.2.8b 客户端阻塞可视化失败模式（phase-003 v001）

`Task.blockedReason` 引入后，客户端动作面板成为新的运行时合同。新增 2 类失败模式：

- **blockedReason 缺失**：开发者把 `task.status` 翻成 `blocked / failed` 时忘了同步设 `blockedReason`，客户端面板会显示"未知阻塞原因"，导致用户既不能 retry 也不能 cancel。schema validator 在写 task.json 时必须强制 `(status ∈ {blocked, failed}) ⇒ blockedReason != null`，违反时拒绝写入并写 `task_state_transition_blocked{reason: "missing_blocked_reason"}`，由验收 31 兜底。
- **suggestedActions 与 blockedReason 不一致**：服务端写 `task_blocked` 事件时 `suggestedActions` 与 §16 客户端契约的映射表必须严格对齐，否则客户端按钮会出现"用户能点 retry 但 server 拒绝"的错觉。建议把映射表抽成共享常量并在 server 与 client 两端用同一份 schema 校验。
- 指标兜底：`task_blocked_total{blockedReason}` 与 `task_block_resolution_total{blockedReason, action}` 暴露在 §19；运营若发现 `awaiting_user_action / non_idempotent_tool_in_flight` 长时间无 resolution，说明客户端三动作面板未生效，需要回归。

#### 23.2.8c 运行时崩溃中途 retry 状态丢失（phase-003 v005）

master 在写完 `task_retry_scheduled` 事件但未完成 task.json 状态翻转时被 SIGKILL（OOM、容器终止、`kill -9`）会出现"事件流领先状态"的窗口。如果新 master 启动后不回放这条事件就直接调度，下列三种事故会发生：

- **重试丢失**：task 永远停留在 `failed`，用户看不到 retry 进度，且 metric `task_retry_scheduled_total` 已经 +1，监控误认为 retry 成功。
- **重复 requeue**：新 master 误以为没有 retry 事件，再写一条 `task_retry_scheduled`；attemptCount 会被算两次，maxRetries 提前用尽。
- **lock 漂移**：如果 stale lock 处理（§17.2 step 7）没在 fiber 启动前完成，新 master 会和 stale lock 持有者并存。

恢复路径（v005 e2e 剧本与 §20.1 replay 测试合并验证）：

1. §17.2 step 7 在 fiber 启动前 reclaim stale lock，新 master 持锁。
2. fiber 启动时回放最近 N 条 `task_retry_scheduled`（N 默认 100，由 `RUNTIME_RETRY_REPLAY_DEPTH` 配置）；对每条事件查 `task.json.retry.lastEventId`，若不匹配则执行 persist(task.status=queued)。
3. 写 `retry_scheduler_replay_corrected_total += 1`；不写第二条 `task_retry_scheduled`（lastEventId 幂等去重）。
4. 90s 内必须走完整路径，由 e2e 剧本（§20.2 kill-9 retry recovery）兜底。

新风险条目对应的指标已经在 v014 引入（`retry_scheduler_replay_corrected_total`），不新增 metric；本风险条目把"v014 引入指标 + v005 端到端剧本 + §17.5 迁移脚本"三处证据串成 retry 故障链路风险图。

#### 23.2.8 高自治默认下的安全边界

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
