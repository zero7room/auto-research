# Research Log

Version: v018
Base version: v001
Status: rejected
Date: 2026-04-29T14:04:34+00:00

## Hypotheses

1. The startup scan list should be dependency-checked so repairs that depend on accepted event projection cannot run before cursor rebuild.
2. This can be evaluated as a single phase-003 hardening slice without changing the v1 product boundary.

## Actions

- Added requirement addendum for Startup Recovery Dependency Graph.
- Added design addendum with implementation notes and compression exclusion rule.

## Decisions

- Treat this as a compression candidate, not an automatic retained baseline change.

## Rejected Ideas

- Do not expand v1 scope beyond the named hardening slice.

## Cross-Route References

- Peer track is hypothesis input only; no peer text copied.

## Resume Notes

- Next iteration should continue with a different isolated hardening slice.

## Critic Verdict

- Decision: rejected

