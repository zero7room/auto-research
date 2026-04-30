# Compression Report

Track: codex
Phase: phase-001
Compressed version: baseline-v001
Source version: v007
Date: 2026-04-29T07:06:19+00:00

## Candidate Window

- v001
- v002
- v003
- v004
- v005
- v006
- v007
- v008
- v009
- v010

## Evaluator Verdict

- Selected source version: v007
- Rationale: v007 is the latest valid retained version in phase-001 and has the strongest stable rubric profile: Req=5, Arch=5, Impl=5, Test=5, Risk=4, R&O=5, Scope=4. It preserves the earlier retained decisions and adds a directly implementable bounded failed-task retry baseline with `TaskRetryState`, failure classes, retry budget, state transitions, events, metrics, and tests. v008-v010 are rejected and cannot be used as the compressed baseline.

## Composite Rules

- `requirement.md` and `design.md` in this directory are the canonical usable baseline for phase-002.
- The baseline includes only the retained chain through v007: durable TaskList/ChangeRecord/ArtifactRecord contracts, MessageGuard thresholds, schemaVersion compatibility, deterministic notify target resolution, TaskList repair, and bounded failed-task retry.
- Rejected v008-v010 policy-audit content is excluded from baseline rules until matcher schema, soft-delete semantics, and repair state machines are consistent.

## Evolution Explanation

- What improved: phase-001 turned implicit workflow concepts into durable records, executable state transitions, observable repair/retry behavior, and concrete acceptance tests.
- What was rejected: draft confirmation nonce, inconsistent PolicyChangeLog delete behavior, CriticalNodePolicy soft-delete mismatch, and skill dependency rules that relied on undefined `NodeMatcher.kind="skill"`.
- What was deferred: recovery SLA budget split, binding reset/dead-letter recovery, full audit API/governance panel, governance mutex, and draft nonce repair.
- Why this baseline is safer: it carries the last valid retained implementation-ready model forward while keeping rejected policy/audit experiments as hypotheses rather than baseline commitments.

## Compression Quality Gate

- Requirement/design consistency checked: yes; compressed docs are copied from valid retained v007.
- No unresolved contradiction inherited: yes; known contradictions from v008-v010 are excluded.
- v1 scope boundary checked: yes; audit UI/governance expansion remains deferred.
- Acceptance and recovery behavior checked: yes; TaskList repair and bounded retry include events, metrics, and tests.
- Next-round hypotheses separated from baseline commitments: yes; policy audit and SLA work are listed as future hypotheses only.

## Synthesis Notes

- Keep the v007 bounded failed-task retry model as the next big-round baseline.
- Carry forward TaskList, ChangeRecord, ArtifactRecord, MessageGuard thresholds, schemaVersion requirements, notify binding resolution, TaskList repair, and retry observability from the retained chain through v007.
- Treat the compressed baseline as a score reset; future retained versions compare against baseline-v001, not v007's numeric scorecard.

## Excluded Ideas

- v001 draft confirmation / nonce work is deferred until draft paths and promotion transaction files are aligned.
- v008 PolicyChangeLog is deferred because delete semantics conflicted with soft delete and `pending_audit_repair` lacked a schema/state machine.
- v009 CriticalNodePolicy soft-delete changes are rejected because requirement and design disagreed.
- v010 high-risk skill policy dependency is rejected until `NodeMatcher.kind="skill"` is defined in the matcher schema.
- Recovery SLA budget split, binding reset/dead-letter recovery, audit API/governance panel, governance mutex, and draft nonce repair remain candidate hypotheses, not inherited baseline commitments.

## Resume Packet

- Start the next batch from `baseline-v001`.
- Treat `baseline-v001` as a baseline reset; do not score future retained versions against pre-compression scores.
- Do not include `baseline-v001` in future compression candidate windows.
- Next batch should first define `NodeMatcher.kind="skill"` consistently in requirement and design, then reintroduce PolicyChangeLog narrowly. Recovery SLA budget split and outbound binding reset/dead-letter recovery can follow. Audit API and governance UI remain deferred to avoid v1 scope expansion.
