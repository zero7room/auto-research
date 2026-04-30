# Semantic Diff

Base version: v001
New version: v004

## Added

- `requirement.md` 8.7 Replay Path Matrix covering record type, path pattern, owner, repair event, metric and fixture.
- Acceptance 55-57 for matrix completeness, fixture ownership and row ids in replay conflicts.
- `design.md` 10.2.3 `ReplayPathMatrixRow` schema and startup validation sequence.

## Changed

- Converts the replay register from an ownership concept into implementation slices tied to tests and metrics.

## Removed

- None.

## Compatibility Notes

- No business state or storage path is changed; the matrix documents and validates existing v1 persistence surfaces.
