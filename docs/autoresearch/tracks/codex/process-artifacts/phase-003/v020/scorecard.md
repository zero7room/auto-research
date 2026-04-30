# Scorecard

Version: v020
Base version: v001

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity | 4 | v020 adds `Phase-003 Candidate Addendum: Fixture Catalog Naming`, but its own checks say the idea still must map to a concrete schema/register entry and name event, metric, and recovery behavior. |
| Architecture consistency | 4 | v020 design adds only the naming convention and ownership metadata in `Phase-003 Candidate Design Addendum`, while the diff warns candidate material must be rewritten or excluded if schema/state/event/metric/recovery/test coverage is incomplete. |
| Implementation readiness | 4 | The design addendum says to add fixtures before implementation and bind them to acceptance checks, but does not specify the concrete catalog location, schema fields, owners, or reader behavior. |
| Testability and acceptance criteria | 4 | The base already has broad fixture coverage in requirement acceptance item 54 and design section 20.1; v020 adds naming guidance, but no new executable acceptance matrix or fixture catalog contract. |
| Risk coverage | 4 | v020 does not remove baseline risk controls, but the addendum leaves conflict handling to compression rather than defining runtime or documentation failure behavior in the version itself. |
| Recovery and observability | 4 | The candidate requirement explicitly requires event, metric, and recovery behavior when runtime state is affected, but v020 does not provide those details for the fixture catalog. |
| Scope control for v1 | 5 | The design addendum frames the change as v1 hardening rather than a new product surface, and the diff states no existing baseline rule is removed. |

## Quality Signals

- Evidence density: low for the new idea; only one requirement addendum, one design addendum, and a short semantic diff.
- Unresolved ambiguity count: 4; missing concrete schema/register mapping, event/metric names, recovery behavior, and fixture catalog ownership mechanics.
- Contradiction count: 0; the addendum is isolated and does not contradict v001.
- Acceptance-test coverage: no net improvement over v001; it references fixture naming but does not add an executable coverage matrix beyond existing canonical replay fixture requirements.
- Implementation taskability: limited; implementers would still need to invent file paths, schema fields, validation rules, and catalog ownership.
- Novelty worth adopting: modest; predictable fixture names are useful, but the candidate is not complete enough to improve a saturated 5/5 base.

Decision: rejected
Reason: Base v001 is saturated 5/5, v020 has no dimension that can score strictly higher, and the isolated fixture naming addendum is incomplete against its own schema/event/metric/recovery checks.
