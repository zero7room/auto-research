# Scorecard

Version: v002
Base version: v001

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity | 4 | `requirement.md` 6.5.1 defines a `StateEnumRegistry` and separates `blocked`, `needs_repair`, `awaiting_result_acceptance`, and `waiting_result_acceptance` semantics. |
| Architecture consistency | 3 | `design.md` 9.4 requires generated enum consistency, but `design.md` 7.2, 7.3, and 7.5 still contain narrower status unions than the registry. |
| Implementation readiness | 4 | `design.md` 9.4 provides registry schema and projection rules, while `diff.md` lists the concrete new `state_enum_unknown` event and metric surface. |
| Testability and acceptance criteria | 5 | `requirement.md` 10.1 adds acceptance items 55-57, and `design.md` 20.1 adds StateEnumRegistry fixtures for enum separation and unknown values. |
| Risk coverage | 4 | `requirement.md` 6.5.1 routes unknown enum values to `needs_repair`, reducing schema/replay confusion with business `blocked` states. |
| Recovery and observability | 5 | `design.md` 10.2 adds `state_enum_unknown`, `design.md` 19 adds `state_enum_unknown_total`, and `design.md` 9.4 blocks Executor startup on unknown state. |
| Scope control for v1 | 4 | `diff.md` says no existing state values are changed and unknown enum handling is added without expanding provider or multi-task scope. |

## Quality Signals

- Evidence density: 4 focused new anchors (`requirement.md` 6.5.1, 10.1 items 55-57; `design.md` 9.4, 10.2, 19, 20.1).
- Unresolved ambiguity count: 1 major contradiction between registry values and existing data-model status unions.
- Contradiction count: 3 affected model areas (`Thread.status`, `Task.status`, `PlanRevision.status`).
- Acceptance-test coverage: 3 new explicit acceptance items plus 1 new test fixture family.
- Implementation taskability: one clear implementation slice, but requires schema-union cleanup before code generation.
- Novelty worth adopting: StateEnumRegistry, `state_enum_unknown`, and `needs_repair` projection are useful carry-forward additions.

Decision: rejected
Reason: The score table violates the retain gate because architecture consistency drops from 5 to 3 and no dimension improves over v001.
