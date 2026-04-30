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

- No direct peer wording adopted; peer conservative compression principle remains the only carried signal. Peer baseline-v002 强调从机械安全基线出发，rejected hypothesis 必须重新通过当前 track 才能成为 baseline。本轮借鉴该原则，先补一致性登记表，而不是直接吸收 peer retry backlog。

## Deferred Or Rejected From Peer

- Peer retry backlog remains deferred unless rewritten in Codex phase-003 compression. Peer retry scheduler 的 blockedReason、SSE custom、stale lock 和 migration backlog 暂不并入 Codex v001；Codex phase-003 起点优先处理 baseline-v002 自身的 replay / event / startup 一致性。
