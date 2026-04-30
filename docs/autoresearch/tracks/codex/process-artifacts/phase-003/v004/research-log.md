# Research Log

Version: v004
Base version: v001
Status: rejected
Date: 2026-04-29T14:06:00+00:00

## Hypotheses

1. CanonicalReplayRegister defines ownership, but implementation still needs a path-level matrix to allocate readers, repair events, metrics and fixtures.
2. A matrix can turn the compressed baseline into implementable slices without adding product scope.

## Actions

- Added requirement 8.7 Replay Path Matrix with record type, path, owner, repair event, metric and fixture rows.
- Added acceptance 55-57 for matrix completeness, fixture ownership and startup conflict row ids.
- Added design 10.2.3 with `ReplayPathMatrixRow` and startup validation steps.

## Decisions

- The path matrix is generated from the same source as docs and tests.
- New persistence surfaces cannot enter baseline without matrix coverage.

## Rejected Ideas

- Do not add a database catalog for v1; the matrix remains a generated file beside the replay register.

## Cross-Route References

- Peer track remains a hypothesis source only; no peer retry backlog imported.

## Resume Notes

- Next iteration can harden SSE projection contracts using the replay matrix row ids.

## Critic Verdict

- Critic identified useful novelty but marked retained despite no score exceeding v001's saturated 7x5 baseline.
- Deterministic verification rejects this under the retain gate.
- Keep the replay matrix as synthesis material, but fix artifact/upload path alignment before compression.
