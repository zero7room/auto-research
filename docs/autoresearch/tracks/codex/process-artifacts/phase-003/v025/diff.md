# Semantic Diff

Base version: v001
New version: v025

## Added

- Requirement candidate addendum: PlanRevision Archive Transaction (plan revision and artifact archive atomicity).
- Design candidate addendum: Adds `PlanRevisionChange` transaction with archive manifest, previous active revision, new active revision and recovery matrix.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
