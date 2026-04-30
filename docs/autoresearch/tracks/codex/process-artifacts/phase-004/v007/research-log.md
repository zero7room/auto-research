# Research Log

Version: v007
Base version: v006
Status: rejected
Date: 2026-04-30

## Hypotheses

1. `PendingHighImpactAction` 已有基本字段，但缺 issue/consume/replay repair 的可执行合同。
2. 高影响动作是安全边界，即使全维度已饱和，也值得作为压缩候选探索。
3. 把 consumed file update 绑定 accepted event cursor 可以避免 stale event 双重消费。

## Actions

- Added High-impact nonce implementation slice in requirement `8.7.5`.
- Added `HighImpactActionRejectReason`, `HighImpactNonceRepair`, files, events and consume algorithm in design `10.2.3`.
- Added high-impact nonce events, metrics and replay tests.
- Added acceptance item 67.

## Decisions

- Natural-language-only matches never consume high-impact actions.
- `consumedByEventId` is set only after an accepted event exists.
- Replay repairs file/event divergence fail closed when the referenced event is stale or rejected.

## Rejected Ideas

- Did not add governance UI or external audit API.
- Did not expand high-impact actions beyond baseline-v003 list.

## Cross-Route References

- Peer user-signal safety theme is echoed as nonce consume safety, but no retry-specific UX is imported.

## Resume Notes

- Next round should cover ChannelConfigChange or compression-readiness implementation checklist.

## Critic Verdict

- Decision: rejected.
- Reason: v006 already scored all 5s, so the retain rule cannot be satisfied without a strict numeric improvement.
- Keep as compression material only if the nonce issue/consume/replay contract can be synthesized with the retained v006 spine and without adding governance UI, RBAC, or external audit scope.
