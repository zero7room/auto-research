# Scorecard

Version: v023
Base version: v001

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity | 4 | The requirement addendum names "MCP Capability Registry" and candidate acceptance checks, but leaves the actual registry contract unspecified. |
| Architecture consistency | 4 | The design addendum mirrors the requirement topic and lists registry fields, but does not integrate them into the existing data model, policy flow, or MCP/tool protocol sections. |
| Implementation readiness | 3 | `serverName`, `toolName`, `riskClass`, `transport`, `enabled`, and policy context are named, but no concrete schema location, ownership, persistence path, API, or migration behavior is defined. |
| Testability and acceptance criteria | 3 | The requirement addendum lists acceptance checks and the design says to add fixtures, but no executable scenarios, fixtures, expected events, or failure cases are specified. |
| Risk coverage | 4 | The candidate addresses MCP risk metadata and CriticalNodePolicy matching, but does not define risk-class semantics, downgrade behavior, or unsafe registry conflicts. |
| Recovery and observability | 3 | The requirement explicitly says runtime-state changes must name event, metric, and recovery behavior, but v023 does not actually provide those details. |
| Scope control for v1 | 5 | The design explicitly keeps the registry as a v1 hardening slice and not a new product surface. |

## Quality Signals

- Evidence density: Low; v023 adds one short requirement addendum and one short design addendum.
- Unresolved ambiguity count: 6; schema location, persistence owner, event, metric, recovery behavior, and tests remain undefined.
- Contradiction count: 0; the addendum does not contradict v001, but it is under-specified.
- Acceptance-test coverage: Partial; acceptance checks exist as meta-criteria, not concrete runnable scenarios.
- Implementation taskability: Low; an implementer would still need to design the registry model, lifecycle, storage, and policy integration.
- Novelty worth adopting: Moderate; MCP capability risk metadata is a useful hardening idea, but should be rewritten before compression.

Decision: rejected
Reason: v001 is saturated at 5/5, and v023 adds no strictly higher score while introducing under-specified implementation, test, recovery, and observability details.
