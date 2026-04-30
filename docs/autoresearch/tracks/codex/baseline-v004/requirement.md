# AI 自动工作流系统需求文档

版本：0.5-twin-track-baseline
日期：2026-04-28
状态：双子星螺旋式迭代基线

---

## 0. 阅读指南

- 第 1–3 章：背景、定位、参考边界。
- 第 4 章：核心概念（User/Thread/Task/Plan/Skill/Channel/MessageGuard/CriticalNode）。
- 第 5 章：核心工作流（消息进入、生成任务、执行、变更、关键节点、完成）。
- 第 6 章：产品规则（身份、自治、确认、并发、变更、绑定、消息守卫）。
- 第 7 章：客户端要求。
- 第 8 章：持久化要求。
- 第 9 章：非目标。
- 第 10 章：第一版验收标准与落地范围。

---

## 1. 背景与目标

本系统目标是创建一个具备"AI 员工 / AI 同事"体验的自动工作流系统，而不是远程调用一个一次性 vibe coding 工具。

系统由客户端和服务器端组成：

- 客户端负责对话展示、任务查看、过程可视化和人工确认。
- 服务器端核心为 `bot-runtime`，按角色配置（master / worker / hybrid）切分调度面与执行面。
- `bot-runtime` 不是单纯的 worker 进程，而是带有工作区、上下文、任务、计划、技能和远程沟通能力的智能化机器人宿主。

用户通过连续对话提出需求，系统通过消息守卫识别意图，形成待确认的 task 与 plan。仅在用户确认后，task 才进入正式 TaskList 并由 bot-runtime 开始执行。任务确认后 AI 员工自主推进，仅在关键节点和结果确认时回到用户。

---

## 2. 参考项目边界

仓库外目录 `/Users/phoenix/code/` 下三个项目作为参考，不作为本需求直接改造对象：

- `claude-code-analysis/`：Claude Code 的 agent loop、tool 协议、subagent、multi-agent、skills、context、session、message guard、安全与持久化机制。
- `deer-flow/`：客户端产品形态、workspace、thread、agent、task、artifact、middleware pipeline、可视化与应用层组织方式。
- `xuedian/servers/bot-runtime`：文件系统持久化、飞书 channel、消息入口、绑定、异步出站 job、Guardian 与 `apps/chat` 的飞书配置客户端能力。

参考方式：吸收已经验证过的架构模式与原子能力；对涉及"AI 员工"独特语义（任务确认、计划变更、消息守卫、通用 channel 抽象）的部分自研。

---

## 3. 产品定位

系统呈现"AI 员工"的工作方式，核心体验包括：

- 有自己的工作区，而不是每次临时启动。
- 有持续上下文，能记住一个 thread 内的任务、计划、沟通记录与产物。
- 能理解模糊需求，并主动澄清、拆解、规划。
- 能维护任务列表、当前任务和每个任务的执行计划。
- 能在计划确认后开始执行，不擅自启动未确认工作。
- 任务确认后高度自主，仅在关键节点拦截人工。
- 能在执行中汇报进度、阻塞点、风险与下一步。
- 能处理任务或计划变更，并保留变更记录。
- 能接入远程沟通渠道（飞书优先），并把渠道作为可插拔能力，飞书只是第一种 ChannelProvider。
- 能被 prompt、skills 与基础能力配置影响，形成稳定的工作风格与能力边界。

---

## 4. 核心概念

### 4.1 User

`User` 是身份与权限的主体（v1 单层身份模型）。

- threads / tasks / plans 都有 `ownerUserId`。
- 飞书 / Slack 等外部通道的发件人通过 `User.channelIdentities` 映射到系统 User。
- v1 不引入 Org / Tenant / Workspace；不实现 RBAC；API 用 `Authorization: Bearer <user-token>`。

### 4.2 Thread

`thread` 是对话、任务、计划、上下文与远程绑定的核心容器。

一个 thread 负责保护自己的上下文，避免不同群聊、不同任务、不同用户意图互相污染。

thread 维护：

- 对话消息（transcript）。
- TaskList（已确认任务清单）。
- active task（当前正在沟通或执行的任务，至多 1 个）。
- 草稿 task / 草稿 plan。
- thread 级上下文（背景、摘要、记忆）。
- 任务相关文件与产物索引。
- 多个远程沟通渠道绑定（跨 provider 也允许）。

群聊默认对应一个 thread。飞书 bot 私聊或其他入口也可以根据关联规则映射到 thread。

### 4.2.1 TaskList

`TaskList` 是 thread 内已确认任务的唯一权威清单，不是 UI todo，也不是 executor 的 step 列表。

TaskList 必须满足：

- 每个 thread 恰好有一个 TaskList。
- TaskList 只包含已经通过 owner 确认门禁的 task。
- TaskList 内 `taskIds` 按 `confirmedAt` 追加排序；用户没有显式重排能力时，该顺序稳定不变。
- `activeTaskId` 最多一个，并且必须指向 TaskList 内的 task。
- 不允许同一个 `taskId` 在同一 TaskList 中重复出现。
- 调度器只能从 TaskList 投影可执行视图，不得维护第二份持久 TaskQueue。
- completed / failed / cancelled task 默认折叠展示，但仍保留在 TaskList 历史中，便于审计和恢复。

TaskList 变化必须写入 `task_list_changed` 事件，至少记录：新增 / 移除 / 激活 / 完成 / 取消、变更前后 `activeTaskId`、触发来源消息或系统动作。

TaskList 修复要求：

- runtime 启动时必须比较 `task-list.json`、`tasks/<task-id>/task.json` 和 `task_list_changed` 事件投影。
- 如果 `task-list.json` 缺少已确认 task，但 task 文件存在且确认信息完整，系统必须补入 TaskList 并写 `task_list_repair` 事件。
- 如果 TaskList 包含不存在的 task，系统必须从 active 投影中移除该 id，并在诊断记录中保留 before / after 快照。
- 如果 TaskList 顺序和 `confirmedAt` / `task_list_changed` 事件冲突，优先使用 append-only 事件顺序；事件缺失时退回 `confirmedAt`。
- 修复不得把 draft task 加入 TaskList，不得恢复 terminal task 为 running。
- 每次修复必须写入 `_diagnostics/task-list-repairs.jsonl`，记录 before / after、原因、修复策略和受影响 task ids。

### 4.3 Task

`task` 是用户确认后的工作单元。

task 至少包含：

- `id`、`threadId`、`ownerUserId`、`confirmedByUserId`。
- `confirmedAt`（确认成功时间，用于 TaskList 修复时的排序回退）。
- 标题、描述、来源消息。
- 当前状态（见 6.6）。
- 当前 plan id 与 active plan revision id。
- 历史 plan revision 列表。
- 执行 runtime / executor id。
- 产物列表、变更记录。
- 错误和阻塞信息。
- 预算（最长执行时长、token 上限、subagent 上限、成本上限）。
- 使用量账本（模型 token、工具调用估算、subagent 次数、成本估算）。

失败重试要求：

- `failed -> queued` 只能由 master 调度器触发，用户不能直接把 failed task 改回 queued。
- 仅 `failureClass=transient_error` 可自动重试；`assertion_error`、`permission_error`、`user_cancelled` 不得自动重试。
- 重试必须满足 `attemptCount < maxRetries`，默认 `maxRetries=2`。
- 每次重试前必须设置 `nextRetryAt`，使用指数退避：30s、120s、300s，之后封顶 300s。
- 重试时必须写 `task_retry_scheduled` 事件；达到上限时写 `task_retry_exhausted` 事件。
- 重试不得绕过 task / plan 确认门禁，不得改变 owner、plan revision 或 TaskList 顺序。
- token / cost / subagent / time 预算必须从 append-only usage ledger 投影；预计下一次消耗会超限时，必须先写 `usage_budget_exceeded` 并评估 `CriticalNodePolicy.kind="budget_overflow"`。

### 4.3.1 ChangeRecord

`ChangeRecord` 是 task 变更历史的 append-only 记录，用于回答"用户何时要求改了什么、系统如何响应、旧 plan 与旧产物在哪里"。

每条 ChangeRecord 至少包含：

- `id`、`threadId`、`taskId`、`ownerUserId`。
- `sourceMessageId` 与 `guardDecisionId`。
- `kind`：`task_update` / `plan_update` / `scope_change` / `recovery_rewrite`。
- `previousPlanRevisionId`、`newPlanRevisionId`。
- `archivedArtifactIds`。
- `summary`、`createdAt`。

ChangeRecord 一旦写入不得修改；后续修正通过追加新记录完成。

### 4.3.2 ArtifactRecord

`ArtifactRecord` 是产物索引，不复制文件本体。它负责把用户可见产物、active plan revision 与归档历史关联起来。

每条 ArtifactRecord 至少包含：

- `id`、`threadId`、`taskId`、`planRevisionId`。
- `path`（必须位于 `tasks/<task-id>/user-data/outputs/` 或 `_archive/<revision-id>/` 下）。
- `displayName`、`mediaType`、`sha256`、`sizeBytes`。
- `status`：`active` / `archived` / `deleted`。
- `createdByEventId`、`createdAt`、`archivedAt?`。

客户端 artifact panel 只能展示 `status=active` 且路径在 `outputs/` 下的记录；历史面板可展示 archived 记录。

### 4.3.3 UploadRecord

`UploadRecord` 是用户输入文件索引，不属于 ArtifactRecord。Upload 只表示用户提供的输入，Artifact 只表示 Executor 产出的可展示结果。

每条 UploadRecord 至少包含：

- `id`、`threadId`、`taskId?`、`uploadedByUserId`。
- `originalName`、`mediaType`、`sha256`、`sizeBytes`。
- `status`：`quarantined` / `ready` / `rejected` / `cleaned`。
- `path`：必须位于 `user-data/uploads/_quarantine/`、`ready/` 或 `rejected/`。
- `validationReason?`、`createdAt`、`readyAt?`、`rejectedAt?`。

