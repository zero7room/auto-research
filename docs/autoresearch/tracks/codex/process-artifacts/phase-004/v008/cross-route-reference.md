# Cross-Route Reference

Track: codex
Base version: v006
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

- No peer text adopted directly. Peer phase-004 saturation confirms that rejected all-5 candidates should be treated as compression material, not as automatic baseline commitments.

## Deferred Or Rejected From Peer

- Retry-scheduler/provider-specific workflow ideas remain deferred because codex phase-004 is scoped to implementation-slice closure for already-adopted hardening rules.
- Peer draft v009 was not used as a source because own-track v006 is the only scoring base and peer drafts are not retained signals.
