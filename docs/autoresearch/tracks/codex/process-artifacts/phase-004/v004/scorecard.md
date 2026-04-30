# Scorecard

Version: v004
Base version: v001

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity | 5 | `requirement.md` section 8.7.3 now names `TaskControlChange v1 合同` and `PlanRevisionChange v1 合同` with canonical paths, required fields, states, events and metrics. |
| Architecture consistency | 5 | `design.md` section 10.2 uses the same unique `task_control_committed` and `plan_revision_committed` event names that `diff.md` says replaced the conflicting aliases. |
| Implementation readiness | 5 | `design.md` sections 10.3.1 and 10.3.2 provide concrete TypeScript shapes, canonical files and repair rules for both task control and plan revision changes. |
| Testability and acceptance criteria | 5 | `requirement.md` acceptance items 66-67 require task-local transaction tests and four-point plan-revision validation, mirrored by `design.md` section 20.1 test bullets. |
| Risk coverage | 4 | `requirement.md` section 8.7.3 covers stale fencing tokens, terminal tasks, cancel/revise races and active-revision single-point inference, while broader v1 autonomy risks remain governed elsewhere. |
| Recovery and observability | 5 | `design.md` sections 10.3.1-10.3.2 define crash repair branches, and section 19 adds `task_control_repair_total` plus `plan_revision_change_total` metrics. |
| Scope control for v1 | 4 | `diff.md` Compatibility Notes explicitly avoid plan patch mode, multi-active-task behavior, new providers, RBAC and HA, keeping the change focused on v1 transaction taskability. |

## Quality Signals

- Evidence density: High; v004 adds paths, fields, state names, event names, metrics and acceptance tests.
- Unresolved ambiguity count: 0
- Contradiction count: 0
- Acceptance-test coverage: High; requirement items 66-67 and design section 20.1 directly test the new contracts.
- Implementation taskability: High; design sections 10.3.1-10.3.2 are implementable as task-local transaction slices.
- Novelty worth adopting: High; v004 converts v001's generic recovery bullets into explicit schemas and fail-closed repair behavior.

Decision: rejected
Reason: v004 is rejected by verification because no rubric dimension strictly improves over v001 despite useful transaction-contract detail.
