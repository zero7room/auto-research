# Semantic Diff

Base version: v001
New version: v027

## Added

- Requirement candidate addendum: Budget Overflow Approval (critical node semantics for budget overflow).
- Design candidate addendum: Adds BudgetOverflowDecision with projected/limit values, approval scope and allowed next actions.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
