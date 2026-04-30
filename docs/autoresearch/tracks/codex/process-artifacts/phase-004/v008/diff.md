# Semantic Diff

Base version: v006
New version: v008

## Added

- Added a `ChannelConfigChange` implementation slice with owner modules, canonical files, schema, event/diagnostic, metrics, recovery fixtures and acceptance references.
- Added `ChannelConfigView` as the only HTTP read model for channel config and `ChannelConfigRepair` as the replay repair record.
- Added events `channel_config_prepared`, `channel_config_failed`, `channel_config_secret_redacted` and repair/read-block metrics.

## Changed

- Expanded `ChannelConfigChange` from a named hardening rule into a prepared -> active_written -> committed transaction with `secretVersion`, `secretFingerprint`, timestamps and failure reason.
- Changed `channel_config_change_total` to label by provider, op and outcome instead of publish state.
- Strengthened tests to cover active secretVersion missing committed log, committed log missing event and read API attempted secret echo.

## Removed

- No product scope was removed.

## Compatibility Notes

- This remains compatible with baseline-v003 and v006 because secret material was never required in committed logs or events; the new text narrows the allowed read/event surfaces.
- Existing provider config implementations must migrate read responses to `ChannelConfigView`; any API that returns raw secret fields is now explicitly non-compliant.
