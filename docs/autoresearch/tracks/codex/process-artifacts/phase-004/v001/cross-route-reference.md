# Cross-Route Reference

Track: codex
Base version: baseline-v003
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

- Peer `claude-code/baseline-v003` keeps rejected hypotheses outside the baseline until a future ordinary version makes them pass critic. Codex v001 follows the same conservative posture by translating only already-adopted codex baseline-v003 replay/state rules into implementation slices.

## Deferred Or Rejected From Peer

- Deferred peer retry-scheduler backlog. It is useful for the peer route's product direction but would expand codex phase-004 beyond the requested baseline-v003 implementation-slice work.
