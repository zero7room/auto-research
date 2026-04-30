# Scorecard

Version: v002
Base version: v001

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity | 3 | Requirement §8.7.3 adds minimum `TaskControlChange` / `PlanRevisionChange` contracts, but its file paths and required-field wording leave implementation ambiguity. |
| Architecture consistency | 2 | Design §10.3.1 says active control references `changeId` although `TaskControl` lacks it, and §10.3.2 introduces `plans/`, `artifacts/_archive/`, and `changes.jsonl` paths that conflict with the existing task-local layout. |
| Implementation readiness | 3 | Design §10.3.1 and §10.3.2 provide TypeScript shapes and repair steps, but implementers must choose canonical paths and event names because the transaction events are not fully reflected in the §10.2 event union. |
| Testability and acceptance criteria | 4 | Requirement §10.1 adds acceptance items 66-67 and design §20.1 splits TaskControlChange and PlanRevisionChange fixture coverage. |
| Risk coverage | 4 | Requirement §8.7.3 explicitly covers stale fencing token, terminal task, cancel/revise race, archive manifest, ChangeRecord, and fail-closed behavior. |
| Recovery and observability | 3 | Design §10.3.1-10.3.2 adds startup repair rules and §19 adds metrics, but the missing `changeId` in `control.json` and incomplete event union make recovery replay ambiguous. |
| Scope control for v1 | 4 | Diff.md states the contracts add audit and repair around existing v1 behavior without plan patch mode or multi-active-task expansion. |

## Quality Signals

- Evidence density: High; v002 adds contracts, schemas, events, metrics, and acceptance items in requirement §8.7.3/§10.1 and design §10.3.1-10.3.2.
- Unresolved ambiguity count: 4.
- Contradiction count: 3.
- Acceptance-test coverage: Improved but incomplete where canonical paths and event-union membership are unclear.
- Implementation taskability: Medium; the new contracts are useful but require editor judgment before coding.
- Novelty worth adopting: Yes, after correcting the canonical path, active-control, and event-union conflicts.

Decision: rejected
Reason: v002 adds valuable transaction contracts but leaves contradictory paths and recovery/event references.