Executor 只能读取 `status=ready` 的 upload。把 upload 带入 workspace 时必须显式复制并记录 uploadId；不得把 quarantine / rejected 文件注入 task context。

### 4.4 Plan / PlanRevision

每个 task 都有自己的 plan。plan 描述：

- 任务目标、执行步骤、子任务、当前进度、依赖与阻塞、预期产物。

用户未确认前，plan 只能作为草稿。用户确认后绑定到正式 task 进入执行。

执行中变更时，旧 plan 不被静默覆盖，而是产生新的 `PlanRevision`（v1 全量重写），旧 revision 标记为 `superseded`，旧 artifact 归档可查（详见 6.5）。

### 4.5 Skill

`skill` 是可插拔能力包（不只是工具列表），可包含：

- 人设 / 角色风格、工作流程、领域能力、可用工具说明、执行约束、产物格式、质量标准。

bot-runtime 行为受 prompt 与 skills 共同影响。v1 默认全量加载本地 `skills/public/` 与 `skills/custom/`，仅过 schema 校验，不做 trust list / 沙箱执行。

### 4.6 ChannelProvider（远程沟通）

远程沟通渠道是可插拔能力。`ChannelProvider` 是抽象接口，飞书、Slack、企业微信、邮件、自定义都是其实现。

每个 provider 至少需要：

- 配置管理（启用/禁用、凭据保存与脱敏读取）。
- 入站入口（webhook、长连接或轮询）。
- 入站校验（签名、challenge、时间窗口、来源合法性）。
- 消息归一化（转成统一 `InboundMessage`）。
- 幂等处理（按 provider event id / message id 防止重复）。
- 会话绑定（外部 chat / topic 与 thread 的关联规则）。
- 出站发送（异步 job，不阻塞 runtime loop）。
- 出站记录（记录平台 message id，防止"机器人回复触发循环"）。
- 可观测状态（配置、绑定、job、错误）。

v1 必须实现飞书 provider，覆盖：

- Bot 私聊与群聊。
- webhook URL verification。
- `x-lark-request-*` 签名校验。
- `im.message.receive_v1` 文本消息。
- 长连接作为可选入口。
- 创建群、删除群、发送文本消息。
- 已绑定群中仅在 `@bot` 或回复 bot 消息时路由到业务 thread。

### 4.7 MessageGuard（消息守卫）

消息守卫是进入 runtime 前的意图识别与安全边界。

职责：

- 来源识别、thread 关联、幂等。
- 意图分类：`chat / new_task / task_update / plan_update / confirm_task / confirm_plan / result_accept / result_revision / progress_query / cancel_task / irrelevant`。
- 是否需要生成或修改 task / plan。
- 是否是对当前 task / plan 的确认。
- 防止错误上下文进入 thread。

设计原则（详见 6.7）：

- 来源识别、thread 映射、幂等、确认状态由确定性代码处理。
- 语义意图可由 LLM 辅助，但必须输出结构化 `GuardDecision`。
- 未确认的 task / plan 不能进入正式 TaskList。

### 4.8 CriticalNodePolicy（关键节点）

`CriticalNodePolicy` 是配置化的拦截扩展点，用于在 AI 员工自主推进过程中只在关键时刻拦截人工：

- 匹配维度：`tool` / `skill` / `external_io` / `filesystem` / `budget_overflow` / `out_of_scope`。
- 动作：`require_approval` / `block` / `log_only`。
- 作用域：`global` / `user` / `thread` / `skill`。
- v1 默认空清单，由用户跑起来后按需新增。

详见 6.4 自治原则与 6.8 关键节点机制。

---

## 5. 核心工作流

### 5.1 新消息进入

1. 用户在客户端、飞书 bot 私聊或群聊中发送消息。
2. ChannelIngress 接收并校验，做幂等。
3. 进入消息守卫两阶段判断（详见 6.7）：
   - 阶段 1：确定性规则短路（已绑群非 `@bot`/非回复 bot/非 slash/非 pending confirmation 直接 `ignore`）。
   - 阶段 2：LLM 结构化分类。
4. 命中已有 thread 或创建新 thread，消息追加到 thread 上下文。
5. 守卫结果写入 `guard-decisions.jsonl` 审计文件。

### 5.2 从对话生成任务

1. 用户提出需求。
2. 守卫判断该消息可能形成任务。
3. ThreadLoop 进入沟通和澄清阶段。
4. 系统生成候选 task 与候选 plan（草稿态）。
5. 草稿展示给用户。
6. 仅 owner user（task 发起者本人）可确认；群里其他人发"确认"被识别为 chat / irrelevant。
7. 用户确认后，task 进入 TaskList，状态 = `confirmed`。
8. master 调度时从 TaskList 按规则筛选可执行任务（不维护独立 TaskQueue）。

### 5.3 执行任务

1. master 派 `execute_task` job → worker。
2. worker 启动 Executor 加载 task / plan / context / workspace。
3. Executor 进入 agent loop：
   - 读取当前状态。
   - 推理下一步。
   - 在 skill 选择、skill action 执行、tool 调用前评估 CriticalNodePolicy（命中即拦截 / 阻断 / 仅记录）。
   - 调用工具（含 subagent）。
   - 写入 events.jsonl。
   - 更新 plan step 状态。
4. ThreadLoop 监听 events.jsonl 与客户端流式同步。
5. task 执行产出完成后 Executor 写 task summary 回 thread，长 transcript 不倒灌；ThreadLoop 进入结果验收门禁。

### 5.4 执行中变更

1. 用户发出变更请求。
2. 守卫识别 `task_update` / `plan_update`。
3. ThreadLoop 写 `control.json signal=pause`。
4. Executor 完成当前 tool call → 写 `executor_paused`。
5. ThreadLoop 生成新 `PlanRevision`（full rewrite），旧 active artifact 移入 `outputs/_archive/<oldRevisionId>/`。
6. 走 task / plan 确认门禁（仅 owner user 确认）。
7. 用户确认后 ThreadLoop 写 `control.json signal=revise + revisionId`。
8. Executor 加载新 revision、重置 task ctx → 继续 loop。

### 5.5 关键节点拦截

1. Executor 在 skill 选择、skill action 执行、tool dispatch 前评估 CriticalNodePolicy 列表（global → user → thread → skill）。
2. 命中且 `action=require_approval`：
   - 写 `critical_node_hit` 事件。
   - task.status → `awaiting_critical_node`。
   - 中止本次 skill action 或 tool call。
   - 等 `control.json signal=resume / cancel`。
3. 命中 `action=block`：写事件、跳过本次 skill action 或 tool call、继续 loop。
4. 命中 `action=log_only`：写事件、继续 skill action 或 tool call。

### 5.6 任务完成后

1. Executor 写 `executor_finished{outcome: completed}`。
2. ThreadLoop 向用户汇报 task 结果。
3. task.status 进入 `awaiting_result_acceptance`，thread.status 进入 `waiting_result_acceptance`。
4. 系统询问或等待 owner 确认：
   - 接受结果：写 `task_result_accepted`，task.status 才进入 terminal `completed`。
   - 要求修订：写 `task_result_revision_requested`，进入 PlanRevision 变更流程。
5. 等待结果验收时，该 task 仍是 TaskList active task；调度器不得自动取下一个 task。
6. 非 owner 的接受信号必须作为 chat / irrelevant 处理；等待超时只提醒，不自动 completed。

---

## 6. 产品规则

### 6.1 身份与权限模型

- v1 用 `User` 单层（不引入 Org / Tenant / Workspace）。
- 飞书 `operatorOpenId` → `User.id` 映射通过 `User.channelIdentities` 维护。
- threads / tasks / plans 都有 `ownerUserId`。
- API v1 用简单的 `Authorization: Bearer <user-token>`，token → user 由配置或单点登录服务解析。
- v1 不做 RBAC。

### 6.2 群聊确认权 — 仅发起者本人

- `Task.confirmedByUserId` 必须等于 `Task.ownerUserId`。
- 群聊中其他用户发的"确认"信号被消息守卫识别为 `chat` / `irrelevant`，不进入确认门禁。
- 防止上下文污染与抢夺。

### 6.3 active task 并发 — 严格 1 个

- `Thread.activeTaskId` 是 0..1，不是数组。
- 其余 confirmed 任务在 TaskList 里以 `queued` 视图等待（非独立 TaskQueue 数据）。
- master 调度从 thread 视角依次取下一个可执行任务。

### 6.4 自治原则 — 高自治 + 关键节点

任务确认后，AI 员工高度自治直至结果确认：

```
[任务草稿] → user 确认 → [自主执行] → 命中关键节点 → user 审批 → 继续 → [结果] → user 确认 → done
```

v1 默认能力授权：

- `bash` 工具：默认启用，限定执行目录在 `tasks/<task-id>/user-data/workspace/`，不限命令白名单。
- Skills：默认全量加载（local + public），不过 trust list；只过 schema 校验。
- MCP 服务器：默认可启用（启动时按配置加载），权限继承本地 bash。
- 网络访问：默认开放（HTTP/HTTPS），不过白名单。

v1 默认拦截清单：空（用户跑起来后通过 CriticalNodePolicy 配置新增，不需要改代码）。

### 6.5 变更后旧 plan / artifact — 归档可查

- `tasks/<task-id>/plan-revisions/<revision-id>.json` — 旧 plan revision 全量保存。
- `tasks/<task-id>/user-data/outputs/_archive/<revision-id>/` — 旧 artifact 移入此处。
- 客户端默认主视图只展示当前 active revision 的产物；"变更历史"面板可查阅旧 revision 与产物。
- Plan revision 形态：v1 默认 full rewrite（保留 patch 优化空间，v2 再说）。
- 变更链：线性（按时间编号），不允许从历史 revision 分支。
- 变更的变更：合法，链上多一个 revision。

