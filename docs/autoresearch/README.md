# AutoResearch 使用说明

这份文档用于说明如何在任意分支复用文档自升级能力。

## 1. 目标

- 先准备业务文档初稿（`requirement.md`、`design.md`）。
- 再通过 `autoresearch-docs` 工具链自动迭代、评分、压缩。
- 产物统一落在 `docs/autoresearch/tracks/`，与业务代码解耦。

## 2. 前置准备

1. 基于 `docs/spec-template.md` 生成根目录文档：
   - `<repo-root>/requirement.md`
   - `<repo-root>/design.md`
2. 确认 Python 可用（`python3`）。

说明：`prepare_iteration.py` 默认读取仓库根目录这两个文件作为源文档，不会去 `docs/` 子目录自动查找同名文件。

可直接用下面方式初始化：

```bash
cp docs/spec-template.md /tmp/spec-template.md
# 按模板内容分别整理为两个文件后，放到仓库根目录：
# ./requirement.md
# ./design.md
```

## 3. 常用命令（Codex 路线）

```bash
# 初始化双路线基线（首次执行）
python3 .agents/skills/autoresearch-docs/scripts/prepare_iteration.py init-pair --root . --batch-size 10

# 生成下一轮（会在 tracks/codex 下创建 vNNN）
python3 .agents/skills/autoresearch-docs/scripts/prepare_iteration.py next --track codex --root . --batch-size 10

# Critic 打分后刷新索引和状态
python3 .agents/skills/autoresearch-docs/scripts/prepare_iteration.py index --track codex --root . --batch-size 10

# 到达批次边界后写阶段总结
python3 .agents/skills/autoresearch-docs/scripts/prepare_iteration.py phase-summary --track codex --root . --batch-size 10

# Evaluator 选优后压缩基线
python3 .agents/skills/autoresearch-docs/scripts/prepare_iteration.py compress --track codex --root . --batch-size 10 --source-version v007

# 校验当前路线状态
python3 .agents/skills/autoresearch-docs/scripts/prepare_iteration.py verify --track codex --root . --batch-size 10
```

> 如果这次只想跑 5 轮，把所有 `--batch-size 10` 改为 `--batch-size 5`。

## 4. Claude Code 路线

Claude Code 使用同样流程，脚本路径改为：

```bash
python3 .claude/skills/autoresearch-docs/scripts/prepare_iteration.py ...
```

## 5. 可选方向文件

可在 `docs/autoresearch/guidance/phase-NNN.md` 给下一批迭代提供方向，例如：

- 保留哪些设计原则
- 本批重点收敛哪些风险
- 明确禁止哪些扩展

缺失 guidance 不会阻塞流程。

## 6. 跨分支复用建议

1. 新分支创建新的 `requirement.md` / `design.md`。
2. 先运行 `init-pair`（若该分支无历史）。
3. 按 `next -> index -> phase-summary -> compress` 迭代。
4. 只在你明确需要时，把某个版本提升为主文档。

