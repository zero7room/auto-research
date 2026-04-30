# Semantic Diff

Base version: v001
New version: v005

## Added

- Requirement candidate addendum: SSE Projection Contract (client stream accepted cursor and replay rows).
- Design candidate addendum: Adds `SseProjectionContract` with eventId, acceptedCursor, rowId, schemaVersion and projectionKind; tests cover stale replay, cursor reset, duplicate event and unknown schema.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
