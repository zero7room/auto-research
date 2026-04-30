# Semantic Diff

Base version: v001
New version: v005

## Added

- `SseProjectionEnvelope` and `AcceptedCursor` schema.
- Thread/task/plan/custom/diagnostic payload schema names and reducer rules.
- Requirement-level SSE/read-model projection matrix.
- Acceptance item 66.

## Changed

- Strengthened Client Projection Contract from traceability prose into concrete payload and cursor rules.
- Clarified section 16 so client cursors use accepted event ids, not raw file offsets.

## Removed

- Nothing.

## Compatibility Notes

- SSE remains the v1 client stream; WebSocket stays v2.
- Diagnostic events remain visible to debug/operator surfaces but do not alter normal client state.
