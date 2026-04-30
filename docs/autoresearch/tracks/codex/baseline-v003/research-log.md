# Research Log

Version: baseline-v003
Base version: v001
Status: baseline
Date: 2026-04-29T14:35:28+00:00

## Hypotheses

1. v001 is the safest compression source because it is the only mechanically retained phase-003 version.
2. Selected rejected candidates can be rewritten into baseline-v003 only when they are internally consistent across requirement/design/schema/event/metric/recovery/test surfaces.

## Actions

- Ran Evaluator and selected v001 as source.
- Rewrote selected phase-003 material into baseline-v003 requirement/design composite sections.
- Filled compression report with kept, excluded and deferred ideas.

## Decisions

- Keep `CanonicalReplayRegister` as the baseline spine.
- Adopt rewritten StateEnumRegistry, SSE projection contract, transactional control/revision/config posture, usage/context snapshot rules, high-impact nonce table and compression readiness checklist.
- Exclude raw v002, v004 and v029 contradictions.

## Rejected Ideas

- Raw candidate addenda without full schema/event/metric/recovery/test coverage remain backlog.

## Cross-Route References

- Peer conservative compression strategy reinforced using the only mechanically safe source and mining rejected versions only through rewrite.

## Resume Notes

- Phase-004 starts from baseline-v003 and should convert adopted hardening rules into implementation slices.
