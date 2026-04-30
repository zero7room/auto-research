# Next Hypotheses

Version: v001
Base version: baseline-v003

1. Draft exact `TaskControlChange` and `PlanRevisionChange` schemas with two-phase state, event union rows, metrics and recovery fixtures.
2. Define SSE/read-model payload schemas using `SseProjectionContract` and accepted cursor semantics.
3. Extend the implementation-slice matrix pattern to usage ledger privacy, context snapshot pinning and high-impact nonce.
4. Keep phase-004 focused on taskability gates; do not add provider, RBAC, HA, billing or retry feature expansion.
