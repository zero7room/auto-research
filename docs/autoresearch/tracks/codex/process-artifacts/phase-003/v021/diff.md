# Semantic Diff

Base version: v001
New version: v021

## Added

- Requirement candidate addendum: Observability Dashboard Minimum (minimum dashboard rows for v1 operations).
- Design candidate addendum: Adds dashboard rows for guard, executor, replay, TaskList repair, channel jobs, policy repair, usage and context compaction.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
