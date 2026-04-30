# Scorecard

Track: codex
Version: v018
Base: v001
Critic role: independent documentation critic, fresh-context pass

## Read Scope

- Read v018 `requirement.md`, `design.md`, and `diff.md`.
- Read base v001 `requirement.md`, `design.md`, and `next-hypotheses.md`.
- Did not read research logs, cross-route references, peer-route files, or chat artifacts.

## Summary

v018 is a narrow candidate layer on top of v001. The only declared change is a Startup Recovery Dependency Graph addendum: schema readers before event cursor, cursor before TaskList, ledger before budget overflow, and config before channel jobs. The base documents already contain the Canonical Replay Register, startup scan order, accepted cursor handling, TaskList repair, usage ledger projection, channel config recovery, startup replay report, and related tests.

The addendum is directionally compatible, but it is not integrated into the canonical register schema, startup replay algorithm, recovery events, metrics, or acceptance criteria beyond a short candidate note. Because base v001 is specified as saturated 5/5, no rubric dimension can score strictly higher than base. Under the doc-loop retain rule, the version must be rejected.

## Scores

| Dimension | Base v001 | v018 | Rationale |
| --- | ---: | ---: | --- |
| Requirement clarity | 5 | 5 | The candidate addendum states the intended dependency-check concept, but does not add clearer normative requirements than the existing replay-register and startup-scan rules. |
| Architecture consistency | 5 | 5 | The dependency ordering is compatible with the existing CanonicalReplayRegister and 17.2 startup scan, but remains an appended note rather than an integrated design invariant. |
| Implementation readiness | 5 | 5 | Existing baseline already names register fields, scan order, report shape, and conflict behavior. v018 does not add concrete schema fields such as dependency edges, topological validation, failure behavior, or fixture names. |
| Testability and acceptance criteria | 5 | 5 | v018 mentions fixtures and acceptance checks, but does not materially expand the existing CanonicalReplayRegister and startup recovery tests in the base. |
| Risk coverage | 5 | 5 | It calls out ordering risk, but the base already covers stale cursor rejection, schema readers, replay conflict handling, TaskList repair, usage ledger projection, and channel/config recovery. |
| Recovery and observability | 5 | 5 | The addendum does not add a new event kind, metric, report field, diagnostic, or recovery matrix entry beyond the existing startup replay report and repair events. |
| Scope control for v1 | 5 | 5 | The change is explicitly framed as a v1 hardening slice and does not expand product surface. It also remains too isolated to justify retention over a saturated base. |

## Gate Evaluation

- At least one dimension strictly improves over base: no.
- No dimension drops more than one point: yes.
- No dimension falls below 3: yes.
- Ambiguity defaults to rejection: applies.

v018 may be useful as a future implementation note if rewritten into the register schema and startup replay validation, but as submitted it does not beat the saturated base.

Decision: rejected
