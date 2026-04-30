# Research Log

Version: v005
Base version: v001
Status: rejected
Date: 2026-04-29T14:04:34+00:00

## Hypotheses

1. SSE projection contracts bind every client `values` and `custom` payload to an accepted EventEnvelope cursor, a replay matrix row id and a schemaVersion. Stale raw events remain audit-only and never produce client state.
2. This can be evaluated as a single phase-003 hardening slice without changing the v1 product boundary.

## Actions

- Added requirement addendum for SSE Projection Contract.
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

- Reason: Base v001 is already a saturated 5/5 retained version, and v005 does not score strictly higher in any dimension, so the retain rule cannot be satisfied.

