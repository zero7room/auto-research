# Semantic Diff

Base version: v001
New version: v032

## Added

- Requirement candidate addendum: Compression Readiness Checklist (candidate quality gate before compressed baseline).
- Design candidate addendum: Adds compression readiness checklist and exclusion rules for partial candidates.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
