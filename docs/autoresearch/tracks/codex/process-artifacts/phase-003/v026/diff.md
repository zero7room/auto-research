# Semantic Diff

Base version: v001
New version: v026

## Added

- Requirement candidate addendum: ChangeRecord Consistency (ChangeRecord links across guard, plan revision and artifacts).
- Design candidate addendum: Adds consistency rules requiring sourceMessageId, guardDecisionId, previous/new revision and archive ids to resolve during startup.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
