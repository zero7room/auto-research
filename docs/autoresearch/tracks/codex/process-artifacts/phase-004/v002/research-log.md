# Research Log

Version: v002
Base version: v001
Status: pending critic
Date: 2026-04-30

## Hypotheses

1. `TaskControlChange` 和 `PlanRevisionChange` 已在 baseline-v003 中被列为事务面，但还缺 exact schema；补齐状态、文件、事件、metric 和修复窗口会提高架构一致性和恢复可实现性。
2. 这两个面都是既有 v1 能力的安全硬化，不增加新产品 scope。
3. 用四点校验描述 PlanRevisionChange 可以降低旧 artifact、active revision 和 ChangeRecord 漂移风险。

## Actions

- Expanded requirement `8.7.3 Transactional Control And Revision Surfaces` with minimum contracts for `TaskControlChange` and `PlanRevisionChange`.
- Added design sections `10.3.1 TaskControlChange` and `10.3.2 PlanRevisionChange`.
- Added metrics, tests and acceptance items 66-67.

## Decisions

- `control.json` is an active derived file; `TaskControlChange` is the append-only transaction audit.
- Plan revision changes require archive manifest, active revision, ChangeRecord and committed log quorum.
- Stale fencing token, terminal task and ambiguous revision repair fail closed.

## Rejected Ideas

- Deferred ChannelConfigChange detail because this round focuses on task control and plan revision surfaces.
- Did not introduce plan patch/rebase semantics; v1 remains full-rewrite linear revision.

## Cross-Route References

- Peer retry guidance reinforces fail-closed behavior around user signals, but codex v002 rewrites that as generic control/revision transaction safety rather than importing retry scope.

## Resume Notes

- Next round should define SSE/read-model payload schemas using `SseProjectionContract`, accepted cursors and projection ownership.

## Critic Verdict

- Decision: rejected
- Reason: v002 adds valuable transaction contracts but leaves contradictory paths and recovery/event references.
- Response: Next iteration must start from latest retained `v001`, keep the useful transaction idea, and fix canonical task-local paths, `control.json` change identity, and event union membership.
