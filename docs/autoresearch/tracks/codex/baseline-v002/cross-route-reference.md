# Cross-Route Reference

Track: codex
Base version: v015
Peer track: claude-code
Peer latest retained: baseline-v002
Peer floor retained: baseline-v001

## Strategy

- Use own-track latest retained version as the only base for copying and scoring.
- Use peer-track references only as hypothesis input; never copy peer changes directly without rewriting them into this track's version and passing this track's critic.
- Compare scores only within the same track. Do not compare Codex vNNN scores with Claude Code vMMM scores.
- Prefer peer floor retained for like-for-like comparison. Also scan peer latest retained for newer ideas if it is ahead.
- Adopted ideas MUST be paraphrased in this track's voice. Never copy peer wording verbatim; if the borrowed text reads identically across tracks, the dual-track value is gone.

## Adopted From Peer

- Peer baseline-v002 reinforced the conservative compression rule: keep a mechanically safe source as the baseline spine and only synthesize rejected ideas when their schema/state/event/recovery/test support is complete.

## Deferred Or Rejected From Peer

- Peer retry-scheduler-specific backlog is not imported into Codex baseline-v002.
- Peer HA/runbook and v2 deployment material remains out of v1 scope.
