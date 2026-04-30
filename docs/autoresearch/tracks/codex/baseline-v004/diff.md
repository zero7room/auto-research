# Semantic Diff

Base version: v009
New version: baseline-v004

## Added

- Added `8.9 baseline-v004 合成实现切片` to requirement, consolidating v001/v006 retained spine and rewritten v004/v005/v007/v008/v009 candidate material.
- Added `10.2.5 baseline-v004 Composite Slice Map` to design, with `BaselineV004CompositeSlice`, rewritten transaction/nonce/ChannelConfig schemas and source copy policies.
- Added high-impact action and expanded ChannelConfig events, metrics and composite-slice tests.

## Changed

- Rewrote candidate-map material from v010 into a contradiction-free composite map: unlisted candidates are excluded unless a later ordinary version provides full readiness evidence.
- Strengthened ChannelConfigChange from publish-state prose into prepared/active/committed secret redaction and repair contracts.
- Kept v009 readiness disposition as documentation/compression process behavior, not runtime behavior.

## Removed

- Excluded raw v002/v003 transaction wording and raw v010 unmapped-candidate exception.
- Excluded governance UI, RBAC, external audit API, WebSocket expansion, provider setup flows, secret-vault product scope, HA, billing and retry feature expansion.

## Compatibility Notes

- Compatible with v009 as mechanical source: v001/v006 retained material remains intact, while rejected candidates enter only as rewritten composite slices.
- Baseline score resets with `Decision: baseline`; future ordinary rounds must compare against `baseline-v004`, not pre-compression process scores.
