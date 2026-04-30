# Scorecard

Version: v007
Base version: v001

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity | 5 | The baseline requirement remains explicit across TaskList repair, retries, policy transactions, channel config, usage ledger and replay acceptance items 25-53; the new Control Signal Transaction addendum is labeled candidate-only. |
| Architecture consistency | 5 | The existing design preserves the ThreadLoop/Executor split, mutable `control.json` contract in section 10.3, fencing in section 17.1, and replay/repair ownership without contradicting the candidate note. |
| Implementation readiness | 4 | The base remains highly taskable, but the v007 addendum only says TaskControl needs prepared/active/ack behavior and does not add the concrete `TaskControlChange` schema or register entry it requires. |
| Testability and acceptance criteria | 4 | The baseline has concrete acceptance checks 25-53, but the added Control Signal Transaction slice provides meta acceptance checks rather than executable fixtures for prepared-without-active, active-without-ack, and stale fencing-token cases. |
| Risk coverage | 5 | Existing risk controls still cover confirmation gates, stale event rejection, policy/config transactions, upload quarantine, usage budgets, dead letters, and startup replay conflicts. |
| Recovery and observability | 4 | Recovery remains strong in the base, but the new control-signal transaction lacks named event, metric, and repair matrix integration beyond a candidate statement that those items are needed. |
| Scope control for v1 | 4 | The addendum is framed as a v1 hardening slice, but appending raw phase candidate text after the promotion section weakens baseline cleanliness and explicitly says compression must rewrite or exclude it if conflicting. |

## Quality Signals

- Evidence density: High for the inherited baseline; low for the new v007 candidate, which is only 1 short requirement addendum plus 1 short design addendum.
- Unresolved ambiguity count: 3: missing `TaskControlChange` schema, missing recovery matrix details, missing event/metric names.
- Contradiction count: 0 direct contradictions found against v001, but the addendum is not integrated into section 10.3 or startup recovery.
- Acceptance-test coverage: Strong inherited coverage in requirement checks 25-53; no concrete new test cases for the control signal transaction.
- Implementation taskability: Baseline remains taskable; the new slice requires design work before implementation.
- Novelty worth adopting: Useful hardening idea for stale pause/resume/revise signals, but not yet complete enough to improve a saturated 5/5 base.

Decision: rejected
Reason: v001 is already saturated at 5/5, and v007 has no dimension strictly higher than base while its new candidate transaction is incomplete.
