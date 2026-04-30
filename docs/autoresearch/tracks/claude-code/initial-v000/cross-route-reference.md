# Cross-Route Reference

Track: claude-code
Base version: initial-v000
Peer track: codex
Peer latest retained: initial-v000
Peer floor retained: initial-v000

## Strategy

- Use own-track latest retained version as the only base for copying and scoring.
- Use peer-track references only as hypothesis input; never copy peer changes directly without rewriting them into this track's version and passing this track's critic.
- Compare scores only within the same track. Do not compare Codex vNNN scores with Claude Code vMMM scores.
- Prefer peer floor retained for like-for-like comparison. Also scan peer latest retained for newer ideas if it is ahead.

## Adopted From Peer

- 

## Deferred Or Rejected From Peer

- 
