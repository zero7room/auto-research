# Compression Report

Track: codex
Phase: phase-002
Compressed version: baseline-v002
Source version: v015
Date: 2026-04-29T12:25:35+00:00

## Candidate Window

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
- v034
- v035
- v036
- v037
- v038
- v039
- v040

## Evaluator Verdict

- Selected source version: v015
- Rationale: v015 is the latest retained ordinary candidate and the safest mechanical source. It has all seven rubric dimensions at 5 and cleanly combines v013's skill matcher with the PolicyChangeLog transaction, `lastChangeId`, `repairState`, and recovery matrix. Later candidates are useful but rejected, mostly because v015 saturated the 1-5 retain gate.
- Ideas to keep: v015 as the spine; mine only self-consistent later material from v023, v029, v030, v033, v034, v035, v038, v039, and v040.
- Ideas to discard: v011/v012 skill matcher contradictions, v014 ambiguous PolicyChangeLog recovery, v027 startup SLA conflict, v028 incomplete epoch/token stale-write rule, v032 subagent path/event split, v036/v037 incomplete result-acceptance schema, plus governance UI, RBAC, external audit API, HA, vector memory, billing/product pricing, and provider expansion.

## Composite Rules

- The compressed `requirement.md` and `design.md` are the canonical usable baseline for the next big round.
- Keep only rules that are internally consistent across requirements, design, data models, state machines, events, metrics, and tests.
- Remove or explicitly defer any candidate idea that lacks a complete schema, state machine, acceptance criterion, or recovery path.
- v015 remains the baseline spine: `NodeMatcher.kind="skill"` plus PolicyChangeLog prepared → active_written → committed transaction.
- The compressed baseline adopts only rejected-candidate ideas that were self-contained and later corrected: ChannelJob reliability, EventEnvelope/SSE accepted cursor, ChannelConfig/secret transaction, subagent result archival, ToolAuthorizationDecision, UploadRecord quarantine, result acceptance, ContextCompaction, and UsageLedger.
- Any inherited concept must appear in both requirement and design as schema/data model, file layout or state path, event, metric, recovery behavior, and test/acceptance coverage.

## Evolution Explanation

- What improved: phase-002 converted the v015 policy baseline into a broader implementation baseline with concrete channel job recovery, stale-event rejection, channel secret transactions, subagent result storage, tool authorization audit, upload validation, result acceptance, context compaction, and usage ledger budget gates.
- What was rejected: versions with known contradictions were not inherited directly. v027 conflicted with the original kill -9 60s recovery criterion; v028 left epoch/token comparison incomplete; v032 split subagent result path/event semantics; v036/v037 missed complete result-acceptance schema integration.
- What was deferred: governance UI, enterprise RBAC, external audit API, HA/multi-runtime runbook, vector memory, provider expansion, billing/product pricing, and provider price synchronization remain outside v1.
- Why this baseline is safer than carrying the full candidate window: it keeps the mechanically retained v015 spine, rewrites only self-contained rejected candidates into one consistent contract, and documents excluded ideas explicitly so later batches do not accidentally inherit contradictions.

## Compression Quality Gate

- Requirement/design consistency checked: yes. Result acceptance, context compaction, usage ledger, channel job recovery, upload quarantine, subagent results, tool auth, and event envelope now have matching requirement/design anchors.
- No unresolved contradiction inherited: yes. v027, v028, v032, v036, and v037 are excluded except where superseded by corrected v029, v033, and v038 semantics.
- v1 scope boundary checked: yes. No governance UI, RBAC, multi-provider expansion, HA runbook, vector memory, or billing product is included.
- Acceptance and recovery behavior checked: yes. Acceptance criteria 39-50 and design tests cover adopted candidate families; startup scan and repair rules include usage ledger, channel job/config, context compaction, TaskList, PolicyChangeLog, and stale events.
- Next-round hypotheses separated from baseline commitments: yes. Phase-003 starts with a consistency pressure pass rather than another broad feature batch.

## Synthesis Notes

- `requirement.md` and `design.md` are not raw copies of v015; they are a composite baseline using v015 as the retained spine and selected corrected candidate material.
- The process version directories were kept with `--keep-process` for short-term audit while synthesizing this baseline.
- Event semantics are now centered on append-only raw records plus accepted projection: stale raw events remain auditable but do not become client state.
- `completed` task semantics are tightened: Executor completion enters `awaiting_result_acceptance`; owner acceptance is the only path to terminal `completed`.
- Usage/budget behavior is intentionally audit-only and guard-only; it does not introduce billing accounts or pricing product scope.

## Excluded Ideas

- v011/v012: early skill matcher drafts, superseded by retained v013 and v015.
- v014: ambiguous PolicyChangeLog recovery, superseded by retained v015.
- v016-v022: useful narrow ideas but not independently selected for baseline; channel reliability is represented by corrected v023.
- v024-v026: control signal and artifact publish transactions remain candidates for later, not baseline-v002 commitments.
- v027: startup SLA conflict with original kill -9 recovery wording.
- v028: raw runtime registry epoch/token gap, superseded only by the accepted-event projection rule in v029.
- v031: MCP loading remains future hardening, not compressed into v002.
- v032: subagent result path/event ambiguity, superseded by v033.
- v036/v037: incomplete result acceptance, superseded by v038.
- Governance UI, RBAC, external audit API, HA/multi-runtime runbook, vector memory, provider expansion, billing/product pricing, and provider price sync are out of v1 scope.

## Resume Packet

- Start the next batch from `baseline-v002`.
- Treat `baseline-v002` as a baseline reset; do not score future retained versions against pre-compression scores.
- Do not include `baseline-v002` in future compression candidate windows.
- Read `phase-summaries/phase-002.md`, this `compression.md`, and the compressed `requirement.md` / `design.md` before creating the next ordinary version.
- Phase-003 first direction: run a consistency pressure pass over event union, Task/Thread states, startup scan ordering, metrics, acceptance numbering, and recovery rules.
- Phase-003 should choose one theme at a time; do not simultaneously expand result acceptance, context compaction, and usage ledger.
