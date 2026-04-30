# Research Log

Version: v008
Base version: v006
Status: rejected
Date: 2026-04-30T04:03:38+00:00

## Hypotheses

1. `ChannelConfigChange` is still a baseline-v003 hardening rule without enough implementation ownership: secret rotation needs owner module, canonical files, schema, events, metrics, recovery fixtures and acceptance mapping.
2. A redacted read API contract is safer than only saying "Secret 不回显"; it must define the response shape and diagnostic behavior for attempted secret exposure.
3. Replay repair must distinguish prepared-without-active, active-without-committed, committed-without-event and stale-event cases without copying secret material into append-only logs.

## Actions

- Added a `ChannelConfigChange` implementation slice to requirements with Secret rotation, Redacted read API and Replay repair rows.
- Expanded `ChannelConfigChange`, `ChannelConfigView` and `ChannelConfigRepair` in design.
- Added channel config transaction rules that keep secret values only in active config storage while events, committed logs and read models carry only fingerprint/version/redaction metadata.
- Added channel config events, metrics and tests for prepared/committed/failed, redacted reads and repair outcomes.

## Decisions

- Keep channel config work within v1 hardening: provider expansion, OAuth setup UI and enterprise admin workflows remain outside this iteration.
- Treat `channel_config_secret_redacted` as a diagnostic/security event; it proves the read layer blocked a contract violation and must not include the rejected secret value.
- Use the same fail-closed posture as PolicyChangeLog for ambiguous repair: if active write cannot be proven, mark the change failed rather than reconstructing history from derived state.

## Rejected Ideas

- Did not add provider-specific config schemas for Slack/Feishu/WeCom; the implementation slice only defines the shared transaction and redaction contract.
- Did not add a rotation scheduler or secret vault product scope; active storage is referenced as the canonical secret holder, but vault integration remains an implementation detail.
- Did not promote this version as retained locally; v006 already has all seven rubric dimensions at 5, so Critic must reject if no numeric improvement is possible.

## Cross-Route References

- Peer `claude-code` latest retained remains v001 in phase-004 and also faces full-score saturation. It is useful as a signal to keep rejected candidates as compression material, not as text to copy.
- No peer route wording was adopted directly.

## Resume Notes

- If rejected, keep the ChannelConfigChange slice as compression material only after checking that requirement/design/event/metric/test wording remains internally consistent.
- Next useful compression-prep work is a baseline candidate map that says which rejected slices can be safely rewritten into `baseline-v004` and which must stay backlog.

## Critic Verdict

- Decision: rejected after verification gate correction.
- Critic initially marked the version retained, but `prepare_iteration.py verify` rejected the retain decision because v006 already had all rubric dimensions at 5 and v008 had no strict numeric improvement.
- Keep the ChannelConfigChange work as compression material: it has useful owner/schema/event/metric/recovery/test closure, but it is not a retained source for the next ordinary iteration.
