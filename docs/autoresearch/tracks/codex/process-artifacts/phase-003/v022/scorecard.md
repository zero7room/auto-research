# Scorecard

Version: v022
Base version: v001

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity | 4 | The runtime fencing report intent is clear in `requirement.md` "Phase-003 Candidate Addendum", but the report contents are expressed as candidate checks rather than finalized requirements. |
| Architecture consistency | 4 | The addendum aligns with existing `.lock`, `.runtime-info.json`, fencing token, and startup replay rules in `design.md` 17.1-17.2, but is not wired into a named owner/register/event path. |
| Implementation readiness | 4 | `design.md` "Phase-003 Candidate Design Addendum" names `runtime-fencing-report.json` and four count/identity fields, but omits a concrete schema, write location, writer, and lifecycle. |
| Testability and acceptance criteria | 4 | `requirement.md` lists candidate acceptance checks and `design.md` requires fixtures, but neither provides exact assertions for report generation, stale writer counts, or restart scenarios. |
| Risk coverage | 4 | The slice targets stale write traceability after restart, yet the required event, metric, and recovery behavior are explicitly left as conditions to add rather than completed coverage. |
| Recovery and observability | 4 | Operator-visible diagnostics are introduced, but the report is not connected to `startup-replay-report.json`, metrics, retention, or repair/audit workflows. |
| Scope control for v1 | 5 | `design.md` keeps the change as a v1 hardening slice and explicitly says it is not a new product surface. |

## Quality Signals

- Evidence density: Low for the new delta; the only semantic changes are two short candidate addenda plus the concise `diff.md`.
- Unresolved ambiguity count: 5; missing schema/register entry, event name, metric name, recovery behavior, and report lifecycle/write path.
- Contradiction count: 0; the addendum does not conflict with existing fencing and replay rules.
- Acceptance-test coverage: Partial; fixtures are requested, but executable acceptance assertions are not specified.
- Implementation taskability: Partial; an implementer would still need to design the schema, owner, write timing, and restart/recovery semantics.
- Novelty worth adopting: Useful but small; operator-visible fencing diagnostics could harden restart debugging after rewrite.

Decision: rejected
Reason: v001 is already saturated at 5/5, and v022 has no dimension that can score strictly higher than the base while the new addendum remains incomplete.
