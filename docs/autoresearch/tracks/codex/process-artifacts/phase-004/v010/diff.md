# Semantic Diff

Base version: v006
New version: v010

## Added

- Added `8.7.7 Phase-004 Compression Candidate Map` in requirements.
- Added a `Phase004CompressionCandidate` schema and `phase004CandidateMap` in design.
- Added acceptance item 67 requiring `baseline-v004` compression reports to include version dispositions and exclude unmapped candidates.
- Added test coverage for ready/rewrite/backlog/excluded candidate classification and source-copy restrictions.

## Changed

- Reframed the final ordinary iteration from a new runtime slice into compression synthesis guidance for phase-004.
- Made v001 and v006 the copyable ready spine, while v004/v005/v007/v008/v009 are explicitly rewrite-only candidates.

## Removed

- No runtime product behavior removed.

## Compatibility Notes

- Compatible with v006 because it does not change schemas or state machines in active product behavior.
- It narrows compression behavior: rewrite-required process versions may inform baseline-v004, but raw text cannot be copied if `sourceCanBeCopied=false`.
