# Semantic Diff

Base version: v001
New version: v007

## Added

- Requirement candidate addendum: Control Signal Transaction (pause/resume/cancel/revise control.json transaction safety).
- Design candidate addendum: Adds `TaskControlChange` transaction and recovery matrix for prepared without active, active without ack and stale fencing token.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
