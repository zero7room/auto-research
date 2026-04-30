# Semantic Diff

Base version: v015
New version: baseline-v002

## Added

- Composite baseline contracts from phase-002: ChannelJob dedupe/dead-letter/reset, EventEnvelope accepted cursor, ChannelConfigChange secret transaction, SubagentRun/SubagentResult, ToolAuthorizationDecision, UploadRecord, result acceptance, ContextCompaction, and UsageLedger.
- Requirement acceptance criteria 39-50 covering adopted phase-002 contracts.
- Design schemas, file layout, ExecutorEvent kinds, startup repair steps, metrics, and tests for adopted contracts.

## Changed

- `completed` task semantics now require owner result acceptance after Executor completion.
- SSE replay is based on accepted event cursor projection rather than raw fileOffset alone.
- Startup scan now includes usage ledger, event cursor, channel job/config, context compaction, and policy repair phases.

## Removed

- Direct inheritance of known flawed candidates: v027, v028, v032, v036, and v037.
- Out-of-scope governance UI, RBAC, external audit API, HA runbook, vector memory, provider expansion, and billing/product pricing.

## Compatibility Notes

- v015 remains the retained spine; baseline-v002 is a compressed composite and score reset.
- Old tasks without upload records, usage ledger, context compactions, or accepted cursor index remain valid; projections default to empty and rebuild from append-only sources.
- Process directories v011-v040 were kept for short-term audit with `--keep-process`.
