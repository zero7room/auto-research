# Research Log

Version: baseline-v002
Base version: v015
Status: baseline
Date: 2026-04-29T12:25:35+00:00

## Hypotheses

1. v015 is the safest retained source because it is the latest retained all-5 candidate.
2. Rejected candidates can still improve the compressed baseline if their contradictions are corrected during synthesis.
3. The next batch will be safer if the broad phase-002 exploration is collapsed into one self-contained baseline with explicit exclusions.

## Actions

- Ran Evaluator; selected source version v015.
- Ran compression to create baseline-v002 from v015.
- Synthesized selected safe candidates into requirement/design: v023, v029, v030, v033, v034, v035, v038, v039, v040.
- Completed compression.md with verdict, composite rules, quality gate, exclusions, and resume packet.

## Decisions

- Keep v015 as the retained spine.
- Adopt only candidate ideas with complete schema/event/metric/recovery/test coverage.
- Treat v027, v028, v032, v036, and v037 as excluded except where superseded by corrected later versions.

## Rejected Ideas

- Governance UI, RBAC, external audit API, HA/multi-runtime runbook, vector memory, provider expansion, billing/product pricing.
- Raw startup SLA conflict from v027, raw epoch/token gap from v028, subagent path split from v032, incomplete result acceptance from v036/v037.

## Cross-Route References

- Peer baseline-v002 favored conservative compression; Codex baseline-v002 follows the same principle while synthesizing corrected rejected-candidate material into a single self-contained baseline.

## Resume Notes

- Start phase-003 from baseline-v002.
- First phase-003 pass should check event union, Task/Thread state enums, startup scan order, metrics, acceptance numbering, and recovery rules.
