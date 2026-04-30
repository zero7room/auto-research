# Research Log

Version: v023
Base version: v001
Status: rejected
Date: 2026-04-29T14:04:34+00:00

## Hypotheses

1. MCP servers inherit local tool risk but need registry metadata so CriticalNodePolicy can match external capabilities consistently.
2. This can be evaluated as a single phase-003 hardening slice without changing the v1 product boundary.

## Actions

- Added requirement addendum for MCP Capability Registry.
- Added design addendum with implementation notes and compression exclusion rule.

## Decisions

- Treat this as a compression candidate, not an automatic retained baseline change.

## Rejected Ideas

- Do not expand v1 scope beyond the named hardening slice.

## Cross-Route References

- Peer track is hypothesis input only; no peer text copied.

## Resume Notes

- Next iteration should continue with a different isolated hardening slice.

## Critic Verdict

- Reason: v001 is saturated at 5/5, and v023 adds no strictly higher score while introducing under-specified implementation, test, recovery, and observability details.

