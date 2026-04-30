# Semantic Diff

Base version: v006
New version: v009

## Added

- Added a concrete Compression Readiness checklist with required evidence and failure actions for seven gates.
- Added candidate dispositions `ready`, `rewrite_required`, `backlog`, and `excluded`.
- Added `CompressionCandidateReadiness` design schema and readiness test coverage.

## Changed

- Strengthened the baseline compression rule from a prose warning into a documented disposition gate that phase summaries and compression reports must record.
- Added acceptance item 67 requiring `baseline-v004` compression to classify each candidate and avoid copying raw `rewrite_required` / `backlog` text.

## Removed

- No product behavior removed.

## Compatibility Notes

- This is compatible with v006 because it makes the existing compression readiness rule more explicit without changing runtime state machines.
- It narrows compression behavior: incomplete rejected slices can still inform synthesis but cannot enter a baseline verbatim.
