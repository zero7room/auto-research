# Phase Summary

Track: codex
Phase: phase-001
Batch size: 10
Covered versions: v001-v010
Latest retained: v007
Compressed baseline: baseline-v001
Date: 2026-04-29T06:45:37+00:00

## Batch Direction

- Tighten implementation readiness for the AI workflow requirements without expanding v1 product scope.
- Convert implicit concepts into durable contracts: TaskList, GuardDecision, schema versions, channel notification results, repair records, retry state, and policy audit.
- Use peer-route retained work only as hypothesis input; retain codex wording and codex scoring baselines.

## Version Outcomes

| Version | Decision | Scores |
| --- | --- | --- |
| v001 | rejected | Req=4, Arch=3, Impl=4, Test=4, Risk=4, R&O=4, Scope=4 |
| v002 | retained | Req=4, Arch=4, Impl=4, Test=4, Risk=4, R&O=4, Scope=4 |
| v003 | retained | Req=4, Arch=4, Impl=4, Test=5, Risk=4, R&O=4, Scope=4 |
| v004 | retained | Req=4, Arch=4, Impl=4, Test=5, Risk=4, R&O=5, Scope=4 |
| v005 | retained | Req=5, Arch=5, Impl=4, Test=5, Risk=4, R&O=5, Scope=4 |
| v006 | retained | Req=4, Arch=4, Impl=5, Test=5, Risk=4, R&O=5, Scope=4 |
| v007 | retained | Req=5, Arch=5, Impl=5, Test=5, Risk=4, R&O=5, Scope=4 |
| v008 | rejected | Req=3, Arch=3, Impl=3, Test=4, Risk=4, R&O=4, Scope=3 |
| v009 | rejected | Req=4, Arch=3, Impl=4, Test=5, Risk=4, R&O=5, Scope=4 |
| v010 | rejected | Req=4, Arch=3, Impl=3, Test=4, Risk=4, R&O=5, Scope=4 |

## Quality Signals

- Evidence density: v007 is the strongest retained baseline because it anchors retry behavior in named records, events, metrics, and tests.
- Unresolved ambiguity count: v008-v010 exposed unresolved policy audit and matcher-schema ambiguity; carry those forward as rejected lessons, not as base material.
- Contradiction count: v009 and v010 introduced requirement/design mismatch around CriticalNodePolicy and `NodeMatcher.kind="skill"`.
- Acceptance-test coverage: v006-v007 improved recovery and retry acceptance coverage most clearly.
- Implementation taskability: v007 is directly taskable around `TaskRetryState`, failure classes, retry/exhausted/block events, metrics, and tests.
- Novelty worth adopting: bounded failed-task retry from v007 is worth carrying into the next batch; policy audit needs schema groundwork first.

## Retained Decisions

- v002 retained TaskList, ChangeRecord, and ArtifactRecord as first-class durable records.
- v003 retained MessageGuard thresholds, stable rule ids, fallback commands, and high-impact false-positive constraints.
- v004 retained schemaVersion requirements for core events and state records, including startup compatibility behavior.
- v005 retained deterministic `notify_bound_channel` target resolution and per-binding NotifyResult details.
- v006 retained TaskList startup repair with `TaskListRepair`, `task_list_repair` events, diagnostics, and tests.
- v007 retained bounded failed-task retry with `TaskRetryState`, failure classes, retry/exhausted/block events, metrics, and tests.

## Rejected Or Deferred Ideas

- v001 rejected: draft confirmation / nonce work conflicted with filesystem layout. Revisit only after explicitly aligning draft paths and promotion transaction files.
- v008 rejected: PolicyChangeLog delete semantics conflicted with soft delete, and `pending_audit_repair` was referenced without a schema/state machine.
- v009 rejected: requirement and design disagreed on CriticalNodePolicy soft-delete fields.
- v010 rejected: high-risk skill policy dependency required `NodeMatcher.kind="skill"` but the matcher schema did not define it.
- Deferred: recovery SLA budget split, binding reset/dead-letter recovery, audit API/governance panel, governance mutex, and draft confirmation nonce repair.

## Cross-Route Signals

- Peer route advanced faster and provided useful retained signals around TaskList repair, policy audit, notification semantics, eval rigor, and governance risks.
- Adopted peer ideas only after rewriting into codex contracts; direct copying was avoided.
- Peer PolicyChangeLog work is promising, but codex needs to define `NodeMatcher.kind="skill"` before policy-audit dependency rules can be retained.

## Direction For Next Batch

- Start from compressed baseline `baseline-v001`, which was generated from latest valid retained `v007`, not rejected `v008-v010`.
- First priority: define `NodeMatcher.kind="skill"` consistently in requirement and design, then reattempt the narrow PolicyChangeLog model with soft-delete and staged publish.
- Second priority: add recovery SLA budget split across lock detection, schema validation, TaskList repair, locked-job scan, retry scheduling, and Executor startup.
- Third priority: binding reset/dead-letter recovery for failed outbound bindings.
- Keep v1 scope strict; avoid introducing full audit API or governance UI until the core policy/changelog model is retained.

## Context Reset Packet

- Start the next batch from `baseline-v001`.
- Read this phase summary, `baseline-v001/compression.md`, the compressed `requirement.md` and `design.md`, latest retained `next-hypotheses.md`, and the new version's generated `cross-route-reference.md`.
- Do not rely on prior chat context; restate assumptions from files before editing the next version.
- Latest retained baseline: `baseline-v001` generated from `v007`.
- Latest rejected versions to learn from, not copy from: `v008`, `v009`, `v010`.
- Known blocker for PolicyChangeLog retention: `kind=skill` matcher is missing from `NodeMatcher`; add it before relying on high-risk skill dependency checks.
