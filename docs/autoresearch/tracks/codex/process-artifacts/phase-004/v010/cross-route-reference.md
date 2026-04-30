# Cross-Route Reference

Track: codex
Base version: v006
Peer track: claude-code
Peer latest retained: baseline-v004
Peer floor retained: baseline-v004

## Strategy

- Use own-track latest retained version as the only base for copying and scoring.
- Use peer-track references only as hypothesis input; never copy peer changes directly without rewriting them into this track's version and passing this track's critic.
- Compare scores only within the same track. Do not compare Codex vNNN scores with Claude Code vMMM scores.
- Prefer peer floor retained by phase/timeline order for like-for-like comparison. Also scan peer latest retained for newer ideas if it is ahead.
- Adopted ideas MUST be paraphrased in this track's voice. Never copy peer wording verbatim; if the borrowed text reads identically across tracks, the dual-track value is gone.

## Adopted From Peer

- No peer text adopted. Peer route already having a `baseline-v004` is used only as a timing signal that codex should close phase-004 after this round.

## Deferred Or Rejected From Peer

- Peer retry/provider workflow ideas remain outside codex phase-004 compression because the codex candidate map is focused on retained spine plus already-explored hardening slices.
- Peer baseline details were not read or copied into v010, so scoring remains within codex track only.
