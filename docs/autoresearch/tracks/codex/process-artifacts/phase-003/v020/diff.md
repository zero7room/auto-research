# Semantic Diff

Base version: v001
New version: v020

## Added

- Requirement candidate addendum: Fixture Catalog Naming (canonical naming for replay and state fixtures).
- Design candidate addendum: Adds fixture naming convention `<domain>__<condition>__<expected>.json` and ownership metadata.

## Changed

- No existing baseline rule is removed; this version layers one isolated candidate on top of v001.

## Removed

- None.

## Compatibility Notes

- Candidate material must be rewritten or excluded during compression if schema/state/event/metric/recovery/test coverage is incomplete.
