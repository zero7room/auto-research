# Scorecard

Version: v010
Base version: v006

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity | 4 | requirement.md 8.7.7 clearly maps phase-004 candidate dispositions, but requirement.md 10.1 item 67 forbids unmapped candidates while design.md 10.2.3 leaves an Evaluator safe-rewrite exception. |
| Architecture consistency | 4 | design.md 10.2.3 adds `Phase004CompressionCandidate` and `phase004CandidateMap`, but its unlisted-version exception conflicts with requirement.md 10.1 item 67. |
| Implementation readiness | 4 | design.md 10.2.3 provides a typed schema, `sourceCanBeCopied`, keep rules and exclude rules, but unlisted candidate handling still needs judgment. |
| Testability and acceptance criteria | 4 | requirement.md 10.1 item 67 and design.md 20.1 add candidate-map/source-copy tests, but no test resolves the design exception for unmapped candidates. |
| Risk coverage | 5 | requirement.md 8.7.7 marks v004/v005/v007/v008/v009 as `rewrite_required` with explicit exclude/defer rules, and design.md 10.2.3 blocks raw copying through `sourceCanBeCopied=false`. |
| Recovery and observability | 5 | design.md 17.2 retains startup replay/recovery sequencing and design.md 19 retains replay, state enum, usage, context and repair metrics. |
| Scope control for v1 | 4 | diff.md says no runtime product behavior was removed and requirement.md 8.7.7 says the map does not change v1 runtime scope, but the unmapped-candidate exception weakens compression scope control. |

## Quality Signals

- Evidence density: 7 mapped candidates, 1 new typed candidate schema, 1 new acceptance item, 1 new unit/integration test bullet.
- Unresolved ambiguity count: 1 - unmapped candidates are forbidden by requirement.md 10.1 item 67 but conditionally allowed by design.md 10.2.3.
- Contradiction count: 1 - `baseline-v004` unmapped-candidate eligibility differs between requirement.md 8.7.7/10.1 item 67 and design.md 10.2.3.
- Acceptance-test coverage: requirement.md 10.1 item 67 plus design.md 20.1 candidate-map tests cover classification and `sourceCanBeCopied=false`.
- Implementation taskability: Strong for mapped candidates; unclear for unlisted v002/v003/v010 because of the Evaluator exception.
- Novelty worth adopting: The ready/rewrite-required/source-copy map is useful compression guidance once the unmapped-candidate rule is made consistent.

Decision: rejected
Reason: Unmapped-candidate handling is inconsistent between the new requirements and design.
