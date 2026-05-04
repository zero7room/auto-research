# 终结版本合成报告（final-v001）

版本：final-v001
日期：2026-05-02
状态：terminal — 不再进入下一批 ordinary 迭代
合成来源：

- `docs/autoresearch/tracks/codex/baseline-v004/`（codex 路线第 4 期压缩基线）
- `docs/autoresearch/tracks/claude-code/baseline-v004/`（claude-code 路线第 4 期压缩基线）

---

## 0. TL;DR

两条路线（codex / claude-code）在 4 个 phase × ~10–33 ordinary 轮次 / phase 的双子星螺旋迭代后均达到 7 维全 5 饱和（saturation），且 phase-summary 报告 0 contradictions。再继续 ordinary 迭代会被 retain gate 机械 rejected，无法严格上升任何维度。本目录是双路线终结合成产出：

- `requirement.md` 与 `design.md`：以 claude-code/baseline-v004 为内容基（cumulative 累积自 v001-v010，已合并 9 项 backlog + v001 retain）。
- `appendix-codex-additions.md`：codex/baseline-v004 独有的"复合切片 + readiness 处置 + UsageLedger 隐私 + ExecutorContextSnapshot 钉版 + replay/state 实现矩阵"层，作为 design.md 的结构化补丁追加。
- `synthesis.md`（本文件）：合成依据、双路线分歧处理、validation acceptance 编号映射、v2 RFC backlog。

终结判定不等于"实现完成"。它表示"文档迭代收敛"——后续工作应转入实现切片落地（repo module / fixture / OpenAPI / acceptance 测试），不再追加文档候选。

---

## 1. 双路线对照

| 维度 | codex/baseline-v004 | claude-code/baseline-v004 |
| --- | --- | --- |
| 机械源 | v009（v006 retained spine + v001 replay/state matrix + 重写 v004/v005/v007/v008 候选） | v010（v001 retained + v002-v010 cumulative 全量） |
| 合成策略 | 复合切片 + readiness disposition gate（ready / rewrite_required / backlog / excluded） | append-only cumulative 全合并 |
| 主线（retained） | v001（replay/state implementation slice matrix）+ v006（usage/context privacy + ExecutorContextSnapshot pinning） | v001（plan_update × retry 配额重置事务） |
| 验收编号 | 1-67（含 51-67 的 replay/state、composite slice、readiness gate） | 1-56（含 40-56 的 retry × 用户动作 + ops + 非 retry 失败模式） |
| 行数 | 1114 (req) + 2751 (design) | 774 (req) + 2396 (design) |
| 7-dim 评分 | 全 5（v006、v007-v009 全 5；v010 因 unmapped-candidate 冲突回落 4） | 全 5（v001 retain；v002-v010 因 saturation 机械 rejected） |
| 0 contradictions | yes（baseline 内部）；v002/v003 transaction alias 与 v010 unmapped-candidate 已剔除 | yes（v001 至 v010 byte-identical append-only） |
| 独有内容 | composite slice map + UsageLedger 隐私拒绝 + ExecutorContextSnapshot 钉版 + 状态枚举 registry + replay register loader | retry × notify 节流 + events.jsonl 64MB/30d 归档 + lastFailureReason PII 脱敏 + retry 不级联 subagent 注脚 + Grafana JSON 5 行 + 3 告警 + retry runbook 5 SOP + retry-history view API + channel 重投递幂等 + SSE 因果序违规 + artifact 漂移检测 + skill load 风暴隔离 |
| 适合作为 base | 结构骨架 + 隐私/上下文风险闭环 | 操作面饱和内容 + retry 全闭环 |

两条路线本质上把同一套需求按不同视角做了完整拆解。codex 偏"结构治理"，claude-code 偏"操作饱和"。两侧没有冲突；它们覆盖**互补的 gap**。

---

## 2. 合成规则

