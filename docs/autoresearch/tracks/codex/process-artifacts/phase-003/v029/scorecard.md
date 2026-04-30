# Scorecard

Version: v029
Base version: v001

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity | 5 | Baseline-level clarity remains intact, but the new requirement addendum only states that OpenAPI preconditions are needed and lists acceptance checks without naming endpoint-specific required states. |
| Architecture consistency | 5 | No baseline invariant is removed, and the candidate is framed as preventing Gateway endpoints from bypassing ThreadLoop/Executor invariants. |
| Implementation readiness | 5 | The base remains implementable, but v029 does not strictly improve readiness because the design addendum claims an endpoint precondition table while only providing general implementation notes. |
| Testability and acceptance criteria | 5 | The requirement addendum adds three candidate acceptance checks and the design addendum says to add fixtures, but it does not bind concrete endpoints to expected pass/fail cases. |
| Risk coverage | 5 | The bypass risk is correctly identified, yet the addendum does not enumerate endpoint-level failure modes, state conflicts, or denial reasons beyond the baseline coverage. |
| Recovery and observability | 5 | The requirement addendum says runtime-state effects must name event, metric, and recovery behavior, but v029 does not add the actual event/metric/recovery mappings. |
| Scope control for v1 | 5 | The design addendum keeps the change as a v1 hardening slice and explicitly says compression must rewrite or exclude conflicts rather than inherit raw text. |

## Quality Signals

- Evidence density: Low for the new material; only two short addenda plus the semantic diff support the claimed change.
- Unresolved ambiguity count: 4; concrete endpoint preconditions, denial responses, schema/register placement, and event/metric/recovery mappings are not specified.
- Contradiction count: 1; `diff.md` says the design adds an endpoint precondition table, but the design addendum contains no table.
- Acceptance-test coverage: Partial; v029 names acceptance-check categories but not endpoint-level fixtures or expected outcomes.
- Implementation taskability: Low for the new slice; an implementer still needs to invent the actual OpenAPI precondition matrix.
- Novelty worth adopting: Moderate as a hardening direction, but not ready to retain over a saturated 5/5 base.

Decision: rejected
Reason: Base v001 is already saturated 5/5, and v029 does not strictly raise any score; ambiguity and the missing claimed endpoint table require rejection under the retain rule.
