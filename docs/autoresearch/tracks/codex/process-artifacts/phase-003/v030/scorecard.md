# Scorecard

Track: codex
Version: v030
Base: v001

## Scores

| Dimension | Base v001 | v030 | Delta | Notes |
|---|---:|---:|---:|---|
| Requirement clarity | 5 | 4 | -1 | The client panel data-contract goal is understandable, but the requirement addendum remains generic and does not specify concrete read-model fields, owners, or user-visible states. |
| Architecture consistency | 5 | 4 | -1 | The design direction fits the existing client/API/read-projection architecture, but the addendum is not integrated into the data model, event flow, SSE contract, or recovery sections. |
| Implementation readiness | 5 | 3 | -2 | The design names `ThreadOverview`, `TaskListView`, `ActiveTaskView`, `PlanTimelineView`, `ArtifactPanel`, and `RecoveryBanner`, but does not provide schema definitions, storage paths, projection rules, API endpoints, migration behavior, or ownership boundaries. |
| Testability and acceptance criteria | 5 | 3 | -2 | The candidate acceptance checks are meta-gates rather than executable acceptance criteria; fixtures are mentioned only as implementation notes and no specific fixture cases or expected outputs are defined. |
| Risk coverage | 5 | 3 | -2 | The addendum does not cover stale projections, version skew, partial rebuilds, authorization leakage, event ordering, or fallback behavior when read models are absent or corrupt. |
| Recovery and observability | 5 | 3 | -2 | The requirement says runtime-affecting changes must name event, metric, and recovery behavior, but v030 does not actually name those events, metrics, repair paths, diagnostics, or rebuild commands. |
| Scope control for v1 | 5 | 4 | -1 | The slice is scoped as v1 hardening rather than a new product surface, but adding six read models without concrete boundaries risks expanding API, projection, and test scope beyond the documented baseline. |

## Anchor Assessment

v030 adds a plausible client-panel hardening direction, but it is not yet a complete documentation improvement over v001. The new material is explicitly framed as candidate text and includes its own exclusion condition if schema, state, event, metric, recovery, and test coverage are incomplete. Those gaps are present in the allowed v030 requirement/design/diff set.

Because the base v001 is treated as saturated 5/5, no v030 dimension is strictly higher than base. Several dimensions are lower because the candidate addendum introduces obligations without fully specifying the implementation contract.

## Decision

Decision: rejected

Reason: No score is strictly higher than the saturated v001 base, and the candidate read-model addendum is incomplete against the doc-loop anchors for implementation readiness, acceptance criteria, risk coverage, and recovery/observability.
