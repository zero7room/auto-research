# Compression Report

Track: codex
Phase: phase-004
Compressed version: baseline-v004
Source version: v009
Date: 2026-04-30T04:32:20+00:00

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

- Selected source version: v009
- Rationale: v009 is the best mechanical source because it inherits the retained v006 spine and the v001 replay/state implementation matrix, scores all 5s, and was rejected only because v006 had already saturated the numeric retain gate. Its compression-readiness/disposition rule is directly useful for `baseline-v004` synthesis and has no mapped contradiction. v010 was not selected because its unmapped-candidate rule conflicts between requirement and design.
- Ideas to keep: v001 replay/state implementation-slice matrix; v006 usage ledger privacy and executor context snapshot pinning; v009 readiness dispositions `ready`, `rewrite_required`, `backlog`, `excluded`; the rule that rejected or incomplete candidates may inform synthesis but must not be copied verbatim.
- Ideas to rewrite before keeping: v004 TaskControlChange / PlanRevisionChange; v005 SSE/read-model projection; v007 high-impact nonce lifecycle; v008 ChannelConfig secret/read/repair; v010 candidate-map concept after removing the unmapped-candidate conflict.
- Ideas to discard or backlog: raw v002/v003 transaction wording and event aliases; raw v010 unmapped-candidate handling; governance UI, RBAC, external audit API, provider setup flows, WebSocket expansion, secret-vault product scope, HA, billing and retry feature expansion.

## Composite Rules

- The compressed `requirement.md` and `design.md` are the canonical usable baseline for the next big round.
- Keep only rules that are internally consistent across requirements, design, data models, state machines, events, metrics, and tests.
- Remove or explicitly defer any candidate idea that lacks a complete schema, state machine, acceptance criterion, or recovery path.

## Evolution Explanation

- What improved: baseline-v004 keeps v006 as the latest retained risk-coverage spine, keeps v001 replay/state implementation matrix, and adds a rewritten composite slice map for transaction repair, SSE projection, high-impact nonce, ChannelConfig redaction/repair and compression readiness.
- What was rejected: v002/v003 raw transaction paths and event aliases remain excluded; v010's raw unmapped-candidate exception is rejected because it contradicted the requirement gate; out-of-scope product expansion remains outside v1.
- What was deferred: repo-module implementation task maps, fixture directory layout, generated schema/OpenAPI/SSE artifact ordering and acceptance-test sequencing move to phase-005.
- Why this baseline is safer than carrying the whole candidate window: it uses v009 only as mechanical source, then explicitly distinguishes direct retained spine from rewrite-only candidate material. Every promoted idea now appears in both requirement and design with schema/event/metric/recovery/test support, and raw rejected text is not copied into the baseline.

## Compression Quality Gate

- Requirement/design consistency checked: yes. `requirement.md` section 8.9 and `design.md` section 10.2.5 now define the same composite slice set and copy policy.
- No unresolved contradiction inherited: yes. v010's unmapped-candidate conflict is not copied; v002/v003 aliases are excluded.
- v1 scope boundary checked: yes. Provider setup, RBAC, HA, billing, governance UI, WebSocket and secret-vault product scope are explicitly excluded.
- Acceptance and recovery behavior checked: yes. Composite slices map to acceptance 51-67 plus recovery fixtures for replay/state, transaction repair, SSE projection, usage/context, nonce and ChannelConfig.
- Next-round hypotheses separated from baseline commitments: yes. Implementation task maps and fixture ordering are in `next-hypotheses.md`, not baseline commitments.

## Synthesis Notes

- `baseline-v004` is not a raw copy of v009. It keeps v009's readiness gate, then rewrites selected rejected candidates into `baseline-v004` composite slices.
- v001 and v006 are the only direct-copy spine entries.
- v004/v005/v007/v008/v009/v010 are used only as synthesis evidence. Their raw process wording is not authoritative.
- Process versions for phase-004 are archived under `process-artifacts/phase-004/` because compression used `--keep-process` for auditability during synthesis.

## Excluded Ideas

- Raw v002/v003 transaction wording and event aliases.
- Raw v010 unmapped-candidate exception.
- Governance UI, RBAC, external audit API, provider setup flows, WebSocket expansion, secret-vault product scope, HA, billing and retry feature expansion.
- Any future candidate missing owner module, schema/data model, event/diagnostic, metric, recovery fixture, acceptance mapping or v1 scope boundary.

## Resume Packet

- Start the next batch from `baseline-v004`.
- Treat `baseline-v004` as a baseline reset; do not score future retained versions against pre-compression scores.
- Do not include `baseline-v004` in future compression candidate windows.
- Read `phase-summaries/phase-004.md`, this compression report, and baseline-v004 `requirement.md` / `design.md` before creating the next ordinary version.
- Phase-005 recommended direction: convert each `BaselineV004CompositeSlice` into repo-module task maps, fixture directory names, generated schema/OpenAPI/SSE artifacts and acceptance-test execution order.
- Keep phase-005 conservative unless user guidance says otherwise.
