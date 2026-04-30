# AI 自进化文档系统架构说明

**主题**：双子星螺旋进化（Binary-Star Helix Evolution）  
**版本**：1.3  
**日期**：2026-04-29  
**状态**：已落地，可运行

---

## 1. 摘要

本项目在 `requirement.md` 与 `design.md` 主文档之外，构建了一套**自进化文档系统**：

- Codex 与 Claude Code 各自维护独立版本路线，可以并行迭代、相互只读参考。
- 每个版本由 **Editor Agent** 改写，由 **Critic 子 Agent** 在独立上下文中评分。
- 每次启动只跑一个 batch；未指定时默认 10 个普通迭代轮次，启动话术指定轮数时按指定轮数执行。
- 每个 batch 结束后写 `phase-summary` 阶段总结，再由 Evaluator 子 agent 评优生成可用、无已知矛盾的 `baseline-vNNN` 复合压缩基线，暂停给用户建议。
- 每个版本开始前从文件重建上下文，不依赖上一轮聊天记忆，降低上下文溢出和漂移。

该系统用于在工程实现前持续提升需求与设计文档的可执行性。

---

## 2. 核心原则

| 原则 | 含义 |
| --- | --- |
| 双路线隔离 | Codex 只写 `tracks/codex/`，Claude Code 只写 `tracks/claude-code/`。 |
| 角色分离 | Editor 改文档；Critic 独立评分；Editor 不自评、不改 scorecard。 |
| 批次执行 | 未指定时默认 10 轮；话术指定 N 轮则本次按 N 轮执行。 |
| 阶段总结 | 每个 batch 完成后写 `phase-summaries/phase-NNN.md`。 |
| 轮次压缩 | 每 N 个普通迭代轮次结束时生成一个 `baseline-vNNN` 复合基线；压缩基线不计入下一批轮次，也不能再次压缩。 |
| 文件化上下文 | 每个版本从 latest retained、phase summary、next hypotheses、cross-route reference 重建上下文。 |
| 只读互参 | 两条路线可读 peer retained 文档作为假设输入，但不能复制为基线或跨路线比分。 |
| 显式提升 | 根目录 `requirement.md` / `design.md` 只有用户明确要求 promote 时才覆盖。 |

---

## 3. 目录结构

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
        phase-001.md
      initial-v000/
      baseline-v001/
      v001/          # 当前 batch 过程版本；每个 phase 重新从 v001 开始
      ...
      v010/
      process-artifacts/
        phase-001/
    claude-code/
      index.md
      state.json
      phase-summaries/
        phase-001.md
      initial-v000/
      baseline-v001/
      v001/          # 当前 batch 过程版本；每个 phase 重新从 v001 开始
      ...
      v010/
      process-artifacts/
        phase-001/
