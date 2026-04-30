# Research Log

Version: v012
Base version: v001
Status: rejected
Date: 2026-04-29T14:04:34+00:00

## Hypotheses

1. Usage ledger projection needs idempotent sourceEventId handling, privacy field rejection and budget adjustment ordering before budget_overflow policy evaluation.
2. This can be evaluated as a single phase-003 hardening slice without changing the v1 product boundary.

## Actions

- Added requirement addendum for Usage Ledger Projection.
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

- Reason: v001 is already a saturated 5/5 retained version, and v012 does not score strictly higher in any dimension.

