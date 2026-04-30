# Research Log

Version: v003
Base version: v001
Status: pending critic
Date: 2026-04-30

## Hypotheses

1. v002 的事务方向有价值，但 Critic 指出 canonical path、active control identity 和 event union 不完整；从 v001 重做并修正这些点应能保留价值。
2. 全部改为 task-local 路径可以避免 plan/artifact 跨目录推断。
3. `control.json.activeChangeId` 与完整 ExecutorEvent union 能让启动修复有可验证证据。

## Actions

- Added corrected `TaskControlChange` and `PlanRevisionChange` contracts to requirement `8.7.3`.
- Added task-local design sections `10.3.1` and `10.3.2`.
- Added all transaction phase events to `ExecutorEvent` union.
- Added metrics and acceptance items 66-67.

## Decisions

- Active control carries `activeChangeId`.
- Plan revision transaction files live under `tasks/<taskId>/...`.
- Plan revision repair uses archive manifest, active revision, ChangeRecord and committed log quorum.

## Rejected Ideas

- Rejected v002's cross-directory `plans/<planId>` and top-level `artifacts/_archive` paths for this transaction contract.
- Deferred ChannelConfigChange again to avoid mixing unrelated transaction surfaces.

## Cross-Route References

- Peer fail-closed retry control signal informed the stale-token and terminal-task failure posture, rewritten without adopting retry-specific scope.

## Resume Notes

- Next round can move to SSE/read-model payload schemas; if v003 is rejected, fix only concrete critic issues before expanding scope.

## Critic Verdict

- Decision: rejected
- Reason: Rejected because the new committed event names conflict across requirement and design, making implementation ambiguous.
- Response: Next iteration must keep the task-local transaction contract but use one canonical event set: `task_control_prepared`, `task_control_active_written`, `task_control_committed`, `task_control_failed`, `task_control_repaired`, `plan_revision_prepared`, `plan_revision_archive_written`, `plan_revision_active_written`, `plan_revision_change_record_written`, `plan_revision_committed`, `plan_revision_failed`, `plan_revision_repaired`.
