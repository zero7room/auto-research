# Scorecard

Version: v005
Base version: v001

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity | 5 | Main requirements remain explicit across TaskList, confirmation gates, recovery, replay register, and acceptance checks; the SSE addendum is named as a candidate slice in `Phase-003 Candidate Addendum`. |
| Architecture consistency | 5 | Design still aligns ThreadLoop, Executor, EventEnvelope, CanonicalReplayRegister, recovery scan, and SSE cursor replay; the addendum stays compatible as an isolated projection-contract hardening note. |
| Implementation readiness | 5 | Existing schemas, file paths, state machines, startup steps, event unions, and fixture categories remain implementation-ready; the added `SseProjectionContract` note names fields but does not exceed the base's implementability. |
| Testability and acceptance criteria | 5 | Requirement acceptance checks already include SSE cursor, stale event, replay report, and canonical replay fixtures; the addendum adds matching fixture language for stale replay, cursor reset, duplicate event, and unknown schema. |
| Risk coverage | 5 | Existing coverage for stale epoch/token, schema upgrades, replay conflicts, audit-only raw events, and startup blocking is preserved; the addendum does not introduce a new unhandled risk class. |
| Recovery and observability | 5 | Recovery remains anchored in CanonicalReplayRegister, accepted cursor rebuilding, startup-replay-report, metrics, and audit retention; the addendum reiterates accepted-cursor projection rather than adding stronger recovery mechanics. |
| Scope control for v1 | 5 | The new material is explicitly framed as a v1 hardening slice and not a new product surface, preserving the base's v1 scope boundary. |

## Quality Signals

- Evidence density: High; v005 preserves the complete v001 schema/state/recovery/test matrix and adds two short SSE projection addenda.
- Unresolved ambiguity count: 1; `SseProjectionContract` names fields but does not define a full TypeScript schema, owner module, storage path, or exact register row id.
- Contradiction count: 0.
- Acceptance-test coverage: Strong; existing acceptance items 41, 51-54 and design EventEnvelope/SSE/CanonicalReplayRegister tests cover most of the candidate.
- Implementation taskability: High for the base; the new addendum is taskable only as a small hardening note unless rewritten into the canonical schema/register sections.
- Novelty worth adopting: Low to moderate; it clarifies SSE projection binding but mostly restates accepted cursor and replay-register rules already present in v001.

Decision: rejected
Reason: Base v001 is already a saturated 5/5 retained version, and v005 does not score strictly higher in any dimension, so the retain rule cannot be satisfied.
