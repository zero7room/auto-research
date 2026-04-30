# Semantic Diff

Base version: v001
New version: v006

## Added

- Usage/context implementation slice table.
- `UsagePrivacyDiagnostic` and `ExecutorContextSnapshot` schemas.
- Events `usage_ledger_privacy_rejected`, `context_snapshot_pinned`, `context_snapshot_rejected`.
- Metrics `usage_ledger_privacy_rejected_total` and `context_snapshot_pin_total`.
- Acceptance item 66.

## Changed

- Strengthened usage ledger privacy and context snapshot pinning from prose into schema/event/metric/test contracts.

## Removed

- Nothing.

## Compatibility Notes

- Does not change ledger append-only storage; privacy violations are rejected from projection, not deleted.
- Does not change context compaction facts; snapshot pinning only controls what a running executor can observe.
