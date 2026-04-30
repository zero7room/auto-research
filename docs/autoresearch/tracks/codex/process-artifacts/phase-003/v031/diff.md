# Semantic Diff

Base version: v001
New version: v031

## Added

- Requirement candidate addendum: Guard Fallback Fixtures (explicit command parser fixtures under LLM outage).
- Design candidate addendum: Adds fallback fixture families for confirm task/plan, cancel, approve critical node, accept result, revise result and status.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