### 6.6 多 channel 绑定

- 一个 thread 可同时绑定 N 个 binding（同 provider 多个、跨 provider 都允许）。
- `notify_bound_channel` 工具必须传 target：
  - `target: 'all'` — 通知所有 `enabled=true,status=bound,notifyDefault=true` 的 binding（默认）。
  - `target: { provider: 'feishu' }` — 仅通知该 provider 的所有 binding。
  - `target: { bindingId: '...' }` — 精确指定。
- `chat-claims/<channel-type>/<external-chat-id>` 防止"同一外部 chat 被多 thread 占用"，反向不防（一个 thread 可多个外部 chat）。

#### 6.6.1 出站通知目标选择

`notify_bound_channel` 的目标解析必须是确定性的，不能由 LLM 自行解释 binding 状态。

| Binding 状态 | `target: "all"` | `target: { provider }` | `target: { bindingId }` |
|---|---|---|---|
| `enabled=false` | 跳过，记录 `skipped_disabled` | 跳过，记录 `skipped_disabled` | 返回 `skipped_disabled` |
| `notifyDefault=false` | 跳过，记录 `skipped_notify_default` | 包含（provider 显式指定） | 包含 |
| `status=bound` | 发送或入队 | 发送或入队 | 发送或入队 |
| `status=binding` | 不发送，返回 `binding_in_progress` 摘要 | 不发送，返回 `binding_in_progress` 摘要 | 返回 `binding_in_progress` |
| `status=failed` | 不自动重试，返回 `binding_failed` 摘要 | 不自动重试，返回 `binding_failed` 摘要 | 返回 `binding_failed` |
| `status=disabled` | 跳过，记录 `skipped_disabled` | 跳过，记录 `skipped_disabled` | 返回 `skipped_disabled` |
| provider 未配置 / 关闭 | 跳过该 provider | 返回 `binding_unavailable` | 返回 `binding_unavailable` |

返回值必须包含 per-binding 明细，至少包括 `bindingId`、`provider`、`decision`、`jobId?`、`reason`。当部分 binding 成功、部分跳过或失败时，整体结果为 `partial`，不得伪装成全部成功。

高重要性通知（`importance="high"`）如果没有任何 binding 成功入队，Executor 必须写 `external_notification_unavailable` 事件，并把 task 标为 `blocked` 或继续执行前向用户说明。

#### 6.6.2 ChannelJob 可靠性契约

`send_message` 类型 ChannelJob 必须同时具备幂等、死信和 binding reset：

- 入队前计算 `canonicalJobId` 与 `dedupeKey`，写 `channel-job-dedupe/<dedupeKey>.json` 指向权威 job；旧 `jobs/dedupe/` 不作为 channel send_message 权威路径。
- provider event id / message id 重复回调必须幂等；重复 job 不得重复发送外部消息。
- 发送失败达到重试上限时写 `channel_job_dead_lettered`，记录 provider、bindingId、reason、attemptCount、lastError。
- binding 进入 `failed` 后，reset scanner 只有在 `ChannelProvider.verifyConversation()` 返回 available 时才能恢复为 bound。
- dedupe 指针损坏时写 `channel_job_dedupe_repair`，不得猜测重发；高重要性通知仍按 `external_notification_unavailable` 暴露失败。

### 6.7 消息守卫策略 — 规则短路 + 重点过 LLM

为控成本与防群聊噪声：

- **已绑群消息**：默认 `ignore`（写 transcript，不进上下文，不调 LLM）。仅在以下条件之一时进入第二阶段：
  - `@bot` 提及。
  - 回复 bot 出站消息。
  - slash 命令（`/confirm`、`/cancel`、`/status`）。
  - 当前 thread 处于 `waiting_confirmation` 状态且发送者是 task ownerUser。
- **未绑群消息**：完全 ignore（除非来自 Guardian 的"创建/绑定"流程命令）。
- **飞书私聊**：默认进入 LLM 守卫。
- **客户端**：默认进入 LLM 守卫。

LLM 守卫挂了的 fallback：

- 退化为只走规则；能识别为 `confirm_task` / `confirm_plan` / `cancel_task` 的就走，否则全部标 `chat` 入 transcript。
- 系统状态广播 `guard_degraded` 事件，客户端提示"AI 员工的意图识别暂时不可用，建议显式发送 `/confirm` `/cancel` 等命令"。

#### 6.7.1 GuardDecision 判定契约

MessageGuard 必须输出可审计、可回放的结构化判定。每条 `GuardDecision` 需要包含：

- `guardVersion`：守卫规则和 prompt 的版本号。
- `decisionSource`：`rule` / `llm` / `fallback_command`。
- `ruleHits`：稳定 rule id 列表，例如 `bound_group_without_mention`、`owner_pending_confirmation`、`slash_confirm`。
- `confidence`：0..1；LLM 判定低于阈值时不得自动确认或取消任务。
- `needsClarification`：当消息可能改变任务但目标不明确时为 true。

LLM 阈值：

| Intent | 最低置信度 | 低于阈值处理 |
|---|---:|---|
| `new_task` | 0.70 | 作为 `chat` 进入澄清 |
| `task_update` / `plan_update` | 0.75 | 标 `needsClarification=true` |
| `confirm_task` / `confirm_plan` | 0.90 | 不确认，提示使用 `/confirm` |
| `cancel_task` | 0.90 | 不取消，提示使用 `/cancel` |
| `result_accept` | 0.90 | 不接受，提示使用 `/accept result` |
| `result_revision` | 0.75 | 标 `needsClarification=true` |
| `progress_query` | 0.60 | 作为普通 chat 回复 |

确认、取消、关键节点审批属于高影响意图。高影响意图必须满足身份、thread 状态、目标 task / plan、nonce 或 pending approval id 全部匹配；只满足自然语言语义不得改变状态。

#### 6.7.2 Fallback 命令

LLM 不可用或低置信度时，系统必须支持以下显式命令：

| Command | 作用 | 必填参数 |
|---|---|---|
| `/confirm task <taskId> <nonce>` | 确认草稿 task | taskId, nonce |
| `/confirm plan <planId> <nonce>` | 确认草稿 plan | planId, nonce |
| `/accept result <taskId>` | 接受已完成执行结果 | taskId |
| `/revise result <taskId>` | 要求修订已完成执行结果 | taskId |
| `/cancel task <taskId>` | 取消 draft / confirmed / queued task | taskId |
| `/status` | 查询当前 thread / active task 状态 | 无 |
| `/approve critical <approvalId>` | 通过关键节点审批 | approvalId |
| `/reject critical <approvalId>` | 拒绝关键节点审批 | approvalId |

命令解析失败时，GuardDecision intent 为 `chat`，`needsClarification=true`，并返回可用命令格式。

### 6.8 关键节点机制

通过 `CriticalNodePolicy` 配置化扩展，无需改代码：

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

加载顺序：global → user → thread → skill，后者覆盖前者。

#### 6.8.1 Skill matcher 契约

`kind="skill"` 是 v1 关键节点策略的一等 matcher，只匹配即将由 Executor 装载或调用的 skill，不匹配普通工具、MCP server 或用户自然语言。

字段约束：

- `skillName`：可选过滤字段，稳定格式为 `<namespace>/<name>`；本地 custom skill 使用 `custom/<name>`，公开 skill 使用 `public/<name>`。
- `riskClass`：可选过滤字段，必须等于 Skill frontmatter 中已通过 schema 校验的 `risk_class`。
- `actionName`：可选细化字段，用于拦截 skill 暴露的子动作，例如 `generate_image`、`run_research`。
- `skillName` 与 `riskClass` 必须至少存在一个；`actionName` 不能单独作为 matcher，因为不同 skill 可以暴露同名 action。

匹配时机：

1. Executor 准备选择 skill 前，用 registry 中的 `skillName + riskClass` 做预评估。
2. skill 已选定且即将执行具体 action 前，用 `actionName` 做二次评估。
3. 任一评估命中 `require_approval` 时，必须写 `critical_node_hit`，task 进入 `awaiting_critical_node`，且不得读取 skill 额外资源或执行 action。

默认策略仍为空；若用户配置高风险 skill 审批，推荐配置为：

```json
{
  "id": "policy-high-risk-skill",
  "scope": "user",
  "matcher": { "kind": "skill", "riskClass": "high" },
  "action": "require_approval",
  "ownerUserId": "user-1",
  "enabled": true
}
```

验收要求：同一组 policy 中如果同时存在 `kind="skill"` 和 `kind="tool"`，Executor 必须分别在 skill 阶段与 tool dispatch 阶段评估，不能用 toolName 代替 skillName。

#### 6.8.2 PolicyChangeLog 审计契约

CriticalNodePolicy 的变更必须有 append-only 审计记录，避免仅靠可变 `critical-node-policies/<policy-id>.json` 无法解释一次拦截为何发生。v1 只审计 policy 配置本身，不做治理 UI、多人审批或跨租户权限。

`PolicyChangeLog` 覆盖动作：`create`、`update`、`enable`、`disable`、`soft_delete`。所有动作必须通过同一个三步发布事务：

1. `prepared`：写 `policy-changes/prepared/<change-id>.json`，包含 `before?`、`after?` 与完整 matcher 校验结果。
2. `active_written`：原子替换 `critical-node-policies/<policy-id>.json`，active 文件带 `lastChangeId=<change-id>`。
3. `committed`：append `policy-changes/committed.jsonl`，再写 `policy_change_committed` 事件。

状态约束：

- active policy 文件只能处于 `active`、`disabled`、`deleted` 三态，并必须包含 `repairState="ok" | "pending_policy_repair"`。
- `deleted` policy 保留 active 文件，必须 `enabled=false`，不得参与匹配。
- `repairState!="ok"` 的 policy 不得参与匹配。
- 每条 change 必须包含 `changeId`、`policyId`、`op`、`actorUserId`、`createdAt`、`schemaVersion`、`publishState`、`before?`、`after?`。
- `publishState` 只能为 `prepared`、`committed`、`failed`。`active_written` 是事务阶段，由 active 文件上的 `lastChangeId` 证明，不作为 log 状态写入。

