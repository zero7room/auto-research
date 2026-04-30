# Semantic Diff

Base version: v001
New version: v028

## Added

- Requirement candidate addendum: High Importance Notification Blocking (notification failure task-blocking rules).
- Design candidate addendum: Adds `external_notification_unavailable` projection to blocked with reason codes and recovery when binding recovers.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
