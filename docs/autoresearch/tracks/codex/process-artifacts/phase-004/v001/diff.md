# Semantic Diff

Base version: baseline-v003
New version: v001

## Added

- Requirement section `8.8 Phase-004 实现切片矩阵：Replay And State Registries`.
- Design section `10.2.4 Phase-004 Implementation Slice Matrix: Replay And State Registries`.
- Acceptance item 65 requiring replay/register and StateEnumRegistry implementation slices to name owner module, canonical file, schema/generated output, event/diagnostic, metric, fixture and acceptance mapping.
- Unit/integration test bullet for `ImplementationSlice matrix`.

## Changed

- Converted baseline-v003 replay and state registry rules from compressed prose into concrete implementation slices:
  - `replay_register_loader`.
  - `event_cursor_index`.
  - `state_enum_generator`.
  - `state_machine_fixture_pack`.

## Removed

- Nothing. This round is additive and scope-conserving.

## Compatibility Notes

- Does not change product behavior or runtime state machines.
- Build/startup checks fail closed only when active replay/state domains lack required implementation-slice mappings.
