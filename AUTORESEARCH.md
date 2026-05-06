# 通用文档自升级说明

这份说明已去除当前项目的特定需求与设计内容，保留为**可跨分支复用**的通用流程。

## 使用目标

- 你先在任意分支生成新的需求/设计文档。
- 再用 `autoresearch-docs` 进行自动迭代、评分、压缩基线。
- 迭代产物统一落在 `docs/autoresearch/tracks/`，避免和业务代码强耦合。

## 文档准备规范

在开始自升级前，先准备两个源文档（文件名保持固定）：

- `requirement.md`
- `design.md`

如果你是新分支冷启动，可直接参考 `docs/spec-template.md` 的模板先落一个初稿，再启动迭代。

## 迭代目录约定

```text
docs/autoresearch/
  guidance/
    phase-002.md
    phase-003.md
  tracks/
    codex/
      index.md
      state.json
      phase-summaries/
      initial-v000/
      baseline-v001/
      v001/
      process-artifacts/
    claude-code/
      index.md
      state.json
      phase-summaries/
      initial-v000/
      baseline-v001/
      v001/
      process-artifacts/
```

## 使用入口

具体命令、批次流程、Codex/Claude Code 路径差异请统一参考：

- `docs/autoresearch/README.md`

这样后续只维护一份使用说明，避免命令漂移。

## 迁移到新分支建议

1. 基于 `docs/spec-template.md` 创建新分支自己的 `requirement.md` 和 `design.md`。
2. 可选新增 `docs/autoresearch/guidance/phase-NNN.md` 指定本轮方向。
3. 执行 `init-pair` 或继续 `next`，进入自动迭代。
