# Semantic Diff

Base version: v001
New version: v009

## Added

- Requirement candidate addendum: Channel Config Recovery Matrix (channel config and secret rotation crash windows).
- Design candidate addendum: Adds channel config recovery matrix covering prepared-only, active-without-commit, committed-without-event, missing secret material and disabled provider.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
