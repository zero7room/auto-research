# Scorecard

Version: v003
Base version: v001

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity | 5 | `requirement.md` 6.5.1 defines a canonical `StateEnumRegistry` table and separates `awaiting_result_acceptance` from `waiting_result_acceptance`. |
| Architecture consistency | 5 | `design.md` 9.4 makes data models, state machines, SSE `values`, and OpenAPI enums reference one registry, closing the v001 PlanRevision/status-union drift. |
| Implementation readiness | 5 | `design.md` 9.4 specifies the `StateEnumRegistry` shape, projection rules, unknown-enum handling, and Executor startup blocking behavior. |
| Testability and acceptance criteria | 5 | `requirement.md` 10.1 acceptance items 55-57 add concrete registry coverage, task/thread status separation, and completed-result projection tests. |
| Risk coverage | 5 | `requirement.md` 6.5.1 requires unknown reader values to write `state_enum_unknown` and mark the affected task/thread `needs_repair`. |
| Recovery and observability | 5 | `design.md` 10.2 adds a `state_enum_unknown` ExecutorEvent and `design.md` 19 adds `state_enum_unknown_total` observability. |
| Scope control for v1 | 4 | `diff.md` keeps the iteration focused on state-enum consistency and adds no new product surface beyond registry/tests/events. |

## Quality Signals

- Evidence density: 7 score rows cite concrete v003 sections or bullets.
- Unresolved ambiguity count: 0 material ambiguities found in the state-enum change.
- Contradiction count: 0 new requirement/design contradictions found.
- Acceptance-test coverage: 3 new explicit acceptance items, plus a StateEnumRegistry test family in `design.md` 20.1.
- Implementation taskability: one focused implementation slice: registry generation, projection rules, event/metric, schema diff tests.
- Novelty worth adopting: canonical state enum registry prevents status drift across schemas, state machines, OpenAPI, and SSE.

Decision: rejected
Reason: v001 already scores 5 in every rubric dimension, so v003 cannot strictly improve any numeric dimension under the retain gate.
