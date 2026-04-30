# Semantic Diff

Base version: v001
New version: v006

## Added

- Requirement candidate addendum: Result Acceptance API Contract (owner-only result acceptance endpoints and events).
- Design candidate addendum: Adds `ResultAcceptanceCommand` and endpoint preconditions for `/api/tasks/{id}/result/accept` and `/api/tasks/{id}/result/revise`; tests bind API, guard command and event projection.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
