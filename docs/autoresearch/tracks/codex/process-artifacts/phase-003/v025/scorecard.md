# Scorecard: v025 vs v001

Base version: v001
New version: v025
Critic role: independent documentation critic

## Scores

| Dimension | v001 Base | v025 Score | Assessment |
|---|---:|---:|---|
| Requirement clarity | 5 | 4 | The added requirement identifies the PlanRevision archive transaction concern, but leaves the actual requirement as a candidate checklist rather than a normative product rule. It says the addendum must map to schema/event/metric/recovery behavior, but does not provide those mappings. |
| Architecture consistency | 5 | 4 | The candidate is directionally consistent with v001's existing PlanRevision and artifact archive model, but it is appended as raw Phase-003 material rather than integrated into the data model, state machine, event log, or recovery sections. |
| Implementation readiness | 5 | 4 | `PlanRevisionChange` is named, but no concrete fields, file paths, transaction phases, ownership boundaries, locking rule, idempotency key, or startup repair algorithm are specified. |
| Testability and acceptance criteria | 5 | 4 | The addendum asks for fixtures and acceptance checks, but does not add executable acceptance criteria or a fixture matrix. The checks mostly describe what a future rewrite must include. |
| Risk coverage | 5 | 4 | The archive atomicity risk is real, but the version does not cover partial file moves, stale ArtifactRecord indexes, duplicate retry, crash between revision supersede and archive manifest commit, or client visibility during recovery. |
| Recovery and observability | 5 | 4 | The design mentions an archive manifest and recovery matrix, while the requirement demands event, metric, and recovery behavior, but neither document defines the event name, metric name, diagnostic path, replay rule, or repair outcome. |
| Scope control for v1 | 5 | 5 | The slice is explicitly framed as v1 hardening and not a new product surface. This preserves scope, but does not create a score higher than the saturated base. |

## Retain Gate

v001 is the saturated base at 5/5 across all doc-loop dimensions. v025 cannot score strictly higher than 5 in any dimension, and the raw candidate addendum lowers several dimensions because it introduces incomplete normative material without integrating the promised schema, transaction, event, metric, recovery, and test details.

The idea may be useful for a future rewritten hardening slice, but this version should not be retained as-is.

Decision: rejected
