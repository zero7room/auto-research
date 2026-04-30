# Scorecard

Track: codex
Version: v019
Base: v001

## Scores

| Dimension | Base v001 | v019 | Rationale |
| --- | ---: | ---: | --- |
| Requirement clarity | 5 | 5 | v019 preserves the saturated v001 requirement baseline. The added acceptance-grouping candidate states the need for grouping, but does not actually provide the grouped acceptance map in the requirement document, so it cannot exceed the base anchor. |
| Architecture consistency | 5 | 5 | No existing architecture rule is removed. The design addendum is isolated and compatible in intent, but it only names grouping categories and does not integrate them into the existing schemas, replay register, state machine, or startup ordering. |
| Implementation readiness | 5 | 5 | The baseline remains implementation-ready. The candidate addendum gives broad notes, but not concrete implementation tasks, ownership, file paths, or register updates sufficient to improve an already saturated baseline. |
| Testability and acceptance criteria | 5 | 5 | v001 already has detailed acceptance criteria. v019 identifies that the list should be grouped, but the added checks are meta-criteria rather than the actual grouped test matrix, so there is no strict improvement. |
| Risk coverage | 5 | 5 | The addendum acknowledges compression exclusion if the counterpart is missing, but it does not add new runtime risk handling beyond the baseline's existing coverage. |
| Recovery and observability | 5 | 5 | The candidate says state-affecting material must name event, metric, and recovery behavior, but it does not add concrete event kinds, metrics, repair paths, or observability contracts. |
| Scope control for v1 | 5 | 5 | The addendum is framed as a v1 hardening slice rather than new product surface, preserving scope. It does not improve beyond the saturated base. |

## Anchor Assessment

Base v001 is saturated at 5/5 across all doc-loop dimensions. Under the retain rule, v019 would need at least one dimension to score strictly higher than base. Because the scale tops out at 5 and v019 does not introduce a higher-order anchor outside the existing rubric, no dimension can strictly improve.

The new material is also incomplete as a candidate: the requirement addendum asks for grouping but does not provide the grouped acceptance map, while the design addendum lists group names without concrete schema/register entries, event/metric/recovery bindings, or fixture mapping. This is not harmful enough to force a score below 5 for the preserved baseline, but it is insufficient to justify retention over v001.

Decision: rejected
Reason: No score is strictly higher than the saturated 5/5 v001 base, and the isolated acceptance-grouping candidate is incomplete.
