# Research Log

Version: v010
Base version: v006
Status: rejected
Date: 2026-04-30T04:21:12+00:00

## Hypotheses

1. The final ordinary round should improve compression safety, not add another runtime slice.
2. Phase-004 has useful rejected material, but baseline-v004 needs an explicit map separating copyable retained spine from rewrite-only candidates.
3. Evaluator can make a better source decision if the final candidate map states keep rules and exclude rules per version.

## Actions

- Added a phase-004 compression candidate map in requirements.
- Added `Phase004CompressionCandidate` and `phase004CandidateMap` in design.
- Classified v001 and v006 as `ready` retained-spine material, and v004/v005/v007/v008/v009 as `rewrite_required` synthesis material.
- Added an acceptance item and test bullet requiring compression reports to record the candidate map and forbid raw copying from rewrite-only candidates.

## Decisions

- Treat v001 replay/state slices and v006 usage/context slices as the safest baseline spine.
- Treat transaction, SSE/read-model, nonce, channel config and readiness-gate versions as valuable but rewrite-required because they were rejected or mechanically blocked by saturated scores.
- Exclude governance UI, RBAC, external audit API, WebSocket, provider setup flows and secret-vault product scope from baseline-v004.

## Rejected Ideas

- Did not attempt to make v010 a new runtime feature.
- Did not classify v002/v003 as compression candidates because v004 supersedes their transaction-contract direction with cleaner event naming.
- Did not copy peer baseline text; peer progress is noted only as a cross-route signal.

## Cross-Route References

- Peer route appears to have reached `baseline-v004`; this reinforces that codex should compress now rather than continue adding phase-004 process versions.
- No peer material was adopted verbatim.

## Resume Notes

- After Critic, run phase summary and make the candidate map the center of Evaluator instructions.
- `baseline-v004` should be conservative: use a non-compressed source as required, but synthesize final docs from the latest retained spine plus readiness-passing rewrites only.

## Critic Verdict

- Decision: rejected.
- Reason: Unmapped-candidate handling is inconsistent between the new requirements and design.
- Keep the candidate-map concept as compression material only after removing the conflict: final compression should either forbid unmapped candidates or require Evaluator to name an explicit safe rewrite in the compression report, not both.
