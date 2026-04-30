# Scorecard

Version: v005
Base version: v001

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity | 4 | `requirement.md` 8.7.2 now names `SseProjectionEnvelope`, `acceptedCursor`, reducer boundaries, and diagnostic-only behavior. |
| Architecture consistency | 5 | `design.md` 16 routes SSE only through accepted cursor index and `SseProjectionEnvelope`, consistent with CanonicalReplayRegister in `requirement.md` 8.6. |
| Implementation readiness | 5 | `design.md` 10.2.4 defines concrete SSE types, payload schemas, owner `client/projections/sse`, and public cursor rules. |
| Testability and acceptance criteria | 5 | `requirement.md` acceptance item 66 and `design.md` 20.1 add explicit `SseProjectionEnvelope`, reducer-ignore, stale, duplicate, and schema-invalid tests. |
| Risk coverage | 4 | `requirement.md` 8.7.2 covers stale epoch/token, schema invalid, duplicate raw event, PII/secret exclusion, and diagnostic-only handling. |
| Recovery and observability | 5 | `design.md` 17.2 rebuilds accepted event cursor index during startup and `requirement.md` 8.7.2 keeps diagnostics visible without state projection. |
| Scope control for v1 | 4 | `diff.md` limits the change to SSE/read-model projection while `requirement.md` 10.2 keeps WebSocket and broader provider work outside v1. |

## Quality Signals

- Evidence density: High; new schema, cursor, projection, rejection, recovery, and test clauses are present in `requirement.md` 8.7.2, 10.1 and `design.md` 10.2.4, 16, 20.1.
- Unresolved ambiguity count: 0
- Contradiction count: 0
- Acceptance-test coverage: Strong; acceptance item 66 plus `design.md` 20.1 SSE projection fixtures cover reducer and replay failure cases.
- Implementation taskability: High; the new work names owner module, payload schemas, cursor semantics, rejection rules, and fixture expectations.
- Novelty worth adopting: Yes; it turns the v001 SSE/read-model hypothesis into concrete projection contracts without expanding v1 scope.

Decision: rejected
Reason: v005 is rejected by verification because no rubric dimension strictly improves over v001 despite useful SSE/read-model specificity.