崩溃恢复矩阵：

| Crash window | 磁盘状态 | 恢复动作 |
| --- | --- | --- |
| prepared 已写，active 未替换 | prepared 存在，active.lastChangeId 不是 changeId | 标记 change `failed`，active 不变 |
| active 已替换，committed 未追加 | active.lastChangeId=changeId，committed 缺失 | append committed 记录并写 `policy_change_committed` |
| committed 已追加，事件未写 | committed 存在，事件缺失 | 补写 `policy_change_committed` |
| deleted policy 仍 enabled | lifecycleState=deleted 且 enabled=true | 原子改为 enabled=false，写 `policy_change_repair` |

修复要求：启动扫描必须比对 active policy 文件、prepared 目录和 committed 日志；发现不满足矩阵的状态时，写 `policy_change_repair` 诊断。除矩阵允许的补 commit/补事件外，修复只能让 policy 更保守：禁用、阻断或标记 failed，不得自动放宽。

示例：用户想让"对外发消息走审批"时，只需配置：

```json
{
  "id": "policy-001",
  "scope": "user",
  "matcher": { "kind": "external_io", "direction": "outbound" },
  "action": "require_approval",
  "ownerUserId": "user-1"
}
```

不需要改代码、不需要发版。

---

## 7. 客户端要求

客户端主要负责沟通与可视化，不承担核心智能执行。

第一版客户端应包含：

- **对话视图**：展示用户、runtime、远程渠道同步过来的消息。
- **thread 视图**：当前状态、上下文摘要、关联入口。
- **TaskList 视图**：当前 thread 的任务清单（已确认任务）。
- **active task 视图**：当前正在沟通或执行的任务。
- **plan 视图**：任务计划、步骤状态、变更记录与时间线。
- **变更历史面板**：历史 PlanRevision 与归档 artifact。
- **runtime 过程视图**：工具调用、subagent、日志、产物、阻塞点。
- **确认交互**：确认 task、确认 plan、确认变更、关键节点审批、取消、暂停。
- **Channel 配置抽屉**：启用/禁用、provider 配置、Secret 重新输入保存。
- **绑定状态视图**：未配置 / 未绑定 / 绑定中 / 已绑定 / 解绑中 / 失败。
- **Secret 安全展示**：客户端查询配置时只能看到 `hasSecret` 等布尔状态，不能回显 Secret 明文。
- **artifact panel**：仅展示 `outputs/` 目录下的产物，可预览、下载。

客户端体验重点是让用户看到 AI 员工的工作内容与进度。

---

## 8. 持久化要求

`bot-runtime` 基于宿主机磁盘工作。本地开发与线上部署都使用宿主机文件系统。

### 8.1 基本要求

- runtime 重启后数据不丢失。
- 服务重新部署后数据不丢失。
- 通过稳定 id 建立关联关系。
- 文件系统中的数据可检查、可恢复、可追踪。
- 临时文件与持久文件分区。

### 8.2 关键 ID

`runtimeId` / `userId` / `threadId` / `taskId` / `planId` / `planRevisionId` / `bindingId` / `channelType` / `externalConversationId` / `externalEventId` / `externalMessageId` / `jobId` / `executorId` / `policyId`。

### 8.3 实例级要求

- `runtimeId` 必须稳定，作为实例目录与重启恢复依据。
- 同一 `runtimeId` 同一时刻只能有一个进程持有锁（`flock` 或等价机制）。
- channel 配置、绑定、消息、webhook 去重、出站 job、关键节点策略都必须落盘。
- 重启时需要恢复 locked job、清理过期 dedupe、重建索引、修复孤儿 chat claim、复活 stale running task。

详细文件系统结构与恢复算法见 `design.md` 第 8 / 14 章。

### 8.4 上下文管理

上下文分层：

- **thread 级**：长期沟通、群聊语境、用户约定。
- **task 级**：当前任务目标、输入、计划、产物（独立于 thread context）。
- **plan 级**：步骤、进度、变更、执行结果。
- **runtime 工作上下文**：工具调用结果、临时文件、当前工作状态。
- **远程消息上下文**：原始消息、群聊、用户身份与来源。

要求：

- 不同 thread 隔离。
- 当前 active task 优先注入。
- 任务完成后沉淀摘要（不倒灌长 transcript）。
- 长对话压缩。
- 重要信息持久化。
- 临时上下文过期或清理。
- 变更记录可追踪。

Context compaction 要求：

- `transcript.jsonl`、`guard-decisions.jsonl` 和 task `events.jsonl` 是事实源；压缩只更新 `context/SUMMARY.md` 与 `context/MEMORY.md` 派生视图，不得删除或重写原始记录。
- 触发条件：thread 注入上下文超过目标窗口 70%、自上次压缩后 transcript 增量超过 200 条、task 完成后产生新的 task summary、或 owner 手动触发 `/compact context`。
- pending task / plan confirmation、未处理 `control.json`、`awaiting_critical_node`、PolicyChangeLog prepared change 任一存在时，必须拒绝启动 compaction。
- 每次 compaction 走 prepared → committed 事务：写 `context/compactions/prepared/<id>.json`、生成脱敏后的 `SUMMARY.md.next` / `MEMORY.md.next`、原子替换、追加 `context/compactions/committed.jsonl` 和 `context_compaction_committed`。
- 启动修复必须覆盖 prepared 无草稿、prepared 未替换、已替换未 committed、committed 缺事件、新摘要校验失败五类情况。
- Executor 启动时记录 context snapshot 的 summary/memory sha 与 transcript/event cursor；执行中新的 compaction 不得改变已加载 snapshot。

### 8.5 Schema 版本与回放兼容

所有 append-only 事件和关键状态文件都必须携带 `schemaVersion`，用于重启扫描、审计回放和后续字段演化。

v1 需要覆盖：

- `GuardDecision`。
- `ExecutorEvent`。
- `TaskList`。
- `ChangeRecord`。
- `ArtifactRecord`。
- `ChannelInboundEvent` / `ChannelJob`。
- `UploadRecord`。
- `UsageLedgerEntry`。
- `ContextCompaction`。

版本规则：

- `schemaVersion` 使用正整数，v1 初始为 `1`。
- reader 必须支持当前版本和最近一个旧版本。
- writer 只写当前版本，不写混合版本。
- 旧版本记录升级失败时不得丢弃；必须写 `schema_upgrade_warning` 事件并把对应 task / thread 标为 `blocked` 或 `needs_repair`。
- 删除字段只能在至少一个 minor release 后执行；删除前 reader 仍要容忍旧字段存在。

### 8.6 Canonical Replay Register

baseline-v002 已经把 event envelope、TaskList 修复、usage ledger、context compaction、channel config 和 policy change 都纳入启动恢复。为了避免后续实现时每个 reader 自行解释启动顺序，v1 必须维护一份 `CanonicalReplayRegister`，作为 thread / task 状态投影的唯一登记表。

登记表至少包含：

- `recordType`：`transcript` / `guard_decision` / `executor_event` / `task_list` / `artifact_record` / `upload_record` / `usage_ledger` / `channel_job` / `channel_config_change` / `context_compaction` / `policy_change`。
- `sourcePathPattern`：文件路径模式。
- `projectionOwner`：唯一负责投影的模块；其它模块只能读取投影结果，不得重复解释原始记录。
- `schemaReader`：当前 reader 名称与支持版本范围。
- `startupStep`：对应 17.2 启动扫描步骤编号。
- `repairEventKind`：修复时必须写入的事件或诊断种类；没有修复动作时写 `none`。
- `acceptedCursorPolicy`：是否进入 accepted event cursor，或说明为何只进入诊断。

规则：

- 同一 `recordType` 只能有一个 `projectionOwner`。如果实现需要多个消费者，必须通过投影结果订阅，不能多处读取原始 jsonl 后各自推断状态。
- `executor_event`、`guard_decision` 和 channel ingress 事件进入用户可见状态前必须先经过 EventEnvelope / schema reader / fencing 比较。
- TaskList、usage ledger、context compaction、channel config、PolicyChangeLog 的修复必须先读 append-only 事实源，再写派生文件；不得反向从派生文件推断 append-only 历史。
- 启动扫描完成后必须生成 `startup-replay-report.json`，记录每类记录的 scanned / accepted / rejected / repaired 计数、最高 cursor、最高 schemaVersion 和发现的冲突。
- 如果 `CanonicalReplayRegister` 缺少某个 v1 必做记录类型，runtime 必须拒绝启动 Executor，并把 thread 标记为 `needs_repair`。

### 8.7 baseline-v003 合成硬化规则

phase-003 的压缩结果以 v001 的 `CanonicalReplayRegister` 为主干，并只合成已能与 schema、事件、指标、恢复和测试闭环对齐的候选规则。以下规则进入 baseline-v003；未列入的 phase-003 addendum 仍是 backlog，不是 v1 承诺。

#### 8.7.1 StateEnumRegistry

状态字符串必须由 `StateEnumRegistry` 统一生成 TypeScript union、JSON schema、OpenAPI enum、SSE `values` payload 和状态机 fixture。

最小域：

- `TaskStatus`：`draft` / `confirmed` / `queued` / `running` / `awaiting_critical_node` / `awaiting_result_acceptance` / `changing` / `blocked` / `failed` / `cancelled` / `completed` / `needs_repair`。
- `ThreadStatus`：`idle` / `chatting` / `planning` / `waiting_confirmation` / `working` / `awaiting_critical_node` / `waiting_result_acceptance` / `blocked` / `needs_repair`。
- `PlanRevisionStatus`：`draft` / `pending_confirmation` / `active` / `revising` / `superseded` / `completed`。
- `TaskControlSignal`：`pause` / `resume` / `cancel` / `revise`。
- `ChannelBindingStatus`：`binding` / `bound` / `unbinding` / `failed` / `disabled`。