1. **内容基采用 claude-code/baseline-v004**：操作面饱和内容（retry / SSE ack / owner 校验 / notify 节流 / events.jsonl 归档 / PII 脱敏 / Grafana / runbook / 非 retry 失败模式）已 cumulative 累积 v001-v010，且 phase-summary 报告 0 contradictions，是终结版本最具实施可执行性的"实然"层。
2. **结构补丁来自 codex/baseline-v004**：composite slice + readiness disposition gate + UsageLedger 隐私拒绝 + ExecutorContextSnapshot 钉版 + replay/state implementation matrix 是 codex 路线独有的"应然"治理层，落到 `appendix-codex-additions.md`。这些规则的作用是约束未来 phase-005+ 候选必须经过 readiness gate 才能进 baseline，避免 saturation 阶段持续追加候选。
3. **不重复编号**：claude-code 验收 1-56 与 codex 验收 1-67 在 1-39 区间高度重合（同源），在 40-56 / 57-67 区间互补。终结版本验收编号采用 claude-code 的 1-56（直接复制于 `requirement.md`）+ codex 的 57-67（追加在 `appendix-codex-additions.md` 第 §2 节，并显式标注"附录验收编号 A-57 至 A-67，与 claude-code 主线 1-56 不冲突"）。
4. **冲突解决**：claude-code §16.1-16.3 SSE ack + replay 与 codex §10.2.5 SSE/read-model projection 是同一主题的两种实现：claude-code 把 SSE 升到双向 ack + replay（具体握手协议），codex 把 SSE 写成 `SseProjectionEnvelope` + `AcceptedCursor`（结构骨架）。终结版本同时保留：claude-code 的握手协议作为 v1 实现合同，codex 的 envelope/cursor 类型作为 schema 锚点（见 `appendix-codex-additions.md` §3）。
5. **`plan_update × retry` 路径**：claude-code 选择"启动期事务化重置"（§9.1 步骤 a-e），codex 选择"audit-driven repair fiber"（持续修复 fiber）。两者在 phase-004 cross-route 信号中显式标注"不直接互通"。终结版本采用 claude-code 路径作为 v1 实现合同（已是 cumulative 主线），codex 的 audit-driven repair fiber 移入 v2 RFC backlog（见 §5）。
6. **保留 baseline 黑白名单**：phase-001 / phase-002 / phase-003 起承接的 16 项硬拒绝（多机部署、Slack/企业微信 provider、prompt 版本化、模型路由、自动 promote、数据库审计、合并 jsonl、subagent 深度 ≥ 2、独立 RetryPolicy、Plan revision patch、多 active task、企业级 RBAC、SLA budget split、per-tenant retry 配额、retry storm circuit breaker、retry × thread 共享、SkillManifest retry_override）和 phase-004 显式 6 项 v1 不做（multi-host、circuit breaker、SLA budget split、per-tenant retry 配额、retry × thread、独立 RetryPolicy）双向继承，phase-005+ 不允许再次提案。

---

## 3. validation acceptance 编号映射

| 编号区间 | 来源 | 主题 |
| --- | --- | --- |
| 1-39 | 同源（两路线 byte-identical） | thread / task / plan / TaskList / ChangeRecord / ArtifactRecord / 守卫 / CriticalNodePolicy / ChannelJob / SSE 续传 / channel config 事务 / subagent 边界 / 工具授权 / upload 隔离 / context compaction / usage ledger 基础 |
| 40 | claude-code | plan_update × retry 配额重置事务（v001） |
| 41 | claude-code | SSE ack + replay 客户端可靠性（v002）— 与 codex §10.2.5 SSE projection 共生 |
| 42 | claude-code | POST 三动作 owner 两阶段校验（v003） |
| 43 | claude-code | retry × notify 节流 15min 窗口 + 全局 30 RPM（v004） |
| 44 | claude-code | events.jsonl 64MB / 30d 归档（v005） |
| 45 | claude-code | lastFailureReason 6 类 PII 脱敏（v006） |
| 46-49 | claude-code | retry 边界 4 注脚 — 不级联 subagent / budget 互斥 / ordering 不重排 / policy 重审（v007） |
| 50 | claude-code | FailureClassClassification eval 200 样本 + 阈值（v008） |
| 51-52 | claude-code | retry runbook 5 SOP + retry-history view API（v009） |
| 53-56 | claude-code | 非 retry 失败模式：channel 重投递幂等 / SSE 因果序违规 / artifact 漂移 / skill load 风暴（v010） |
| A-57 至 A-67 | codex（追加） | 见 `appendix-codex-additions.md` §2 — replay register loader + event cursor + state enum registry + composite slice gate + UsageLedger 隐私 + ExecutorContextSnapshot pinning |

