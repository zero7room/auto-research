# Semantic Diff

Base version: v001
New version: v015

## Added

- Requirement candidate addendum: High Impact Guard Nonce Table (nonce and owner checks for all high-impact intents).
- Design candidate addendum: Adds `PendingHighImpactAction` table with owner, intent, targetId, nonce, expiresAt and consumedByEventId.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