`blocked` 表示可由用户、系统动作或外部条件解除的业务阻塞；`needs_repair` 表示 replay、schema 或派生状态冲突，Executor 不得启动。`awaiting_result_acceptance` 只用于 task，`waiting_result_acceptance` 只用于 thread。未知状态值必须写 `state_enum_unknown` 并进入 `needs_repair`。

#### 8.7.2 Client Projection Contract

客户端 SSE 不直接消费 raw jsonl。每个 `values` 或 `custom` payload 必须携带或可追溯到：

- accepted `EventEnvelope.eventId`。
- accepted cursor（file offset + event id）。
- `CanonicalReplayRegister.recordType`。
- `projectionKind`：`values` / `custom` / `diagnostic`。
- `schemaVersion`。

stale epoch/token、schema invalid 或 diagnostic-only 事件保留审计，但不得推进 accepted cursor，也不得变成客户端状态。

#### 8.7.3 Transactional Control And Revision Surfaces

以下可变面必须采用 prepared → active_written → committed 或等价两阶段 + 事件确认的保守事务：

- `TaskControlChange`：写 pause/resume/cancel/revise 前必须校验 current fencing token；stale token 写诊断，不覆盖 active control。
- `PlanRevisionChange`：旧 active revision、归档 artifact manifest、新 active revision 和 `ChangeRecord` 必须能在启动时互相校验。
- `ChannelConfigChange`：secret rotation、enable/disable、provider config 更新必须保证读取 API 只返回 `hasSecret`，崩溃恢复不得回显 secret。

事务恢复原则与 PolicyChangeLog 一致：已证明 active 写入则补 committed 或补事件；未证明 active 写入则标 failed；不得从派生文件推断 append-only 历史。

#### 8.7.4 Usage And Context Snapshot Rules

UsageLedger 投影必须按 `sourceEventId` 幂等。重复 `sourceEventId` 只在投影时忽略，不改写历史行。Ledger entry 禁止保存 prompt、tool args、tool result、secret 或 PII；违反时写 privacy diagnostic 并拒绝进入预算投影。

Executor 启动时必须 pin context snapshot：`summarySha`、`memorySha`、`transcriptCursor`、`eventCursor`。执行中新的 context compaction 不得改变已加载 snapshot，只能影响下一次 executor 启动。

Usage/context implementation slice:

| Slice | Owner module | Canonical files | Schema | Event / diagnostic | Metric | Recovery fixture | Acceptance |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Usage privacy reader | `runtime/usage/ledger-reader` | `tasks/<taskId>/usage-ledger.jsonl` | `UsageLedgerEntry`, `UsagePrivacyDiagnostic` | `usage_ledger_privacy_rejected` | `usage_ledger_privacy_rejected_total{field}` | prompt/tool args/tool result/secret/PII present | 61, 66 |
| Usage projection idempotency | `runtime/usage/projection` | `tasks/<taskId>/usage-ledger.jsonl`, derived `TaskUsageProjection` | `TaskUsageProjection` | `usage_ledger_repair` | `usage_ledger_repair_total{reason,outcome}` | duplicate `sourceEventId`, missing ledger row, budget overflow replay | 49, 50, 61, 66 |
| Context snapshot pinning | `runtime/context/snapshot` | `context/SUMMARY.md`, `context/MEMORY.md`, executor snapshot metadata | `ExecutorContextSnapshot` | `context_snapshot_pinned`, `context_snapshot_rejected` | `context_snapshot_pin_total{outcome}` | compaction during run, sha mismatch, stale cursor | 48, 62, 66 |

`ExecutorContextSnapshot` 最少包含：`taskId`、`executorId`、`summarySha`、`memorySha`、`transcriptCursor`、`eventCursor`、`pinnedAt`。Executor loop 只能读取该 snapshot；如果运行中发现 SUMMARY/MEMORY sha 变化，只记录 diagnostic，不替换已加载上下文。

#### 8.7.5 High-Impact Action Nonce

高影响动作统一登记为 `PendingHighImpactAction`，至少包含：`intent`、`targetType`、`targetId`、`ownerUserId`、`nonce`、`expiresAt`、`consumedByEventId?`。

适用动作包括：task confirm、plan confirm、cancel task、critical node approve/reject、result accept、result revise、manual budget adjustment。任何高影响动作必须满足 owner、target、nonce / approval id 和当前状态同时匹配；自然语言语义单独命中不得改变状态。

#### 8.7.6 Compression Readiness Rule

后续批次只有在候选同时具备 schema/data model、state transition、event union、metric、startup/recovery behavior、fixture / acceptance test、scope boundary 七项时，才可进入 compressed baseline。缺任一项只能写入 backlog 或 phase summary。

Compression readiness checklist:

| Gate | Required evidence | Failure action |
| --- | --- | --- |
| Owner and files | Candidate names owner module plus canonical file path or generated artifact. | Backlog until owner/file is named. |
| Schema/data model | Requirement and design both name the schema, field set and versioning behavior. | Rewrite before compression. |
| State transition | Candidate states, absorbing states and blocked/needs_repair behavior are explicit. | Exclude from baseline if state changes are implicit. |
| Event / diagnostic | Event union or diagnostic record is named, with accepted cursor behavior if it affects projections. | Backlog as observability gap. |
| Metric | Counter/histogram and labels are named, or the candidate explicitly states no runtime metric is needed because it is a docs-process-only gate. | Rewrite before compression. |
| Recovery fixture | Startup/replay/crash fixture names cover the unsafe windows. | Backlog until fixture set exists. |
| Acceptance and scope | Acceptance id maps to a v1-scoped behavior and states excluded product scope. | Exclude if it expands provider/RBAC/HA/billing/governance scope. |

Compression candidate disposition must be one of `ready`, `rewrite_required`, `backlog`, or `excluded`. `ready` can only be assigned when all gates pass in both `requirement.md` and `design.md`; `rewrite_required` is for valuable rejected slices whose idea is sound but whose wording cannot be copied; `backlog` is for incomplete but in-scope ideas; `excluded` is for contradictions or out-of-scope expansion.

### 8.8 Phase-004 实现切片矩阵：Replay And State Registries

phase-004 第一轮把 baseline-v003 的 replay 与状态枚举规则收敛成实现切片，而不是继续追加候选概念。每个切片都必须能直接落到 owner module、文件路径、schema、事件、指标、恢复 fixture 和验收项。

| Slice | Owner module | Canonical files | Required schema / generated output | Event / diagnostic | Metric | Recovery fixture | Acceptance |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Replay register loader | `runtime/replay/register` | `state/replay/canonical-replay-register.json`, `state/replay/startup-replay-report.json` | `CanonicalReplayEntry`, `StartupReplayReport` | `startup_replay_conflict` | `startup_replay_record_total`, `startup_replay_conflict_total` | missing record type, duplicate projection owner, startupStep mismatch | 51, 52, 53, 54, 65 |
| Event cursor index | `runtime/replay/event-cursor` | `tasks/<taskId>/events.jsonl`, `state/replay/event-cursor-index.json` | `EventEnvelope`, accepted cursor tuple | `schema_upgrade_warning`, diagnostic-only rejected event | `startup_replay_record_total{outcome}` | stale epoch, stale token, schema invalid, duplicate raw event | 41, 53, 57, 65 |
| State enum generator | `runtime/schema/state-enums` | `schema/state-enum-registry.json`, generated TS/OpenAPI/SSE enum artifacts | `StateEnumRegistry`, generated TypeScript union, JSON schema enum, OpenAPI enum, SSE `values` enum | `state_enum_unknown` | `state_enum_unknown_total` | unknown task/thread/revision/control/binding status | 55, 56, 65 |
| State machine fixture pack | `runtime/state-machine/fixtures` | `tests/fixtures/state-machine/*.json`, `tests/fixtures/replay/*.json` | generated transition fixture manifest | `state_transition_blocked`, `state_enum_unknown` | existing state/replay counters | result-acceptance separation, `blocked` vs `needs_repair`, unknown enum | 55, 56, 65 |

切片规则：

- `runtime/replay/register` 是 `CanonicalReplayRegister` 的唯一 writer；其它模块只能读取 loader 输出的 replay plan。
- `runtime/schema/state-enums` 是状态枚举的唯一 source of truth；手写 union、OpenAPI enum 或 SSE values enum 都视为实现错误。
- 每个新增 `recordType` 或状态域必须同时更新上述矩阵、设计文档的 schema、对应测试 fixture 和验收编号；缺任一项不得进入 active runtime。
- `blocked` 与 `needs_repair` 的区分必须在 fixture 中体现：业务可恢复阻塞走 `blocked`，replay/schema/derived-state 冲突走 `needs_repair`。

### 8.9 baseline-v004 合成实现切片

baseline-v004 以 v001 replay/state matrix 和 v006 usage/context matrix 为可直接保留主线，并把 v004/v005/v007/v008/v009 的 rejected material 改写为以下一致切片。表中 `rewrite_required` 表示来源版本不能原文复制，但该行已完成 baseline-v004 重写。

