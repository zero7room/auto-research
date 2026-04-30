# Semantic Diff

Base version: v001
New version: v033

## Added

- Requirement candidate addendum: Phase 003 Composite Candidate (safe synthesis of replay, state, client and recovery candidates).
- Design candidate addendum: Adds composite baseline rules and explicitly excludes v002 enum mismatch and v004 artifact/upload path ambiguity unless rewritten.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
