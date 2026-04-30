# Semantic Diff

Base version: v001
New version: baseline-v003

## Added

- baseline-v003 composite section in `requirement.md` 8.7 covering StateEnumRegistry, SSE projection, transactional control/revision/config surfaces, usage/context snapshot rules, high-impact nonce, and compression readiness.
- baseline-v003 composite design contracts in `design.md` 10.2.3 with `StateEnumRegistry`, `SseProjectionContract`, and `PendingHighImpactAction`.
- Acceptance criteria 55-64 for enum, SSE, control, PlanRevision, channel config, usage privacy, context snapshot, nonce, and compression readiness.

## Changed

- Updated Thread/Task/PlanRevision status unions to include `needs_repair` and align with StateEnumRegistry.
- Added composite events and metrics for `state_enum_unknown`, task control changes, and plan revision change repair.

## Removed

- Raw phase-003 process addenda are not carried forward as separate sections.

## Compatibility Notes

- baseline-v003 preserves v001 as the retained spine and only adds hardening contracts that do not expand v1 product scope.
- `needs_repair` is fail-closed and not automatically schedulable.