| Source | Disposition | Composite slice | Owner module | Schema / state | Event / diagnostic | Metric | Fixture / acceptance |
| --- | --- | --- | --- | --- | --- | --- | --- |
| v001 | ready | Replay/state implementation matrix | `runtime/replay/register`, `runtime/schema/state-enums`, `runtime/state-machine/fixtures` | `CanonicalReplayEntry`, `StartupReplayReport`, `StateEnumRegistry` | `startup_replay_conflict`, `state_enum_unknown` | `startup_replay_record_total`, `startup_replay_conflict_total`, `state_enum_unknown_total` | 51-57, 65 |
| v004 | rewrite_required | Task/revision transaction repair | `runtime/task-control/change-log`, `runtime/plan-revision/change-log` | `TaskControlChange`, `PlanRevisionChange`, active change id, revision archive manifest | `task_control_change_committed`, `plan_revision_change_committed`, repair diagnostics | `task_control_change_total`, `plan_revision_change_repair_total` | prepared missing active, active missing commit, stale fencing token, missing archive manifest, missing ChangeRecord; 58-59 |
| v005 | rewrite_required | SSE/read-model projection | `client/projections/sse`, `runtime/replay/event-cursor` | `SseProjectionEnvelope`, `AcceptedCursor`, values/custom/diagnostic payload schemas | diagnostic-only rejected events do not advance cursor | `startup_replay_record_total{recordType=executor_event}` | accepted cursor, stale event audit-only, duplicate raw event, schema invalid, cursor reset; 41, 57 |
| v006 | ready | Usage/context privacy and pinning | `runtime/usage/*`, `runtime/context/snapshot` | `UsagePrivacyDiagnostic`, `TaskUsageProjection`, `ExecutorContextSnapshot` | `usage_ledger_privacy_rejected`, `context_snapshot_pinned`, `context_snapshot_rejected` | `usage_ledger_privacy_rejected_total`, `usage_ledger_repair_total`, `context_snapshot_pin_total` | privacy fields, duplicate sourceEventId, compaction during run, sha mismatch; 61-62, 66 |
| v007 | rewrite_required | High-impact nonce lifecycle | `runtime/security/high-impact-actions`, `runtime/replay/high-impact-actions` | `PendingHighImpactAction`, `HighImpactActionRejectReason`, `HighImpactNonceRepair` | `high_impact_action_issued`, `high_impact_action_consumed`, `high_impact_action_rejected`, `high_impact_action_repaired` | `high_impact_action_issue_total`, `high_impact_action_reject_total`, `high_impact_action_repair_total` | owner mismatch, target mismatch, expired nonce, double consume, natural-language-only false positive; 63 |
| v008 | rewrite_required | ChannelConfig secret/read/repair | `runtime/channel/config-store`, `gateway/channel-config-api`, `runtime/replay/channel-config` | `ChannelConfigChange`, `ChannelConfigView`, `ChannelConfigRepair` | `channel_config_prepared`, `channel_config_committed`, `channel_config_failed`, `channel_config_secret_redacted`, `channel_config_repair` | `channel_config_change_total`, `channel_config_secret_read_blocked_total`, `channel_config_repair_total` | secret rotate crash windows, read API redaction, active secretVersion missing commit, committed missing event; 60 |
| v009 | rewrite_required | Compression readiness disposition | docs process, phase summary, compression report | `CompressionCandidateReadiness` | docs-process only; no runtime event | no runtime metric required | ready/rewrite_required/backlog/excluded classification; 64 |

合成规则：

- `ready` 行可直接作为 baseline-v004 承诺；`rewrite_required` 行只能使用本节重写后的规则。
- v002/v003 的 raw transaction wording、v010 的 unmapped-candidate exception、以及所有 provider setup、RBAC、HA、billing、governance UI、WebSocket、secret-vault 产品化范围都不进入 baseline-v004。
- 如果后续候选缺少 owner/schema/event/metric/recovery/test/scope 任一项，只能写入 backlog，不得进入 baseline。

---

## 9. 非目标

第一版不优先追求：

- 完整企业级权限系统（RBAC / Org / Tenant / Workspace）。
- 复杂组织架构管理。
- 任意工作流 DAG 编排器。
- 大规模多租户计费。
- 完整插件市场。
- 完整 AI 员工绩效系统。
- 多 active task 并行（严格 1）。
- Skill trust list / 沙箱执行（v1 不做）。
- bash 命令白名单 / docker 沙箱（v1 不做）。
- Slack、企业微信、邮件等多 provider 全量实现（v1 仅飞书）。

第一版应优先验证：对话如何可靠形成任务、任务如何被确认、runtime 如何持续执行并让用户看见进度，以及关键节点拦截能否在最少配置下生效。

---

## 10. 第一版验收标准与落地范围

### 10.1 验收标准

第一版完成后，至少应能演示：

1. 用户在一个 thread 中连续对话。
2. 系统识别用户提出的是新任务还是普通沟通。
3. 系统生成草稿 task 和草稿 plan。
4. 仅 owner user 确认后，task 进入 TaskList，状态变为 `confirmed`。
5. runtime 开始执行 active task；同 thread 至多 1 个 running task。
6. 客户端能看到任务状态、计划步骤、执行日志、产物与流式事件。
7. 用户在执行中提出变更，系统能记录变更、归档旧 artifact、生成新 PlanRevision、走确认门禁后继续执行。
8. Executor 产出完成后，task 进入 `awaiting_result_acceptance`；只有 owner 接受结果后才进入 `completed` 并允许调度下一个任务。
9. runtime 重启后，thread / task / plan / transcript / artifact 不丢失。
10. 同一 webhook event id 重复投递时，inbound 幂等保证只产生一次 GuardDecision。
11. bot-runtime 进程被强杀（kill -9）后重启，已确认任务在不超过 60 秒内自动恢复执行（in-flight tool call 按幂等策略处理）。
12. CriticalNodePolicy 配置生效不需要重启服务；新增一条 `kind: external_io, action: require_approval` policy 后，下一次外发动作自动走审批。
13. 同一 thread 连续确认 3 个任务后，TaskList 中 `taskIds` 顺序必须与确认时间一致，重启后顺序不变。
14. 用户执行一次 plan 变更后，系统必须追加一条 ChangeRecord，且能通过该记录找到旧 revision、新 revision 和归档产物。
15. Executor 产生两个 active 产物后，客户端 artifact panel 只能看到对应的 active ArtifactRecord；变更归档后旧产物必须从主面板消失但仍可在历史面板查到。
16. MessageGuard eval 至少覆盖 200 条样本，`confirm_*` 与 `cancel_task` 的 false positive 必须为 0。
17. LLM 不可用时，owner 发送 `/confirm task <taskId> <nonce>` 能确认任务；非 owner 发送同一命令必须被拒绝并记录 `not_owner`。
18. 已绑定群中未 `@bot` 且非回复 bot 的消息必须短路为 `irrelevant`，不调用 LLM，并写入 `ruleHits=["bound_group_without_mention"]`。
19. 从缺少 `schemaVersion` 的旧 `events.jsonl` 启动时，reader 必须按 v0 兼容模式读取并写出 `schema_upgrade_warning`。
20. 当 `GuardDecision.schemaVersion` 高于当前 reader 支持范围时，系统不得执行确认 / 取消等高影响动作，必须进入澄清或 blocked 状态。
21. 新写入的 `ExecutorEvent`、`GuardDecision`、TaskList、ChangeRecord、ArtifactRecord 必须全部包含当前 `schemaVersion`，测试中任一缺失即失败。
22. 一个 thread 同时有 4 个 binding：bound+notifyDefault、bound+notifyDefault=false、failed、disabled。调用 `target="all"` 时只给第一个 binding 入队，并在结果中逐项列出其它 3 个跳过 / 失败原因。
23. 调用 `target={provider:"feishu"}` 时必须包含该 provider 下 `notifyDefault=false` 但 `enabled=true,status=bound` 的 binding。
24. 高重要性通知在没有任何可用 binding 时，必须写 `external_notification_unavailable` 事件，且不能返回 `sent`。
25. 启动时如果 `tasks/` 下存在已 confirmed 的 task 但 `task-list.json` 缺失该 id，系统必须修复 TaskList、写 `task_list_repair` 事件，并暴露 `task_list_repair_total`。
26. 启动时如果 TaskList 指向不存在的 active task，系统必须清空 `activeTaskId`、保留诊断记录，并且不得启动 Executor。
27. TaskList 修复测试必须覆盖缺 task、多 task、重复 id、active 指向不存在 task、顺序错乱、draft task 混入六类样本。
28. `failureClass=transient_error` 且 `attemptCount < maxRetries` 的 failed task，在 `nextRetryAt` 到期后必须进入 queued，并写 `task_retry_scheduled`。
29. `failureClass=assertion_error` 或 `attemptCount >= maxRetries` 的 failed task 不得进入 queued，必须写 `task_retry_exhausted` 或 `task_state_transition_blocked`。
30. `completed` / `cancelled` task 的任何重试尝试必须被拒绝，且不得改变 TaskList 顺序。
31. 配置 `matcher={kind:"skill", riskClass:"high"}` 后，Executor 选择任一 high-risk skill 前必须进入 `awaiting_critical_node`，写 `critical_node_hit`，且在审批前不得读取该 skill 的资源文件。
32. 同时配置 `matcher={kind:"tool", toolName:"bash"}` 与 `matcher={kind:"skill", skillName:"custom/deploy"}` 时，skill 审批和 tool 审批必须产生两条独立评估记录，审计中可区分 `matcherKind=skill` 与 `matcherKind=tool`。
33. 创建、更新、禁用、启用、软删除任一 CriticalNodePolicy 时，必须按 prepared → active_written → committed 顺序发布；测试必须断言 active.lastChangeId 与 committed changeId 一致。
34. `soft_delete` 后的 policy 文件必须保留 `deletedAt` 且不参与匹配；重启后仍不得参与 `evaluatePolicies`。
35. prepared 已写但 active 未替换时崩溃，重启后必须把 change 标记 failed，active policy 保持旧版本。
36. active 已替换但 committed 未追加时崩溃，重启后必须根据 active.lastChangeId 补 committed 记录，而不是回滚 active 文件。
37. committed 已追加但事件缺失时崩溃，重启后必须补写 `policy_change_committed` 事件。
38. deleted policy 仍 enabled 时，启动修复必须写 `policy_change_repair` 并禁用该 policy。
39. `send_message` ChannelJob 对同一 dedupeKey 重复入队时必须只产生一个权威 job；provider 重复回调不得重复发送。
40. ChannelJob 达到重试上限后必须写 `channel_job_dead_lettered`；failed binding 只有 `verifyConversation()` 可用后才允许 reset。
41. SSE 续传必须基于 accepted event cursor；stale epoch/token event 保留审计但不得投影到客户端状态。
42. channel config / secret 变更必须走 prepared → active_written → committed 事务；读取配置只能返回 `hasSecret`，不得回显 Secret。
43. Subagent 结果必须写入唯一 `subagent-results/<id>.json`；预算超限 spawn 的 canonical 事件是 `subagent_spawn_rejected`。
44. 文件写入工具必须先写 `ToolAuthorizationDecision`；越界写入产生 `tool_authorization_denied`，映射为 `permission_error`，不得进入 transient retry。
45. 上传文件必须先进入 quarantine；只有 `UploadRecord.status=ready` 的文件可被 Executor 只读引用，rejected/quarantined 不得进入 task context。
46. Executor completed 后 task 必须进入 `awaiting_result_acceptance`；只有 owner 的 `/accept result <taskId>` 或高置信 `result_accept` 能写 `task_result_accepted` 并进入 `completed`。
47. owner 请求修订结果时必须写 `task_result_revision_requested` 并进入 PlanRevision 变更流程；等待验收超时不得自动 completed。
48. ContextCompaction 必须产生 prepared、脱敏 `.next` 文件、原子替换后的 SUMMARY/MEMORY、committed 和 `context_compaction_committed`；启动修复覆盖五类失败窗口。
49. 每次 LLM 调用结束后必须追加 UsageLedgerEntry；预计 token / cost / subagent / time 超限时，必须在下一次消耗前写 `usage_budget_exceeded` 并评估 `budget_overflow` policy。
50. Usage ledger 不得保存 prompt、tool args、tool result、secret 或 PII；owner 手动追加预算只能写 `kind="budget_adjustment"`，不得修改历史 ledger entry。
51. 启动时必须加载 `CanonicalReplayRegister`，且登记表覆盖 transcript、guard decision、executor event、TaskList、artifact、upload、usage ledger、channel job、channel config、context compaction 与 policy change；缺任一类不得启动 Executor。
52. 同一 `recordType` 出现两个 `projectionOwner` 时，runtime 必须写 `startup_replay_conflict`，标记 thread 为 `needs_repair`，并拒绝投影用户可见状态。
53. 启动扫描完成后必须写 `startup-replay-report.json`，报告 scanned / accepted / rejected / repaired 计数；EventEnvelope 的 stale epoch/token 只能计入 rejected，不得推进 accepted cursor。
54. Canonical replay 测试必须覆盖：缺登记项、重复 owner、schema 高版本、stale token、TaskList 派生文件与 append-only 事件冲突、usage ledger 重复 sourceEventId 六类 fixture。
55. StateEnumRegistry 生成测试必须断言 Task / Thread / PlanRevision / TaskControl / ChannelBinding / SSE values 使用同一组状态枚举；未知状态必须写 `state_enum_unknown` 并阻断 Executor。
56. `executor_finished{outcome:"completed"}` 只能把 task 投影到 `awaiting_result_acceptance`，只有 owner result acceptance 才能投影到 `completed`。
57. SSE 续传测试必须覆盖 accepted cursor、stale event audit-only、duplicate raw event、schema invalid diagnostic-only 和 cursor reset 五类 fixture。
58. `TaskControlChange` 测试必须覆盖 prepared 未生效、active 未 ack、stale fencing token、cancel/revise 竞争四类失败窗口。
59. `PlanRevisionChange` 测试必须覆盖 archive manifest 缺失、旧 artifact 移动失败、new revision committed 但 ChangeRecord 缺失三类恢复。
60. `ChannelConfigChange` 测试必须覆盖 secret rotate 崩溃窗口，且任何读取 API 都不得回显 secret 明文。
61. UsageLedger privacy 测试必须覆盖 prompt、tool args、tool result、secret、PII 字段拒绝，以及重复 `sourceEventId` 投影幂等。
62. Context snapshot 测试必须证明运行中 executor 不受后续 compaction 影响，并且下一次 executor 启动能加载新的 SUMMARY / MEMORY sha。
63. 高影响动作 nonce 测试必须覆盖 owner mismatch、target mismatch、expired nonce、double consume 和 natural-language-only false positive。
64. 压缩候选进入 baseline 前必须通过七项 readiness checklist；不完整候选只能进入 backlog。
65. Replay/register 与 StateEnumRegistry 实现前必须通过 implementation-slice matrix 检查：每个 replay recordType 和状态域都有 owner module、canonical file、schema/generated output、event/diagnostic、metric、recovery fixture 和验收映射；缺项时 runtime 构建或启动必须失败。
66. Usage/context slice 必须拒绝含 prompt、tool args、tool result、secret 或 PII 的 ledger entry，重复 `sourceEventId` 只能投影忽略，运行中 compaction 不得改变已 pin 的 `ExecutorContextSnapshot`。
67. baseline-v004 合成切片必须通过 candidate disposition gate：`ready` 可直接保留，`rewrite_required` 只能使用重写后的 composite slice，`backlog` / `excluded` 不得进入 baseline 承诺。
67. `baseline-v004` 压缩前必须为每个候选标记 `ready` / `rewrite_required` / `backlog` / `excluded`，并在压缩报告中写明通过或失败的 readiness gate；不得把 `rewrite_required` 或 `backlog` 原文复制进 baseline。

