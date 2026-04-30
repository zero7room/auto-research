# Scorecard

Version: v004
Base version: v001

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity | 4 | Section 8.7 names the replay matrix columns and acceptance criteria 55-57, but the added artifact/upload path rows still leave minor path interpretation work. |
| Architecture consistency | 4 | Design 10.2.3 ties the matrix to startup validation and report conflicts, though some row paths do not fully match the existing filesystem layout in design section 8. |
| Implementation readiness | 4 | Design 10.2.3 adds `ReplayPathMatrixRow` and startup validation steps, but the matrix is still a contract slice rather than a complete generated source definition. |
| Testability and acceptance criteria | 5 | Requirement 8.7 and criteria 55-57 require per-record fixture ownership, duplicate fixture failure, codegen failure, and conflict row ids. |
| Risk coverage | 5 | Requirement 8.6-8.7 continues to cover missing register entries, duplicate owners, stale tokens, schema drift, repair diagnostics, and startup blocking. |
| Recovery and observability | 5 | Design 10.2.3 attaches matrix row ids to `StartupReplayReport.conflicts[]`, strengthening operator mapping without weakening existing replay metrics. |
| Scope control for v1 | 4 | The change stays focused on canonical replay implementation slices, but adds another required artifact to an already broad v1 persistence scope. |

## Quality Signals

- Evidence density: High; the change is concentrated in requirement 8.7, design 10.2.3, and acceptance criteria 55-57.
- Unresolved ambiguity count: 2; artifact and upload path rows need alignment with the existing filesystem layout.
- Contradiction count: 2; `artifacts.jsonl` and `upload-record.json` do not match the earlier per-id artifact/upload records.
- Acceptance-test coverage: Strong; replay fixture ownership and startup conflict row ids are now explicit.
- Implementation taskability: Improved; record type, owner, metric, repair event, and fixture are assignable per row.
- Novelty worth adopting: The replay path matrix directly addresses v001 next hypothesis 2 and makes replay ownership more auditable.

Decision: rejected
Reason: v001 already has a score of 5 for testability and acceptance criteria, so v004 cannot strictly improve any numeric rubric dimension.
