# Semantic Diff

Base version: v001
New version: v014

## Added

- Requirement candidate addendum: Subagent Result Ledger (subagent summary-only archival and budget accounting).
- Design candidate addendum: Adds `SubagentResultRecord`, timeout recovery, summary-only invariant and budget projection hooks.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
