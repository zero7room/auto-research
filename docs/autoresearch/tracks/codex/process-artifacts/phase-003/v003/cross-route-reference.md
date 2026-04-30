# Cross-Route Reference

Track: codex
Base version: v001
Peer track: claude-code
Peer latest retained: v001
Peer floor retained: v001

## Strategy

- Use own-track latest retained version as the only base for copying and scoring.
- Use peer-track references only as hypothesis input; never copy peer changes directly without rewriting them into this track's version and passing this track's critic.
- Compare scores only within the same track. Do not compare Codex vNNN scores with Claude Code vMMM scores.
- Prefer peer floor retained by phase/timeline order for like-for-like comparison. Also scan peer latest retained for newer ideas if it is ahead.
- Adopted ideas MUST be paraphrased in this track's voice. Never copy peer wording verbatim; if the borrowed text reads identically across tracks, the dual-track value is gone.

## Adopted From Peer

- Peer retry 状态建模提示状态枚举必须能区分 terminal、retryable、blocked 和 repair-needed；Codex v003 仅吸收该建模原则，具体状态仍围绕 Codex baseline-v002。

## Deferred Or Rejected From Peer

- Peer blockedReason / retry SSE custom 仍不并入；本轮仅修复 Codex v002 的状态 registry 自洽性。