合并后总验收数 = 67 条（1-56 主线 + A-57 至 A-67 附录）。

---

## 4. 关键决策摘要（按重要性递减）

1. **terminal 状态**：两路线均 7 维全 5 饱和；retain gate 机械阻塞；终结版本是双路线合成定稿，phase-005+ 不再走 ordinary 迭代。
2. **retry 体系全闭环**：plan_update × retry 配额重置事务 + cancel/pause 优先级 + subagent 不级联 / budget 互斥 / ordering / policy 重审 4 注脚。
3. **客户端体系**：SSE ack + replay（双向握手）+ POST 三动作 owner 校验 + task_blocked + suggestedActions。
4. **长期运行**：events.jsonl 64MB / 30d 归档（atomic rename + gzip + 重启包含 archive 回放）+ retry × notify 节流（15min + 30 RPM）。
5. **合规与隐私**：lastFailureReason 6 类 PII 写盘前脱敏 + UsageLedger 拒绝 prompt / tool args / tool result / secret / PII 投影。
6. **运维基建**：Grafana JSON 5 行仪表盘 + 3 告警 + retry runbook 5 SOP + retry-history view API + FailureClassClassification eval 200 样本。
7. **结构治理（codex 层）**：composite slice readiness disposition gate（ready / rewrite_required / backlog / excluded）+ replay register loader + state enum registry + ExecutorContextSnapshot 启动钉版（compaction 不影响已运行 executor）。
8. **非 retry 稳定性**：channel inbound 重投递幂等 / SSE replay 因果序违规 P0 化 / artifact 漂移启动扫描 sha256 mismatch / skill load 风暴单 skill 失败 fallback 缓存。
9. **v1 黑白名单锁定**：22 项硬拒绝（phase-001 至 phase-004）保持不引入；任何 v2 RFC 不允许 backport 进 v1。

---

## 5. v2 RFC backlog（不进 v1 final cut）

由 claude-code phase-summary 与 codex phase-summary 双向登记的下一阶段 RFC 候选：

1. **v1 release-cut 边界审计**（建议先做）：把 §23.1 6 项 v1 不做 + 9 条 v1 retry 白名单 + phase-001-004 16 项硬拒绝集中到一份"v1 final cut" 文档，作为 release 前最后一道闸；不引入新内容，仅整理。
2. **客户端 SSE → WebSocket v2 RFC**：v1 已把 SSE 升到 ack + replay；v2 WebSocket 路径必须保证 v1 客户端不破坏（双协议共存）。
3. **多机 standby master + fencingToken HA RFC**：fencingToken + retry-scheduler.lock 已是 v1 单机基础，v2 多机扩展自然延伸。
4. **skill 市场 / trust list / 沙箱 RFC**：v1 简化为本地 schema 校验；v2 沙箱执行 + trust list。
5. **audit-driven repair fiber**（来自 codex）：对应 plan_update × retry 配额重置的"持续修复"路径；v1 已采用 claude-code 启动期事务化路径，v2 可考虑替换为 fiber 模式以应对长生命周期 task。
6. **复合切片 → 实现 task map**：phase-005 候选 — 把每个 `BaselineV004CompositeSlice` 转成 repo-module task map / fixture 目录 / OpenAPI / acceptance 测试执行顺序（属于实现期工作，不是文档迭代）。

---

## 6. 合成质量门禁

