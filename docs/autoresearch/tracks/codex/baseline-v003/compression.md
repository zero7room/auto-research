# Compression Report

Track: codex
Phase: phase-003
Compressed version: baseline-v003
Source version: v001
Date: 2026-04-29T14:35:28+00:00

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
- v011
- v012
- v013
- v014
- v015
- v016
- v017
- v018
- v019
- v020
- v021
- v022
- v023
- v024
- v025
- v026
- v027
- v028
- v029
- v030
- v031
- v032
- v033

## Evaluator Verdict

- Selected source version: v001
- Rationale: v001 is the only mechanically retained non-compressed version in phase-003 and already scores 5 in all rubric dimensions. It safely hardens baseline-v002 with `CanonicalReplayRegister`, `StartupReplayReport`, accepted cursor behavior, replay metrics, startup scan ordering, and acceptance checks 51-54.
- Ideas to keep: v001 as the spine; rewrite selected rejected candidates only when their schema/event/metric/recovery/test implications are complete. Adopted rewrites: v003 StateEnumRegistry, v005 SSE projection binding, v007 control transaction, v009 channel config recovery posture, v012 usage projection privacy, v013 context snapshot isolation, v015 high-impact nonce table, v025 PlanRevision archive transaction, and v032 compression readiness checklist.
- Ideas to discard: raw v002 StateEnumRegistry drift, raw v004 artifact/upload replay path rows, raw v029 endpoint table claim, and any phase-003 addendum that only names a direction without complete implementation contract.
- Next-batch direction: turn the adopted hardening rules into implementation slices mapped to owner module, file paths, schema, event, metric, recovery fixture, and acceptance test before adding new feature scope.

## Composite Rules

- The compressed `requirement.md` and `design.md` are the canonical usable baseline for the next big round.
- Keep only rules that are internally consistent across requirements, design, data models, state machines, events, metrics, and tests.
- Remove or explicitly defer any candidate idea that lacks a complete schema, state machine, acceptance criterion, or recovery path.

## Evolution Explanation

- What improved: baseline-v003 keeps v001's canonical replay spine and adds a compact set of rewritten hardening contracts: StateEnumRegistry, SSE projection binding, transactional control/revision/config surfaces, usage privacy projection, context snapshot pinning, high-impact nonce unification, and a compression readiness gate.
- What was rejected: v002's raw enum registry because it drifted from the data-model unions; v004's raw replay path matrix because artifact/upload paths conflicted with the existing layout; v029's raw OpenAPI precondition addendum because it claimed a table that was not actually specified.
- What was deferred: detailed endpoint precondition tables, full replay path matrix, operator dashboards, MCP/skill registry migration, dead-letter operator workflows, client read model schemas, fallback command fixture catalog, and budget-overflow approval UI remain backlog until each has complete schema/state/event/metric/recovery/test coverage.
- Why this baseline is safer than carrying the whole candidate window: the baseline uses the only retained source as its mechanical base, rewrites only self-consistent rejected ideas, and explicitly excludes incomplete addenda so future work starts from one coherent contract rather than 33 process versions.

## Compression Quality Gate

- Requirement/design consistency checked: yes. Every adopted phase-003 concept appears in both `requirement.md` and `design.md`.
- No unresolved contradiction inherited: yes. Raw v002, v004 and v029 contradictions are excluded or rewritten.
- v1 scope boundary checked: yes. Adopted material hardens recovery, projection, state enums, nonce handling and readiness gates; it does not add provider expansion, RBAC, HA, billing, vector memory, or governance UI.
- Acceptance and recovery behavior checked: yes. Acceptance items 55-64 cover enum, SSE, control, PlanRevision, channel config, usage, context snapshot, nonce and compression readiness behavior.
- Next-round hypotheses separated from baseline commitments: yes. Deferred registry/dashboard/OpenAPI/read-model work remains in the resume packet and next hypotheses rather than baseline commitments.

## Synthesis Notes

- `requirement.md` and `design.md` are not a raw copy of v001: v001 is the retained spine, with selected phase-003 rejected candidates rewritten into compact composite sections.
- The phase-003 ordinary versions were archived under `process-artifacts/phase-003/` with `--keep-process` for audit; active process labels can restart at `v001` in phase-004.
- `StartupReplayReport` remains diagnostic-only; append-only logs remain the fact source.
- `needs_repair` is reserved for replay/schema/derived-state conflicts, while `blocked` remains a user/system-recoverable business state.
- Future compression must use the readiness checklist before promoting rejected candidate material.

## Excluded Ideas

- Raw v002: StateEnumRegistry without synchronized data-model unions.
- Raw v004: replay path rows for artifact/upload that do not match the baseline file layout.
- Raw v006, v010, v014, v020, v022, v023, v024, v027: useful themes but under-specified addenda without complete schema/event/metric/recovery/test closure.
- Raw v029: OpenAPI precondition table claim not backed by a concrete table.
- Governance UI, enterprise RBAC, external audit API, HA/multi-runtime deployment, provider expansion, billing/product pricing, vector memory, and cross-thread memory remain outside v1 scope.

## Resume Packet

- Start the next batch from `baseline-v003`.
- Treat `baseline-v003` as a baseline reset; do not score future retained versions against pre-compression scores.
- Do not include `baseline-v003` in future compression candidate windows.
- Read `phase-summaries/phase-003.md`, this compression report, and baseline-v003 `requirement.md` / `design.md` before creating the next ordinary version.
- Phase-004 first direction: convert adopted baseline rules into implementation-slice matrices, one slice at a time: replay register, state enum registry, SSE projection/read model, TaskControlChange, PlanRevisionChange, usage/context recovery, and high-impact nonce.
- Do not add new product scope until each adopted hardening slice has owner module, file path, schema, event, metric, recovery fixture, and acceptance test.
