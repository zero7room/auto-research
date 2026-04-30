# Semantic Diff

Base version: v001
New version: v004

## Added

- Task-local `TaskControlChange` and `PlanRevisionChange` contracts.
- `control.json.activeChangeId`.
- Full ExecutorEvent union rows for transaction phases.
- Metrics `task_control_repair_total` and `plan_revision_change_total`.
- Acceptance items 66-67.

## Changed

- Unified committed event names across requirement and design:
  - `task_control_committed`.
  - `plan_revision_committed`.
- Reworked rejected v003 concept from retained v001 base without the event-name aliases.

## Removed

- Removed the conflicting event-name pattern `task_control_change_committed` / `plan_revision_change_committed` from this proposal.

## Compatibility Notes

- Existing worker-facing `control.json` remains, with one added identity field.
- No plan patch mode, multi-active-task behavior, new provider, RBAC or HA scope is added.