```

不存在全局 `docs/autoresearch/index.md` 或 `docs/autoresearch/state.json`。跨路线总览只通过只读命令 `status` 打印，不落盘。

`docs/autoresearch/guidance/phase-NNN.md` 是可选用户方向文件。`phase-002.md` 指导会产出 `baseline-v002` 的那一批；`phase-003.md` 指导会产出 `baseline-v003` 的那一批。缺失 guidance 时不阻塞执行，agent 回退读取上一阶段总结的 `Direction For Next Batch` 和最新 `compression.md` 的 `Resume Packet`。

每个 `vNNN/` 必须包含：

| 文件 | 写入者 | 用途 |
| --- | --- | --- |
| `requirement.md` | Editor | 完整需求文档，不是 delta。 |
| `design.md` | Editor | 完整设计文档，不是 delta。 |
| `research-log.md` | Editor | 假设、动作、决策、拒绝项、Critic 裁决摘抄。 |
| `diff.md` | Editor | 相对上一 retained 版本的语义差异。 |
| `next-hypotheses.md` | Editor | 下一轮候选改进假设。 |
| `cross-route-reference.md` | 脚本生成，Editor 补充 | peer 路线快照、采纳项、暂缓项。 |
| `scorecard.md` | Critic | 7 维度评分、Decision、Reason。 |

`baseline-vNNN/` 额外包含：

| 文件 | 写入者 | 用途 |
| --- | --- | --- |
| `compression.md` | Evaluator + Editor | 记录候选窗口、评优结果、复合规则、进化说明、质量门禁、下一批恢复包。 |

---

## 4. 批次协议

每次启动只执行一个 batch。这里的 batch size 指**普通迭代轮次**，不是目录版本号数量。

- 默认 batch size：未指定时为 10 轮。
- 启动话术指定轮数：使用指定轮数，例如“本次执行 5 轮”。
- 所有脚本命令必须传同一个 `--batch-size <N>`。
- 达到 batch 边界后必须写阶段总结，并生成一个 `baseline-vNNN` 压缩基线，再暂停等待用户建议。
- `next` 会在 `phaseSummaryDue` 存在时拒绝进入下一批。
- `next` 会在 `compressionDue` 存在时拒绝进入下一批。
- 压缩基线是 baseline reset，不算下一批的第 1 轮。

阶段总结路径：

```text
docs/autoresearch/tracks/<track>/phase-summaries/phase-NNN.md
```

阶段总结必须包含：

- `Batch Direction`：本批方向。
- `Version Outcomes`：版本结果表。
- `Retained Decisions`：保留决策。
- `Rejected Or Deferred Ideas`：拒绝或暂缓项。
- `Cross-Route Signals`：peer 路线信号。
- `Direction For Next Batch`：下一批方向。
- `Context Reset Packet`：下一次从文件恢复上下文的最小材料。

压缩基线路径：

```text
docs/autoresearch/tracks/<track>/baseline-vNNN/
```

压缩规则：

1. 触发时机是**当前 batch 的 N 个普通轮次全部结束后**：每个普通版本都有 critic 结论，`phase-summary` 已写完，随后触发 Evaluator 和 compress。
2. Evaluator 子 agent 在独立上下文评估本批候选版本。
3. 只能选择当前 batch 的非 compressed 普通版本作为 source；`baseline-vNNN` 不能再次被压缩。
4. 压缩版本的 `scorecard.md` 为 `Decision: baseline`，后续评分从该 baseline 重新开始。
5. 压缩后的 `requirement.md` / `design.md` 必须是可用的复合规则：完整、自洽、无已知 requirement/design 矛盾，不能把未补齐 schema/state/test/recovery 的想法作为基线承诺。
6. `compression.md` 必须说明进化路径：本批演进了什么、拒绝了什么、暂缓了什么、为什么压缩基线比携带全部过程版本更安全。
7. 下一批 `next` 从最新 compressed baseline 复制文档。
8. `baseline-vNNN` 的 N 是 phase 编号；普通 `vNNN` 是 phase-local 过程编号，每个新大轮次从 `v001` 重新开始。比如 10 轮 `v001-v010` 压缩为 `baseline-v001` 后，下一批仍从 `v001` 开始。

压缩完成后，中间的普通版本目录属于**过程产物**：默认由 `compress` 删除；审计摘要保存在 `phase-summaries/phase-NNN.md` 和 `baseline-vNNN/compression.md`。只有短期审计需要时才用 `--keep-process`，此时过程目录会移动到 `process-artifacts/phase-NNN/`，避免下一批重新创建 `v001` 时发生路径冲突；无论是否保留，它们都不再作为下一批主上下文入口。

---

## 4.1 用户方向文件

每个大轮次可以有一个独立 guidance 文件，不建议长期在同一个文件里增量追加正文。

```text
docs/autoresearch/guidance/
  phase-002.md
  phase-003.md
  phase-004.md
```

命名对应关系：

- `phase-002.md` 指导 `phase-002`，最终生成 `baseline-v002`。
- `phase-003.md` 指导 `phase-003`，最终生成 `baseline-v003`。
- 每个文件只指导一个大轮次；旧文件不改，新方向写到下一个 phase 文件。

推荐模板：

```markdown
# User Guidance For Phase 002

Target baseline: baseline-v002
Applies to: codex, claude-code
Batch size: 10

## Carry Forward

