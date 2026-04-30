# Scorecard

Version: v001
Base version: baseline-v002

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity | 5 | `requirement.md` 8.6 defines the `CanonicalReplayRegister` fields and rules, and 10.1 items 51-54 make the startup replay behavior explicit. |
| Architecture consistency | 5 | `design.md` 10.2.2 adds the replay register schema and `design.md` 17.2 places it before schema readers, repair, and Executor startup. |
| Implementation readiness | 5 | `design.md` 10.2.2 provides concrete `CanonicalReplayEntry` and `StartupReplayReport` types plus a five-step startup validation sequence. |
| Testability and acceptance criteria | 5 | `requirement.md` 10.1 items 51-54 and `design.md` 20.1 enumerate missing-register, duplicate-owner, high-schema, stale-token, TaskList conflict, and usage-ledger fixtures. |
| Risk coverage | 5 | `requirement.md` 8.6 requires single `projectionOwner`, append-only-first repair, stale event rejection, and Executor blocking when required record types are missing. |
| Recovery and observability | 5 | `design.md` 17.2 writes `startup-replay-report.json`, and `design.md` 19 adds `startup_replay_conflict_total` and `startup_replay_record_total`. |
| Scope control for v1 | 5 | `diff.md` Compatibility Notes state the register is a startup validation and diagnostic layer that does not change business state machines or existing file formats. |

## Quality Signals

- Evidence density: 4 new acceptance criteria, 1 new requirement section, 1 new design schema section, 2 new replay metrics.
- Unresolved ambiguity count: 0 material blockers found in the permitted files.
- Contradiction count: 0 material contradictions found against baseline-v002 startup recovery.
- Acceptance-test coverage: 6 canonical replay fixture classes named in `requirement.md` 10.1 item 54 and expanded in `design.md` 20.1.
- Implementation taskability: concrete TypeScript-shaped schemas plus ordered startup validation and blocking behavior.
- Novelty worth adopting: canonical replay ownership closes the baseline-v002 gap where multiple readers could independently interpret startup state.

Decision: retained
Reason: At least recovery, observability, implementation readiness, and testability improve without any dimension dropping below 5.
