# Semantic Diff

Base version: v006
New version: v007

## Added

- High-impact nonce implementation slice table.
- `HighImpactActionRejectReason` and `HighImpactNonceRepair`.
- Events `high_impact_action_issued`, `high_impact_action_consumed`, `high_impact_action_rejected`, `high_impact_action_repaired`.
- Metrics for issue/reject/repair outcomes.
- Acceptance item 67 and replay tests.

## Changed

- Strengthened `PendingHighImpactAction` from field list into issue/consume/replay-repair lifecycle.

## Removed

- Nothing.

## Compatibility Notes

- Does not add new high-impact action intents beyond baseline-v003.
- Does not create governance UI, RBAC or external audit API.