- 上一轮仍有效、必须继续遵守的方向。

## Priority Focus

- 本大轮最重要的 3-5 个方向。

## Explore But Control Scope

- 可以探索，但不能直接膨胀成 baseline 承诺的方向。

## Do Not Do

- 本轮明确禁止或暂缓的内容。

## Selection Criteria

- Evaluator 压缩选优时优先看什么。

## Compression Requirements

- baseline-v002 必须满足什么条件。
```

---

## 5. 文件化上下文重置

每个版本开始前都按“上下文可能已清空”处理，只从文件恢复工作上下文：

1. 本路线 latest retained / latest compressed baseline 的 `requirement.md` 和 `design.md`。
2. 本路线最新 `phase-summaries/phase-NNN.md`，如果存在。
3. 当前 batch 对应的 `docs/autoresearch/guidance/phase-NNN.md`，如果存在；不存在则不阻塞。
4. latest retained 的 `next-hypotheses.md`。
5. 新版本生成的 `cross-route-reference.md`。
6. 当前版本的 `research-log.md` 和 `diff.md`。

不要把需求或设计决策只留在聊天里。重要结论必须进入版本目录或阶段总结。

---

## 6. 双路线互参策略

每个 `cross-route-reference.md` 使用两个 peer 锚点：

- **Peer floor retained**：peer retained 版本中，phase/timeline 顺序小于等于当前 base 的最新者；普通 `vNNN` 每个 phase 会重置，不能只按裸版本号判断。
- **Peer latest retained**：peer 路线最新 retained 版本。

使用规则：

1. peer 文档只作为 hypothesis input。
2. 本路线只能从本路线 latest retained 复制和评分。
3. 借鉴 peer 思路必须用本路线语言改写，禁止 verbatim 拷贝。
4. 分数只在同一路线内部比较，不比较 Codex 与 Claude Code 的分数高低。
5. 采纳、暂缓或拒绝的 peer 想法必须写入 `cross-route-reference.md` 和 `research-log.md`。

---

## 7. Critic 评分

Critic 必须运行在独立新上下文，不继承 Editor 聊天历史。

Critic 只读：

- 新版本：`requirement.md`、`design.md`、`diff.md`。
- 上一 retained 版本：`requirement.md`、`design.md`、`next-hypotheses.md`。

Critic 禁止读：

- 新版本 `research-log.md`。
- 新版本 `next-hypotheses.md`。
- 新版本 `cross-route-reference.md`。
- peer track 文件。
- 聊天历史或 Editor 推理草稿。

评分维度：

| 维度 | 缩写 |
| --- | --- |
| Requirement clarity | Req |
| Architecture consistency | Arch |
| Implementation readiness | Impl |
| Testability and acceptance criteria | Test |
| Risk coverage | Risk |
| Recovery and observability | R&O |
| Scope control for v1 | Scope |

Retain rule：

1. 至少一个维度相对上一 retained 版本严格上升。
2. 没有维度下降超过 1 分。
3. 没有维度低于 3 分。
4. 决策或评分含糊时默认 `Decision: rejected`。

`verify` 会重新校验 retained 版本是否满足这些规则。

---

## 8. Evaluator 压缩评优

Evaluator 在每个 batch 边界运行，只负责评估和选优，不直接改文件。

Evaluator 可读：

- 本批 `phase-summaries/phase-NNN.md`。
- 本批普通候选版本的 `requirement.md`、`design.md`、`diff.md`、`scorecard.md`、`research-log.md`、`next-hypotheses.md`。
- 上一个 compressed baseline，如果存在。

Evaluator 输出：

1. selected source version。
2. 选择理由。
3. ideas to keep。
4. ideas to discard。
5. next-batch direction。

Editor 根据 Evaluator 结果运行：

```bash
python3 .agents/skills/autoresearch-docs/scripts/prepare_iteration.py compress --track codex --root . --batch-size 10 --source-version v007
```

随后补全 `baseline-vNNN/compression.md` 中的 Composite Rules、Evolution Explanation、Compression Quality Gate、Synthesis Notes。压缩基线不进入下一批候选窗口，不能再次压缩。

---

## 9. 观测与选优方法

1-5 分只做**门禁**，不要当长期排行榜。跑到几十轮以后，大量版本会集中在 4/5，这时分数上限会饱和，看不出真实能力差异。长期差异用不设上限的计数型 / 证据型 `Quality Signals` 观察，但它们不替代 retained gate。

选优顺序：

1. 先看 `verify`：不通过的路线或版本不能作为可信基线。
2. 再看 `latestRetainedVersion`：只从 valid retained 继续，不从 rejected 或违规 retained 继续。
3. 看 `phase-summaries/phase-NNN.md` 的 `Retained Decisions` 和 `Rejected Or Deferred Ideas`：判断这批到底沉淀了什么、踩过什么坑。
4. 看具体 artifact 差异：优先选择减少歧义、消除矛盾、补齐 schema / state machine / API / acceptance tests 的版本。
5. 分数相同或接近时，用 `Quality Signals` 选方向。

建议观测的 `Quality Signals`：

| 信号 | 越优表现 |
| --- | --- |
| Evidence density | 关键结论能引用到具体章节、表、状态机、字段或测试。 |
| Unresolved ambiguity count | 未决歧义更少，且剩余歧义被显式列入下一轮假设。 |
| Contradiction count | requirement 与 design、状态与事件、API 与数据模型之间矛盾更少。 |
| Acceptance-test coverage | 可验收场景更多，覆盖成功、失败、恢复和边界条件。 |
| Implementation taskability | 能直接拆成工程任务，依赖、接口、数据结构和迁移路径清楚。 |
| Novelty worth adopting | 有新结构或新约束能明显提升实现质量，而不是只扩写文字。 |

判断 Codex 与 Claude Code 哪条路线更强时，不要横向比较 4/5 分本身。更可靠的方法是：各自先取 latest valid retained，再比较 phase summary 的质量信号、被拒原因、具体文档可实现性，以及下一批方向是否清晰。

---

## 10. 工具命令

Codex 优先使用：

```bash
python3 .agents/skills/autoresearch-docs/scripts/prepare_iteration.py ...
```

Claude Code 优先使用：

```bash
python3 .claude/skills/autoresearch-docs/scripts/prepare_iteration.py ...
```

命令速查：

```bash
# 初始化双路线，默认 10 轮 batch
python3 .agents/skills/autoresearch-docs/scripts/prepare_iteration.py init-pair --root . --batch-size 10

