# Semantic Diff

Base version: v001
New version: v013

## Added

- Requirement candidate addendum: Context Snapshot Isolation (executor snapshot pinning during compaction).
- Design candidate addendum: Adds snapshot manifest with summarySha, memorySha, transcriptCursor and eventCursor, plus tests that running executors ignore later compactions.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
