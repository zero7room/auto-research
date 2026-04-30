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

- Peer `claude-code/baseline-v003` emphasizes fail-closed user-signal handling. Codex v003 adopts the safety posture only, expressed as stale fencing token, terminal task and race-lost checks in `TaskControlChange`.

## Deferred Or Rejected From Peer

- Deferred peer retry-scheduler-specific schema, metrics and backlog because codex v003 is repairing generic transaction surfaces from baseline-v003.