# 创建下一版本
python3 .agents/skills/autoresearch-docs/scripts/prepare_iteration.py next --track codex --root . --batch-size 10

# Critic 写完 scorecard 后刷新 index/state
python3 .agents/skills/autoresearch-docs/scripts/prepare_iteration.py index --track codex --root . --batch-size 10

# batch 到边界后写阶段总结
python3 .agents/skills/autoresearch-docs/scripts/prepare_iteration.py phase-summary --track codex --root . --batch-size 10

# Evaluator 评优后生成压缩基线
python3 .agents/skills/autoresearch-docs/scripts/prepare_iteration.py compress --track codex --root . --batch-size 10 --source-version v007

# 健康检查
python3 .agents/skills/autoresearch-docs/scripts/prepare_iteration.py verify --track codex --root . --batch-size 10
python3 .agents/skills/autoresearch-docs/scripts/prepare_iteration.py verify --track claude-code --root . --batch-size 10

# 跨路线只读状态
python3 .agents/skills/autoresearch-docs/scripts/prepare_iteration.py status --root . --batch-size 10
```

若本次指定 5 轮，把所有命令里的 `--batch-size 10` 改为 `--batch-size 5`。

---

## 11. 启动话术

Codex 默认 10 轮：

```text
使用 autoresearch-docs skill，从当前项目开始双子星螺旋式迭代需求文档和设计文档。你是 Codex，走 codex track。本次执行 10 个普通迭代轮次，完成后写阶段总结，派 Evaluator 子 agent 评优，并生成一个 compressed baseline，然后停止等我给建议。中途不要询问，不要等待人工确认。
```

Claude Code 默认 10 轮：

```text
使用 autoresearch-docs skill，从当前项目开始双子星螺旋式迭代需求文档和设计文档。你是 Claude Code，走 claude-code track。本次执行 10 个普通迭代轮次，完成后写阶段总结，派 Evaluator 子 agent 评优，并生成一个 compressed baseline，然后停止等我给建议。中途不要询问，不要等待人工确认。
```

指定 5 轮时：

```text
使用 autoresearch-docs skill，从当前项目开始双子星螺旋式迭代需求文档和设计文档。你是 Codex，走 codex track。本次执行 5 个普通迭代轮次，完成后写阶段总结，派 Evaluator 子 agent 评优，并生成 compressed baseline，然后停止等我给建议。中途不要询问。
```

继续下一批：

```text
继续 autoresearch-docs 双子星螺旋式迭代。读取当前 batch 对应的 docs/autoresearch/guidance/phase-NNN.md（如果存在）、最新 compressed baseline、compression.md、阶段总结和 latest retained 文档；如果 guidance 不存在，则按 Direction For Next Batch 执行。本次执行 10 个普通迭代轮次，完成后写新的阶段总结，派 Evaluator 评优并生成 compressed baseline，然后停止。
```

停止并汇总：

```text
停止 autoresearch 迭代，给我汇总当前两条路线的最新 retained 版本、阶段总结、主要改进、剩余风险和下一批建议。
```

---

## 12. 自治与停止

batch 内自治规则：

- 不询问用户，不等待批准。
- 不修改源代码。
- 不静默改根目录 `requirement.md` / `design.md`。
- 不删除历史版本目录。
- 不跨 track 复制或跨 track 比分。
- 不自评，不改写 Critic 的 `scorecard.md`。

停止条件：

- 达到本次 batch 边界，并已写阶段总结和 compressed baseline。
- 用户明确说停止、暂停、收工或要总结。
- 平台轮次结束或上下文必须压缩。
- 必需命令被拒绝且无非破坏性回退。
- 继续会要求改代码、删文件、外发消息或消耗额外预算。

batch 边界是计划内暂停，不是异常早停。

---

## 13. 状态字段

每条路线的 `state.json` 包含：

| 字段 | 含义 |
| --- | --- |
| `activeVersion` | 当前最新版本目录。 |
| `baseVersion` | 当前最新版本的复制基线。 |
| `latestRetainedVersion` | 当前路线最新 retained 版本。 |
| `batchSize` | 当前命令使用的 batch size。 |
| `completedIterations` | 当前未压缩 batch 内已完成的普通版本数。 |
| `closedIterations` | 已被压缩基线候选窗口关闭的普通版本数。 |
| `completedPhases` | 已生成压缩基线的 phase 数。 |
| `currentBatch` | 当前 batch 编号。 |
| `iterationsInCurrentBatch` | 当前 batch 已完成轮数。 |
| `guidancePhase` | 当前 batch 对应的 guidance phase。 |
| `guidancePath` | 当前 batch guidance 文件路径；不存在时为 `null`。 |
| `guidancePresent` | 当前 batch guidance 文件是否存在。 |
| `phaseSummaryDue` | 到达 batch 边界但尚未写总结时显示 `phase-NNN`。 |
| `compressionDue` | 已写阶段总结但尚未生成压缩基线时显示 `phase-NNN`。 |
| `consecutiveRejected` | 从最新版本回溯的连续 rejected 数。 |
| `consecutiveFlatRetained` | retained 版本评分全持平的连续次数。 |

---

## 14. Promote 规则

AutoResearch 版本目录是研究区。根目录 `requirement.md` 与 `design.md` 是主线文档。

只有用户明确要求 promote 时，才允许：

1. 选择 `docs/autoresearch/tracks/<track>/vNNN/`。
2. 将该版本的 `requirement.md` / `design.md` 覆盖根目录同名文件。
3. 在 track-local `index.md` 或 `promotion-log.md` 记录 promoted 版本。
4. 保留原版本目录不变。

不创建共享的全局 promotion index。
