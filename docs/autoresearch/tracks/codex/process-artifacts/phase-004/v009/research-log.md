# Research Log

Version: v009
Base version: v006
Status: rejected
Date: 2026-04-30T04:13:09+00:00

## Hypotheses

1. Phase-004 now has several high-value rejected slices, but compression is risky unless each candidate has an explicit gate and disposition.
2. The existing seven-item readiness sentence is correct but not taskable enough for Evaluator and compression writing.
3. A candidate disposition vocabulary can prevent raw rejected text from being copied into `baseline-v004`.

## Actions

- Expanded Compression Readiness Rule in requirements into owner/files, schema/data model, state transition, event/diagnostic, metric, recovery fixture, and acceptance/scope gates.
- Added candidate dispositions: `ready`, `rewrite_required`, `backlog`, `excluded`.
- Added `CompressionCandidateReadiness` design schema and the rule that phase summaries and compression reports must record candidate disposition.
- Added readiness test coverage for all four disposition outcomes.

## Decisions

- Treat readiness as a compression/code-review gate, not a runtime product feature.
- Allow `rewrite_required` candidates to contribute rewritten rules, but forbid copying their original wording into baseline.
- Keep out-of-scope provider/RBAC/HA/billing/governance expansion as `excluded`, even if the idea is otherwise plausible.

## Rejected Ideas

- Did not add a new dashboard, database or automation workflow for candidate tracking.
- Did not decide which v004-v008 candidates enter `baseline-v004`; that belongs to phase summary plus Evaluator.
- Did not alter root project docs or peer-track artifacts.

## Cross-Route References

- Peer route also has saturated all-5 candidates; this reinforces the need for readiness/disposition instead of score-only selection.
- No peer route text was copied.

## Resume Notes

- Next iteration should create a concrete phase-004 candidate map for v001-v009 so Evaluator can select a source and compression can synthesize `baseline-v004` without inheriting contradictions.

## Critic Verdict

- Decision: rejected after verification gate correction.
- Critic initially marked the version retained, but `prepare_iteration.py verify` rejected the retain decision because v006 already had all rubric dimensions at 5 and v009 had no strict numeric improvement.
- Keep the readiness gate and disposition vocabulary as compression material for phase summary and `baseline-v004/compression.md`.
