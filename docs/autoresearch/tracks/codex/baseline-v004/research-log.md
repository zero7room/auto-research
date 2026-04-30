# Research Log

Version: baseline-v004
Base version: v009
Status: baseline
Date: 2026-04-30T04:32:20+00:00

## Hypotheses

1. v009 is the safest mechanical source because it contains v006 latest retained spine plus v001 replay/state matrix and a non-contradictory readiness gate.
2. The final baseline should not simply copy rejected candidates; it should synthesize only rules that can be represented across requirement, design, schema, event, metric, recovery fixture and acceptance.
3. v010's candidate-map concept is useful only after removing the unmapped-candidate contradiction identified by Critic.

## Actions

- Ran Evaluator, which selected v009 as the non-compressed compression source.
- Generated `baseline-v004` from v009.
- Rewrote requirement/design to add baseline-v004 composite slices for replay/state, task/revision transaction repair, SSE projection, usage/context, high-impact nonce, ChannelConfig and compression readiness.
- Expanded events, metrics and tests for the rewritten composite slices.

## Decisions

- Keep v001 replay/state matrix and v006 usage/context matrix as `ready` spine.
- Rewrite v004, v005, v007, v008 and v009 material into baseline-v004 composite slices.
- Treat v009 readiness/disposition gate as documentation process behavior with no runtime event or metric.

## Rejected Ideas

- Excluded raw v002/v003 transaction aliases and raw v010 unmapped-candidate exception.
- Deferred governance UI, RBAC, external audit API, provider setup, WebSocket, secret-vault product scope, HA, billing and retry expansion.
- Excluded any candidate lacking readiness evidence across owner/schema/event/metric/recovery/test/scope.

## Cross-Route References

- Peer `claude-code` had already produced `baseline-v004`, which was used only as timing signal. No peer text was copied.

## Resume Notes

- Start phase-005 from `baseline-v004`.
- Suggested phase-005 focus: convert composite slices into repo-module task maps, fixture directories, generated schema/OpenAPI/SSE artifacts and acceptance-test order.
- Do not start a new ordinary batch until the user gives suggestions or asks to continue.
