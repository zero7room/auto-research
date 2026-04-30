# Cross-Route Reference

Track: codex
Base version: v001
Peer track: claude-code
Peer latest retained: baseline-v002
Peer floor retained: baseline-v002

## Strategy

- Use own-track latest retained version as the only base for copying and scoring.
- Use peer-track references only as hypothesis input; never copy peer changes directly without rewriting them into this track's version and passing this track's critic.
- Compare scores only within the same track. Do not compare Codex vNNN scores with Claude Code vMMM scores.
- Prefer peer floor retained by phase/timeline order for like-for-like comparison. Also scan peer latest retained for newer ideas if it is ahead.
- Adopted ideas MUST be paraphrased in this track's voice. Never copy peer wording verbatim; if the borrowed text reads identically across tracks, the dual-track value is gone.

## Adopted From Peer

- Peer phase-002 的 retry 状态收敛提示：状态枚举必须能区分 retryable failure、blocked、terminal 和 repair-needed。Codex 本轮只吸收这种建模原则，不复制 peer retry 文案。

## Deferred Or Rejected From Peer

- Peer blockedReason / SSE custom 三动作继续保留为未来候选；Codex v002 只处理跨域状态枚举一致性。
