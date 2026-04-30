# Semantic Diff

Base version: v001
New version: v022

## Added

- Requirement candidate addendum: Runtime Fencing Report (runtime lock and fencing token startup report).
- Design candidate addendum: Adds `runtime-fencing-report.json` with previous token seed, new epoch, lock holder and stale writer counts.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
