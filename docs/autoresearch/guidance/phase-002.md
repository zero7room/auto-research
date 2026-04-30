# User Guidance For Phase 002

Target baseline: baseline-v002
Applies to: codex, claude-code
Batch size: 10

## Carry Forward

- Continue from each track's latest compressed baseline, not from rejected process artifacts.
- Keep v1 scope tight: implementation-ready workflow docs are more valuable than broad governance or provider expansion.
- Treat peer-track material as hypothesis input only; rewrite any adopted idea in the current track and pass that track's critic.

## Priority Focus

- Turn remaining abstract runtime behavior into implementable specs: task, thread, executor, channel, guard, retry, repair, and notification boundaries.
- Align requirement and design naming, fields, state transitions, events, metrics, and recovery behavior for the same concept.
- Add acceptance criteria for success, failure, restart recovery, duplicate messages, concurrent confirmation, notification failure, and interrupted tool execution.
- Ensure each core file, record, event, lock, and recovery scanner has a clear test path.

## Explore But Control Scope

- Policy audit, SLA, governance, and promotion can be explored only after their schema, state machine, and recovery path are explicit.
- Rejected phase-001 ideas may be mined as hypotheses, but must be rewritten and revalidated before becoming baseline commitments.

## Do Not Do

- Do not expand into enterprise multi-tenant, multi-provider, UI-heavy governance, or broad permission systems for v1.
- Do not add concept names without fields, state transitions, events, and tests.
- Do not inherit rejected content directly into the baseline.
- Do not compare Codex and Claude Code scores against each other.

## Selection Criteria

- Prefer versions that reduce contradictions and ambiguity over versions that merely add detail.
- Prefer versions that let an engineer split work into tasks with clear dependencies, data structures, and acceptance tests.
- Use 1-5 rubric scores as a retain gate only; final compression should rely on concrete artifacts, phase quality signals, and rejected reasons.

## Compression Requirements

- `baseline-v002` must be self-contained, internally consistent, and free of known requirement/design contradictions.
- `compression.md` must explain what improved, what was rejected, what was deferred, and why the baseline is safer than carrying process versions forward.
- Any idea without complete schema, state machine, acceptance criterion, or recovery path must be deferred rather than committed to the baseline.