### 10.2 落地范围

第一版必做：

- 文件系统状态库与 ID 规范（含 `.lock`、`.runtime-info.json`、fencing token）。
- User / Thread / Task / Plan / PlanRevision / GuardDecision / ChannelConfig / ChannelBinding / CriticalNodePolicy 数据模型。
- bot-runtime 单机 hybrid 角色（master + worker 同进程）。
- 进程内分层：ThreadLoop（per thread）+ Executor（per task）。
- task / plan 草稿与确认门禁（仅 owner user）。
- TaskList 唯一权威，调度从 List 投影队列视图。
- append-only transcript / events.jsonl / guard-decisions.jsonl。
- 基础工具协议（read_file / write_file / list_dir / str_replace / bash / present_files / ask_clarification / confirm_task / confirm_plan / update_task / update_plan / task / notify_bound_channel）。
- 客户端对话 + TaskList + active task + plan + 变更历史 + artifact + Channel 配置。
- 通用 channel 配置、多绑定、入站幂等、出站 job、脱敏配置 API。
- 飞书 provider 的 webhook、长连接、文本消息、群聊路由、Guardian、Operator OpenId 映射。
- 消息守卫两阶段判断（规则短路 + LLM）+ guard fallback。
- CriticalNodePolicy 加载、评估与 `awaiting_critical_node` 状态机。
- PolicyChangeLog append-only 审计、三步发布事务与启动修复。
- ChannelJob dedupe / dead-letter / binding reset。
- ChannelConfig / Secret 事务化更新与脱敏读取。
- UploadRecord quarantine / ready / rejected 输入文件边界。
- Result acceptance gate（executor completed 与 owner accepted 分离）。
- ContextCompaction 事务化 SUMMARY / MEMORY 派生视图。
- UsageLedger 与 budget overflow 门禁。
- SSE 流式协议 + cursor 续传。
- 故障恢复：lock + fencing token + 重启扫描 jobs/locked。
- Secret / PII 脱敏（写 transcript 前 sanitize）。
- 三条关键路径 agent eval：MessageGuard / TaskConfirmation / PlanRevision。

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

### 10.3 推荐实施顺序

1. 文件系统状态库底座：实例目录、`.lock`、`.runtime-info.json`、ID 规范。
2. User / Thread / Task / Plan / PlanRevision schema 与状态机。
3. ThreadLoop ↔ Executor 通信协议（jobs / events.jsonl / control.json）。
4. Runtime loop：模型调用、工具协议、tool_result 回流、事件流。
5. 客户端可视化：对话、TaskList、active task、plan、artifact、runtime events。
6. 通用 channel 子系统：配置、多绑定、入站幂等、出站 job、脱敏配置 API。
7. 消息守卫：规则短路 + LLM 结构化 + fallback。
8. 飞书 provider：webhook / 长连接、签名校验、群聊路由、Guardian、Operator OpenId 映射。
9. CriticalNodePolicy 机制：加载、评估、`awaiting_critical_node` 状态机。
10. 故障恢复扫描与 fencing token。
11. 三条关键路径 agent eval。

技术细节、数据模型、文件系统结构、通信协议、状态机、工程默认值见 `design.md`。

---

## 11. 文档 AutoResearch 能力需求

### 11.1 目标

项目需要一套可复用的文档自进化能力，用于在无人持续确认的情况下迭代升级需求文档与设计文档。该能力参考 `autoresearch` 的实验闭环思想：把文档版本作为实验结果，把假设作为改进方向，把 critic 评分作为保留标准，把版本目录作为可恢复状态。

该能力不是替代实现计划，而是在实现前持续提高需求和设计的可执行性，降低后续工程返工。

### 11.2 双路线范围

AutoResearch 版本目录使用双路线目录：

- Codex 路线：`docs/autoresearch/tracks/codex/vNNN/`。
- Claude Code 路线：`docs/autoresearch/tracks/claude-code/vNNN/`。
- Codex skill 入口：`.agents/skills/autoresearch-docs/`。
- Claude Code skill 入口：`.claude/skills/autoresearch-docs/`。

两条路线可以同时运行。Codex 只写 Codex 路线；Claude Code 只写 Claude Code 路线。每条路线维护自己的 `index.md` 与 `state.json`。不存在全局 `docs/autoresearch/index.md` 或 `docs/autoresearch/state.json`，避免双路线并发写入冲突。

