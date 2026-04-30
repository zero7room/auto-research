# Semantic Diff

Base version: v001
New version: v003

## Added

- Corrected task-local `TaskControlChange` and `PlanRevisionChange` contracts.
- `control.json.activeChangeId` as the active-control identity link.
- Full ExecutorEvent union entries for task control and plan revision transaction phases.
- Metrics `task_control_repair_total` and `plan_revision_change_total`.
- Acceptance items 66-67.

## Changed

- Reworked v002's rejected transaction concept against retained v001, replacing ambiguous cross-directory paths with task-local canonical files.
- Strengthened recovery rules to use explicit quorum evidence rather than active derived files alone.

## Removed

- Removed v002's implied top-level `plans/<planId>` and `artifacts/_archive` paths from the proposal.

## Compatibility Notes

- Existing worker-facing `control.json` remains, with one additional `activeChangeId` field for repair.
- v1 still uses full rewrite linear plan revisions and single active task.
