# Scorecard

Version: v003
Base version: v001

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity | 4 | `requirement.md` 8.7.3 and 10.1 items 66-67 specify task-local control/revision contracts, but committed event names remain inconsistent with design. |
| Architecture consistency | 3 | `requirement.md` 8.7.3 and `design.md` 10.2/10.3 align on task-local transactions, but `task_control_committed` vs `task_control_change_committed` and `plan_revision_committed` vs `plan_revision_change_committed` conflict. |
| Implementation readiness | 4 | `design.md` 10.3.1/10.3.2 gives schemas, canonical files, and repair rules for `TaskControlChange` and `PlanRevisionChange`, with minor naming resolution still required. |
| Testability and acceptance criteria | 4 | `requirement.md` 10.1 items 66-67 and `design.md` 20.1 add targeted transaction and recovery tests, but the event-name conflict blocks direct fixture authoring. |
| Risk coverage | 4 | `requirement.md` 8.7.3 covers stale fencing token, terminal task, cancel/revise race, and four-point plan revision validation. |
| Recovery and observability | 4 | `design.md` 10.3.1/10.3.2 and 19 define fail-closed repair rules plus `task_control_repair_total` and plan revision metrics. |
| Scope control for v1 | 4 | `requirement.md` 8.7.6 limits promoted candidates to seven readiness fields, and 10.2 keeps provider/RBAC/HA expansions deferred. |

## Quality Signals

- Evidence density: High; new contracts cite schemas, paths, events, metrics, repair rules, and acceptance IDs.
- Unresolved ambiguity count: 1; archive manifest location/revision identity still needs one canonical interpretation.
- Contradiction count: 2; committed event names differ between requirement and design for task control and plan revision.
- Acceptance-test coverage: Strong; items 66-67 and design 20.1 cover the new transaction surfaces.
- Implementation taskability: Improved, but blocked from retained status by conflicting event names.
- Novelty worth adopting: Task-local `TaskControlChange` and `PlanRevisionChange` transaction contracts.

Decision: rejected
Reason: Rejected because the new committed event names conflict across requirement and design, making implementation ambiguous.
