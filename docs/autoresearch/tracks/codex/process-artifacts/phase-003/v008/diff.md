# Semantic Diff

Base version: v001
New version: v008

## Added

- Requirement candidate addendum: Artifact Publish Transaction (atomic artifact index and output file publication).
- Design candidate addendum: Adds `ArtifactPublishRecord`, prepared/committed flow, checksum gate and recovery fixtures for missing file, hash mismatch and archive move failure.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
