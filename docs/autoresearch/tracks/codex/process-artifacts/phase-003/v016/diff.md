# Semantic Diff

Base version: v001
New version: v016

## Added

- Requirement candidate addendum: Binding Claim Repair (chat-claim and binding consistency repair).
- Design candidate addendum: Adds claim repair outcomes orphaned, duplicate_claim, missing_binding and disabled_provider with diagnostics.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
