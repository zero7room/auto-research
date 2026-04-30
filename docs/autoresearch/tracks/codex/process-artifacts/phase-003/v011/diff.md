# Semantic Diff

Base version: v001
New version: v011

## Added

- Requirement candidate addendum: Tool Authorization Boundary (deterministic deny versus critical-node approval).
- Design candidate addendum: Adds decision taxonomy: allowed, requires_approval, denied_deterministic, denied_policy, and tests for workspace escape and read-only violation.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
