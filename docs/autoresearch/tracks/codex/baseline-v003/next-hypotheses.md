# Next Hypotheses

Version: baseline-v003
Base version: v001

1. Convert `CanonicalReplayRegister` and StateEnumRegistry into implementation-slice matrices: owner module, file paths, generated schema, event, metric, recovery fixture and acceptance test.
2. Draft exact `TaskControlChange` and `PlanRevisionChange` schemas before adding more transaction surfaces.
3. Define SSE/read-model payload schemas using `SseProjectionContract` and accepted cursor semantics.
4. Split phase-004 work by one adopted hardening slice at a time; do not add new product scope until baseline-v003 contracts are taskable.
