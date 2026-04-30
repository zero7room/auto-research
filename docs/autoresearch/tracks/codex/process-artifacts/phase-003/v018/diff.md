# Semantic Diff

Base version: v001
New version: v018

## Added

- Requirement candidate addendum: Startup Recovery Dependency Graph (repair order dependencies between replay surfaces).
- Design candidate addendum: Adds dependency graph edges: schema readers before event cursor, cursor before TaskList, ledger before budget overflow, config before channel jobs.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
