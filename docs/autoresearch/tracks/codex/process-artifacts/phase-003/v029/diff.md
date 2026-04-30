# Semantic Diff

Base version: v001
New version: v029

## Added

- Requirement candidate addendum: OpenAPI Preconditions (endpoint preconditions mapped to state machine).
- Design candidate addendum: Adds endpoint precondition table for confirm, retry, cancel, approve critical node, accept result, revise result and channel config.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
