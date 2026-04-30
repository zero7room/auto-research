# Research Log

Version: v004
Base version: v001
Status: pending critic
Date: 2026-04-30

## Hypotheses

1. v003 的唯一 blocking issue 是 committed 事件命名冲突；统一事件名即可保留 task-local transaction hardening。
2. 事件命名应避免 `*_change_committed` 与 `*_committed` 混用，使用 requirement/design 同一套 union。
3. 只修正 transaction surface，不扩展新功能，避免重复引入歧义。

## Actions

- Added corrected `TaskControlChange` and `PlanRevisionChange` contracts from v001 base.
- Used one canonical event set in both requirement and design.
- Added `control.json.activeChangeId`, task-local paths, metrics, tests and acceptance items 66-67.

## Decisions

- Canonical committed events are `task_control_committed` and `plan_revision_committed`.
- The older names `task_control_change_committed` and `plan_revision_change_committed` are not used.
- Plan revision transaction remains task-local and full-rewrite.

## Rejected Ideas

- Rejected alternate event aliases to avoid future projection ambiguity.
- Deferred SSE/read-model work until this transaction contract is either retained or explicitly abandoned.

## Cross-Route References

- Peer route's fail-closed posture remains a general safety input only; no retry-specific scope is adopted.

## Resume Notes

- If retained, continue with SSE/read-model projection schemas.

## Critic Verdict

- Decision: rejected
- Reason: v004 is rejected by verification because no rubric dimension strictly improves over v001 despite useful transaction-contract detail.
- Response: Keep the unified transaction-contract material as compression/evaluator input, but continue the ordinary loop from latest valid retained `v001`.
