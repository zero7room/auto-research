# Research Log

Version: v005
Base version: v001
Status: pending critic
Date: 2026-04-30

## Hypotheses

1. baseline-v003 的 Client Projection Contract 还缺 payload schema；补齐 `SseProjectionEnvelope` 能提高客户端实现可行性。
2. 把 diagnostic 与 values/custom 明确分离可降低 stale/schema invalid raw event 污染客户端状态的风险。
3. 不引入 WebSocket 或新客户端功能，只收敛现有 SSE 续传合同。

## Actions

- Added SSE/read-model minimum payload schema to requirement `8.7.2`.
- Added `SseProjectionEnvelope`, payload types and projection rules to design `10.2.3`.
- Strengthened design section 16 and SSE projection tests.
- Added acceptance item 66 for SSE/read-model projection.

## Decisions

- Public client cursor is accepted event id, not raw file offset.
- `client/projections/sse` is the only SSE envelope owner.
- Diagnostic payloads never mutate client reducer state.

## Rejected Ideas

- Deferred ChannelConfigChange and transaction fixes; this round focuses only on read-model projection.
- Did not add WebSocket or client ack protocol.

## Cross-Route References

- Peer retry client-experience backlog was not imported; this codex slice only clarifies accepted-cursor projection semantics.

## Resume Notes

- Next round should cover usage ledger privacy and context snapshot pinning as implementation slices.

## Critic Verdict

- Decision: rejected
- Reason: v005 is rejected by verification because no rubric dimension strictly improves over v001 despite useful SSE/read-model specificity.
- Response: Preserve the SSE/read-model schema as compression/evaluator input, but continue the ordinary loop from latest valid retained `v001`.