### 11.3 版本目录要求

每个 track 版本目录至少包含：

- `requirement.md`：该版本完整需求文档。
- `design.md`：该版本完整设计文档。
- `research-log.md`：本轮假设、动作、决策、拒绝项与恢复说明。
- `diff.md`：相对本路线上一 retained 版本的语义差异。
- `scorecard.md`：critic 子 agent 产出的评分与保留 / 拒绝结论；editor 草稿阶段可以暂时不存在。
- `next-hypotheses.md`：下一轮候选改进假设。
- `cross-route-reference.md`：对另一条路线的参考版本、采纳项与暂缓项。

版本目录一旦产生下一版后即视为不可变。被拒绝版本不得删除，只能在 `research-log.md` 与 `scorecard.md` 中标记 rejected。下一版必须从本路线 latest retained 复制，不能从 latest rejected 复制。

每个 track 还必须维护 `phase-summaries/phase-NNN.md`。默认每次启动执行 10 轮；如果启动话术指定其他轮数，则本次执行按该轮数作为 batch size。每个 batch 完成后必须写阶段总结，包含本批方向、版本结果、保留决策、拒绝/暂缓项、跨路线信号、下一批方向和 context reset packet。

每个 batch 的 N 个普通版本全部完成并写完阶段总结后，必须生成一个压缩基线 `baseline-vNNN/`。这里的 N 是 phase 编号，例如 phase-001 生成 `baseline-v001`。普通 `vNNN/` 是 phase-local 过程编号，每个新大轮次从 `v001` 重新开始；例如 10 轮 `v001-v010` 压缩为 `baseline-v001` 后，下一批普通版本仍从 `v001` 开始。压缩基线不计入下一批 batch size，不能作为未来 compression source。

压缩完成后，当前 batch 的普通版本目录视为过程产物，默认由 `compress` 删除；审计信息保留在 `phase-summaries/phase-NNN.md` 与 `baseline-vNNN/compression.md`。只有短期审计需要时才允许通过 `--keep-process` 归档过程目录到 `process-artifacts/phase-NNN/`；无论是否归档，下一批都只能从本路线最新压缩基线或 latest retained 基线复制，且当前 batch 的普通版本路径可重新从 `v001` 开始。

用户可以为每个大轮次提供可选方向文件 `docs/autoresearch/guidance/phase-NNN.md`。`phase-002.md` 指导会产出 `baseline-v002` 的 batch；`phase-003.md` 指导会产出 `baseline-v003` 的 batch。缺失该文件不得阻塞执行，agent 必须回退读取上一阶段总结的 `Direction For Next Batch` 和最新压缩基线的 `Resume Packet`。若该文件存在，agent 必须在每轮文件化上下文重置时读取它，并把其中的优先级、禁止项、选优标准和压缩要求作为本 batch 的用户方向。

### 11.4 自动循环规则

默认执行规则：

1. 判断当前运行平台：Codex 使用 `codex` track；Claude Code 使用 `claude-code` track。
2. 新项目启动时先执行 `prepare_iteration.py init-pair`，一次性创建两条路线的 `initial-v000` 基线。
3. 从启动话术读取本次 batch size；未指定则默认 10。所有脚本命令传入同一个 `--batch-size <N>`。
4. 常规迭代只操作本路线：每个版本开始前进行文件化上下文重置，只读取本路线 latest retained、最新阶段总结、当前 batch guidance（如果存在）、上一轮 `next-hypotheses.md` 和本轮 `cross-route-reference.md`。
5. 读取另一条路线的 peer floor retained 与 peer latest retained，只作为假设输入。
6. 创建本路线下一个 `vNNN`，从本路线 latest retained 复制完整文档。
7. 只编辑当前新版本目录。
8. 完成需求文档、设计文档、研究日志、语义差异、跨路线参考与下一轮假设。
9. 不得自评；派发独立 critic 子 agent 写 `scorecard.md`。
10. 如果 critic 判定 retained，继续下一轮；如果 rejected，保留 rejected 目录并从本路线 latest retained 继续下一轮。
11. 本次 batch 达到 N 轮后，写 `phase-summaries/phase-NNN.md`，派发 Evaluator 子 agent 评优，生成 `baseline-vNNN/` 压缩基线并补全 `compression.md`，再向用户汇报阶段总结和下一批方向。

循环中不得向用户提问，也不得要求人工确认。batch 边界是计划内暂停，用于用户给方向和防止上下文漂移。平台权限弹窗、外部预算、删除文件、改代码、发布外部消息等安全边界除外。

### 11.5 跨路线参考策略

两条路线 phase 和过程版本号独立，不要求 Codex phase-002/v007 对齐 Claude Code phase-002/v007。跨路线参考规则：

- 本路线 latest retained 是唯一复制基线和评分基线。
- peer floor retained：另一条路线中 phase/timeline 顺序小于等于本路线 base version 的 latest retained，用于同阶段比较；普通 `vNNN` 每个 phase 会重置，不能只看裸版本号。
- peer latest retained：另一条路线最新 retained，用于吸收更快路线的新想法。
- 只能把 peer 内容转化为本路线假设，不能直接复制为 retained 结论。
- 分数只在同一路线内部比较；不得比较 Codex 和 Claude Code 的 scorecard 数值高低。
- 采纳、暂缓或拒绝的 peer 想法必须写入 `cross-route-reference.md`。

### 11.6 Critic 子 agent 评分

为防止编辑者自评通胀，评分必须由独立 critic 子 agent 在新上下文中执行：

1. 编辑者完成 `requirement.md`、`design.md`、`research-log.md`、`diff.md`、`next-hypotheses.md`、`cross-route-reference.md`，但不写 `scorecard.md`。
2. 编辑者通过平台 sub-agent / Task / Agent 机制派发 critic，新上下文，不继承聊天历史。
3. critic 仅获得：当前 track、新版本目录路径、上一 retained 版本目录路径、评分 rubric 与锚点、保留规则、ambiguity-defaults-to-rejected 提示。
4. critic 仅可读本路线：`vNNN/{requirement,design,diff}.md`、`v(prev)/{requirement,design,next-hypotheses}.md`。
5. critic 禁止读：`vNNN/research-log.md`、`vNNN/next-hypotheses.md`、`vNNN/cross-route-reference.md`、peer track 文件、聊天历史、编辑者推理草稿。
6. critic 仅写：`vNNN/scorecard.md`，按模板填表并给出 `Decision: retained | rejected` 与 `Reason:`。
7. 编辑者不得在同一轮内改写、反驳或重写 critic 的 scorecard；唯一回应方式是开下一轮迭代。

### 11.7 评分维度与保留规则

每轮必须按 1-5 分记录，分数锚点见 `references/doc-loop.md`：

- 需求清晰度。
- 架构一致性。
- 实现就绪度。
- 可测试性与验收标准。
- 风险覆盖。
- 恢复与可观测性。
- v1 范围控制。

保留规则：

- 仅与本路线上一 retained 版本比较。
- 至少有一个维度严格上升。
- 任何维度下降不得超过 1 分。
- 任何维度不得跌至 3 以下。
- 模糊即 rejected。

### 11.8 运行风险信号

以下情况只作为风险信号，不自动停止：

- 连续 3 个 retained 版本所有维度评分都未上升。
- 连续 5 个版本被 critic 拒绝。
- 总版本数达到 50。

命中风险信号时，必须写入 `research-log.md` 并继续迭代。只有用户明确停止、平台限制、外部预算、安全边界或上下文限制才允许暂停。

### 11.9 验收标准

文档 AutoResearch 能力完成后，至少应能演示：

1. Codex 和 Claude Code 均能发现或直接使用 `autoresearch-docs` skill。
2. `prepare_iteration.py init-pair` 能同时创建 Codex 与 Claude Code 路线基线。
3. `prepare_iteration.py init-pair` 能在半初始化项目中跳过已有完整基线并补齐缺失 peer。
4. `prepare_iteration.py init --track <track>` 只创建指定路线，不隐式写 peer route。
5. `prepare_iteration.py next --track <track>` 只在对应 track 下创建新版本，且 latest 非基线版本没有有效 critic decision 时拒绝继续。
6. 如果某版本 `Decision: rejected`，下一版从本路线 latest retained 复制，而不是从 rejected 目录复制。
7. `verify --track <track>` 能拒绝缺失 scorecard、模糊 decision、缺失评分维度，以及不满足 retained 评分规则的版本。
8. `index --track <track>` 能同时刷新 `index.md` 与 `state.json`。
9. 每轮都有完整 `requirement.md`、`design.md`、`research-log.md`、`diff.md`、`next-hypotheses.md`、`cross-route-reference.md`，并由 critic 写 `scorecard.md`。
10. `phase-summary --track <track> --batch-size <N>` 能在每个 batch 后生成阶段总结。
11. 默认 batch size 为 10，启动话术指定轮数时能覆盖默认值。
12. `compress --track <track> --batch-size <N> --source-version <vNNN>` 能在阶段总结后生成 `baseline-vNNN/`，且拒绝把已压缩 baseline 再次作为 source。
13. 压缩后普通过程版本号在新大轮次从 `v001` 重新开始；若保留过程产物，旧候选窗口必须先归档到 `process-artifacts/phase-NNN/`，不能留在 active track root 内阻塞新 `v001`。
14. `docs/autoresearch/guidance/phase-NNN.md` 缺失时不阻塞，存在时会被 `status` / `verify` 显示并在上下文重置中读取。
15. 每个版本开始前能从文件恢复上下文，不依赖上一轮聊天记忆。
16. 不需要用户确认即可继续创建当前 batch 内的普通版本。
17. 不会覆盖历史版本。
18. 不会静默修改项目根 `requirement.md` 与 `design.md`。
19. Codex 与 Claude Code 可以版本号不同但相互参考 retained 结果。
