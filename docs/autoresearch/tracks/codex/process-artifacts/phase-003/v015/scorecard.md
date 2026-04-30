# Scorecard: v015 vs v001

Track: codex
Version: v015
Base: v001
Reviewer: independent documentation critic

## Scores

| Dimension | Base v001 | v015 | Rationale |
|---|---:|---:|---|
| Requirement clarity | 5 | 5 | The added high-impact nonce-table idea is understandable, and the existing v001 requirement text already states owner, thread state, target, nonce / approval-id matching for high-impact intents. No clearer user-facing or system-facing requirement is established beyond the saturated base. |
| Architecture consistency | 5 | 4 | The design addendum proposes `PendingHighImpactAction`, but it is not integrated into the existing GuardDecision, ThreadLoop state transition, event log, storage layout, or recovery sections. It remains a candidate note rather than a consistent architectural change. |
| Implementation readiness | 5 | 4 | The addendum names fields (`owner`, `intent`, `targetId`, `nonce`, `expiresAt`, `consumedByEventId`) but does not define lifecycle operations, uniqueness/idempotency constraints, file path, reader/writer ownership, migration behavior, or concrete tests. |
| Testability and acceptance criteria | 5 | 4 | v001 already includes acceptance checks for owner nonce confirmation and non-owner rejection. v015 adds meta-checks requiring schema/event/metric/recovery coverage, but does not provide those concrete checks itself. |
| Risk coverage | 5 | 4 | The unified nonce table targets a real replay / confused-deputy risk, but the candidate explicitly lacks event, metric, and recovery behavior. That leaves the risk treatment incomplete relative to v001's already explicit high-impact guard constraints. |
| Recovery and observability | 5 | 4 | The requirement addendum says runtime-state changes must name event, metric, and recovery behavior, yet v015 does not actually name them. The design addendum also does not bind the table to repair diagnostics or observability counters. |
| Scope control for v1 | 5 | 4 | The design says to keep this as a v1 hardening slice, but the raw candidate introduces another persistent table without resolving its storage and recovery burden. That increases v1 surface area without a complete implementation contract. |

## Doc-Loop Anchor Review

- Strict improvement over saturated base: none. v001 is already scored 5/5 across the rubric, so v015 would need a concrete quality gain without regression. The added material is not enough to exceed a saturated baseline.
- No dimension below 3: yes.
- No dimension drops more than one point: yes.
- Ambiguity default: rejected. The addendum is explicitly marked candidate material and says it must be rewritten or excluded if schema/state/event/metric/recovery/test coverage is incomplete.

## Evidence

v001 already contains the core high-impact guard rule: confirmation, cancellation, and critical approval require identity, thread state, target task / plan, and nonce or pending approval id matching; natural-language semantics alone must not mutate state. v001 also already has fallback command coverage and an acceptance check proving owner nonce confirmation succeeds while non-owner reuse is rejected.

v015 adds a useful hypothesis: one shared `PendingHighImpactAction` table across task confirmation, plan confirmation, cancel, critical approval, and result acceptance. However, the change is not carried through the main requirement and design body. It lacks the concrete schema/register placement, event names, metrics, recovery behavior, lifecycle, and acceptance fixtures needed to improve implementation readiness or observability.

## Decision

Decision: rejected
