# Semantic Diff

Base version: v001
New version: v002

## Added

- Requirement-level minimum contracts for `TaskControlChange` and `PlanRevisionChange`.
- Design sections `10.3.1 TaskControlChange` and `10.3.2 PlanRevisionChange`.
- Events for control and revision transaction phases.
- Metrics `task_control_repair_total` and `plan_revision_change_total`.
- Acceptance items 66-67.

## Changed

- Strengthened baseline-v003 `Transactional Control And Revision Surfaces` from prose into exact schemas, file paths and startup repair windows.
- Split combined control/revision testing into explicit `TaskControlChange` and `PlanRevisionChange` fixture sets.

## Removed

- Nothing.

## Compatibility Notes

- `control.json` and active plan revision remain the worker-facing derived files.
- New contracts add audit and repair requirements around existing v1 behavior; they do not introduce plan patch mode or multi-active-task behavior.
