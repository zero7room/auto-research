# Research Log

Version: v006
Base version: v001
Status: pending critic
Date: 2026-04-30

## Hypotheses

1. baseline-v003 的 usage/context 规则需要 owner module、schema、event、metric 和 recovery fixture 映射。
2. Ledger 隐私拒绝和 `sourceEventId` 幂等是 recovery + privacy 的共同边界，必须写入事件 union 和测试。
3. `ExecutorContextSnapshot` 显式 schema 能防止运行中 compaction 污染已加载上下文。

## Actions

- Added Usage/context implementation slice in requirement `8.7.4`.
- Added `UsagePrivacyDiagnostic` and `ExecutorContextSnapshot` to design `7.3`.
- Added usage privacy/context snapshot events, metrics and tests.
- Added acceptance item 66.

## Decisions

- Privacy-violating ledger rows remain append-only but are rejected from budget projection.
- Running executors never hot-swap SUMMARY/MEMORY after snapshot pinning.
- Context snapshot repair blocks executor start on sha mismatch or missing cursor.

## Rejected Ideas

- Deferred high-impact nonce to a later round.
- Did not introduce budget UI or policy changes.

## Cross-Route References

- Peer route retry-budget ideas were not imported; codex v006 narrows to usage privacy and context snapshot safety.

## Resume Notes

- Next round should define HighImpactAction nonce ownership and double-consume recovery.
