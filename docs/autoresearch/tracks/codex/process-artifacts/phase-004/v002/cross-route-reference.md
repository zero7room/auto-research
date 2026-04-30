# Cross-Route Reference

Track: codex
Base version: v001
Peer track: claude-code
Peer latest retained: baseline-v003
Peer floor retained: baseline-v003

## Strategy

- Use own-track latest retained version as the only base for copying and scoring.
- Use peer-track references only as hypothesis input; never copy peer changes directly without rewriting them into this track's version and passing this track's critic.
- Compare scores only within the same track. Do not compare Codex vNNN scores with Claude Code vMMM scores.
- Prefer peer floor retained by phase/timeline order for like-for-like comparison. Also scan peer latest retained for newer ideas if it is ahead.
- Adopted ideas MUST be paraphrased in this track's voice. Never copy peer wording verbatim; if the borrowed text reads identically across tracks, the dual-track value is gone.

## Adopted From Peer

- Peer `claude-code/baseline-v003` emphasizes user-signal priority and fail-closed recovery in retry control paths. Codex v002 adopts the safety principle only, rewriting it into generic `TaskControlChange` fencing-token and terminal-task checks.

## Deferred Or Rejected From Peer

- Deferred peer retry-scheduler backlog. It remains outside codex phase-004 scope until codex baseline-v003 implementation slices are taskable.
