# Compression Report

Track: claude-code
Phase: phase-001
Compressed version: baseline-v001
Source version: v002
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

- Selected source version: v002
- Rationale: v002 is the latest valid retained version in phase-001. It strictly improves Testability, Risk coverage, and Recovery/Observability over v001 without regression. v003-v010 are rejected and must not be used as the compressed baseline, even though several contain useful hypotheses.

## Composite Rules

- `requirement.md` and `design.md` in this directory are the canonical usable baseline for phase-002.
- The baseline includes only validated retained content through v002: Task state closure, controlled `failed -> queued` retry, TaskBudget, in-flight idempotency recovery, metrics, and acceptance criteria.
- Rejected v003-v010 governance, audit, SLA, promotion, and scope-control content is excluded from baseline rules unless a future ordinary round rewrites and revalidates it.

## Evolution Explanation

- What improved: phase-001 validated the initial task-state and recovery model through v002, with stronger tests, risk coverage, and recovery observability.
- What was rejected: v003-v010 retained verdicts were downgraded because they violated retain-rule comparisons or introduced recovery/observability regressions.
- What was deferred: critic guard hardening, audit/SLA diagnostics, event schemaVersion, CriticalNodePolicy/SkillManifest strong validation, and scope-control ideas from rejected versions.
- Why this baseline is safer: it avoids inheriting the invalid retained chain and restarts phase-002 from the latest mechanically valid baseline.

## Compression Quality Gate

- Requirement/design consistency checked: yes; compressed docs are copied from valid retained v002.
- No unresolved contradiction inherited: yes; rejected v003-v010 ideas are not baseline commitments.
- v1 scope boundary checked: yes; provider expansion, automatic promote, database audit, and deep subagents remain deferred.
- Acceptance and recovery behavior checked: yes; v002 carries explicit recovery and acceptance improvements.
- Next-round hypotheses separated from baseline commitments: yes; rejected ideas are hypothesis inputs only.

## Synthesis Notes

- Keep the validated retained content through v002: Task state closure, controlled `failed -> queued` retry, TaskBudget, in-flight idempotency recovery, metrics, and acceptance criteria.
- Treat v003-v010 as rejected lessons and hypothesis sources only.
- Treat the compressed baseline as a score reset; future retained versions compare against baseline-v001, not v002's numeric scorecard.

## Excluded Ideas

- Do not inherit v003-v010 wholesale. Their governance, audit, SLA, promotion, and scope-control content must be rewritten and revalidated if used.
- Continue deferring multi-machine deployment, Slack/Enterprise WeChat providers, prompt versioning/model routing, automatic promote, database audit, merged jsonl storage, subagent depth >= 2, and standalone RetryPolicy.
- v010 scope-control ideas are useful but cannot override the recovery/observability regression chain.

## Resume Packet

- Start the next batch from `baseline-v001`.
- Treat `baseline-v001` as a baseline reset; do not score future retained versions against pre-compression scores.
- Do not include `baseline-v001` in future compression candidate windows.
- Next batch should first harden critic guard behavior, then borrow at most 1-2 high-value rejected ideas such as audit/SLA diagnostics or event schemaVersion. Run verify before `next` so rejected history cannot become the new base.
