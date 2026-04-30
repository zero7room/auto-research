# Scorecard

Version: v011
Base version: v001

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity | 5 | Requirement addendum explicitly states the ToolAuthorizationDecision boundary and candidate acceptance checks in `Phase-003 Candidate Addendum: Tool Authorization Boundary`. |
| Architecture consistency | 5 | Design sections `7.3.4 ToolAuthorizationDecision`, `11.2 Tool protocol`, and the design addendum keep deterministic denial outside CriticalNodePolicy approval and retry flows. |
| Implementation readiness | 5 | Design section `7.3.4 ToolAuthorizationDecision` gives a concrete schema with identifiers, path fields, decision, reason, source event, and timestamp. |
| Testability and acceptance criteria | 5 | Requirement addendum names acceptance checks, and the design addendum requires fixtures plus tests for workspace escape and read-only violation. |
| Risk coverage | 5 | Design section `11.2 Tool protocol` covers write/overwrite/delete authorization, deterministic denial, and direct `tool_authorization_denied` emission. |
| Recovery and observability | 5 | Design section `7.3.4 ToolAuthorizationDecision` maps denied authorization to `permission_error`, and observability lists `tool_authorization_denied_total`. |
| Scope control for v1 | 5 | Design addendum frames the change as a v1 hardening slice and says compression must rewrite or exclude it if it conflicts with baseline-v002. |

## Quality Signals

- Evidence density: High; the slice is supported by requirement addendum, concrete schema, tool protocol rule, event union, metric, and design addendum.
- Unresolved ambiguity count: 1; the addendum taxonomy names `requires_approval`, `denied_deterministic`, and `denied_policy`, while the schema currently stores only `decision: "allow" | "deny"` plus `reason`.
- Contradiction count: 0 material contradictions against v001; the candidate is additive.
- Acceptance-test coverage: Explicit candidate checks plus fixture guidance for workspace escape and read-only violation.
- Implementation taskability: High; implementable as a narrow authorization guardrail, event, metric, and permission-error mapping.
- Novelty worth adopting: Useful hardening, but it cannot numerically exceed the saturated v001 baseline under the 1-5 anchors.

Decision: rejected
Reason: Base v001 is already declared saturated 5/5, and v011 has no rubric dimension strictly higher than base, so the retain rule requires rejection.