- **requirement / design 一致性**：是。`requirement.md` 验收 1-56 与 `design.md` §16.1-16.4 / §17.6 / §18.4 / §19.1-19.2 / §23.2.8d-p / §10.2 ExecutorEvent union 完全对齐；`appendix-codex-additions.md` 验收 A-57 至 A-67 单独对齐 codex baseline-v004 §8.8 / §8.9 / §10.2.5。
- **未继承未解决冲突**：是。v002/v003 transaction alias 与 v010 unmapped-candidate exception 已剔除（codex 压缩报告显式排除）；claude-code v001-v010 cumulative 0 contradictions（phase summary 验证）。
- **v1 scope 边界**：是。22 项硬拒绝 + 6 项 v1 不做项保留；governance UI / RBAC / WebSocket 扩展 / multi-host / circuit breaker / 独立 RetryPolicy / SLA budget split / per-tenant retry 配额 / retry × thread / SkillManifest retry_override 显式 v2 隔离。
- **acceptance 与 recovery**：是。1-56 主线 + A-57 至 A-67 附录 + §17.5 schema migration + §17.2 stale lock + §17.6 events.jsonl 归档 + 12 类 §23.2.8d-p 失败模式 + 4 类 v010 非 retry 失败模式 + replay register / state enum / composite slice gate（codex 层）全部 recovery 路径独立可测。
- **next-round hypotheses 与 baseline 分离**：是。v2 RFC backlog 在 §5 集中登记，不与 1-56 / A-57 至 A-67 验收主线混编。

---

## 7. 文件清单

```text
docs/autoresearch/final-v001/
├── requirement.md              # claude-code/baseline-v004 内容基（v1 验收 1-56 + cumulative）
├── design.md                   # claude-code/baseline-v004 内容基（§16.1-16.4 / §17.6 / §18.4 / §19.1-19.2 / §23.2.8d-p）
├── appendix-codex-additions.md # codex/baseline-v004 结构补丁（composite slice + readiness gate + UsageLedger 隐私 + 上下文钉版 + replay/state matrix + 验收 A-57 至 A-67）
└── synthesis.md                # 本文件
```

读取顺序：synthesis.md → requirement.md → design.md → appendix-codex-additions.md。

---

## 8. terminal 后续动作

- **不要再创建新的 `tracks/codex/vNNN/` 或 `tracks/claude-code/vNNN/` 目录**；两路线已 terminal，phase-005+ ordinary 迭代不再启动。
- **若需扩展 v1 实现切片**，从 `appendix-codex-additions.md` 的 7 个 `BaselineV004CompositeSlice` 出发，转成 repo-module 实现任务（属于实现期工作，归 engineering 而非 autoresearch）。
- **若需 v2 RFC**，从 §5 backlog 启动新 track（如 `tracks/v2-rfc/...`），与 v1 baseline 物理隔离，避免污染 v1 final cut。
- **存档**：`tracks/codex/process-artifacts/phase-004/` 已含 phase-004 v001-v010 完整审计记录（`--keep-process` 保留）；claude-code 路线 process 版本已在 compress 时归档；两路线 phase-summaries/phase-001 至 phase-004 完整保留作为决策依据。

---

## 9. 终结依据声明

终结判定基于以下硬证据，而非主观判断：

1. **state.json 双路线一致**：`completedPhases=4`、`currentBatch=5`、`activeVersion=baseline-v004`、`consecutiveRejected=0`、`consecutiveFlatRetained=0`。
2. **saturation 阻塞**：claude-code phase-004 v002-v010 全部 7 维全 5 但 cumulative 累积无法严格上升任何维度，全部机械 rejected；codex phase-004 v007/v008/v009 同样 7 维全 5 + saturation rejected。继续 ordinary 迭代会反复触发 saturation 模式。
3. **0 contradictions**：双路线 phase-summary 均报告 baseline-v004 0 contradictions（spot-check §9.1 / §10.2 / §19 / §23.2.8d byte-identical）。
4. **黑白名单 22 项硬拒绝稳定**：phase-001 至 phase-004 累积的"v1 不做"清单从未被新候选挑战；继续追加候选只会重复触发已知拒绝。
5. **跨路线 cross-route 信号收敛**：两路线 phase-004 cross-route reference 仅作时序信号使用，未引入 peer 文本；双路线在 retry 全闭环 / 客户端可靠性 / 长期运行 / 合规 / 运维 / 非 retry 稳定性 6 个主题上独立达成等价收敛。
6. **结构 + 操作两层互补完整**：codex 提供"应然"治理层（composite slice / readiness gate / 隐私 / 上下文 / replay registry），claude-code 提供"实然"操作层（retry / SSE / owner / notify / events.jsonl / PII / runbook / 非 retry）；合成后无 gap 需要再迭代填补。

满足以上 6 项硬证据 → terminal 判定成立。
