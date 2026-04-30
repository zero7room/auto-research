# Autoresearch Documentation Loop Reference

## Version Directory Contract

Each route has its own version sequence:

```text
docs/autoresearch/tracks/codex/vNNN/
docs/autoresearch/tracks/claude-code/vNNN/
docs/autoresearch/tracks/codex/baseline-vNNN/
docs/autoresearch/guidance/phase-NNN.md
```

Each version directory is immutable once the next version starts. Write all iteration artifacts into the new version only.

Required files:

- `requirement.md`: complete product requirements for that version.
- `design.md`: complete architecture/design for that version.
- `research-log.md`: hypotheses, actions taken, decisions, rejected ideas.
- `diff.md`: concise semantic diff from the previous version.
- `scorecard.md`: rubric scores and pass/fail judgment, written only by the critic sub-agent after the editor finishes the version. Draft editor output may omit this file until the critic returns.
- `next-hypotheses.md`: backlog for the next iteration.
- `cross-route-reference.md`: peer-route reference snapshot and adoption notes.
- `compression.md`: required only for `baseline-vNNN/`; contains the Evaluator verdict, selected source, synthesis notes, and next-batch reset packet.

Do not read from or write to version directories directly under `docs/autoresearch/`. New iterations must use `tracks/<track>/vNNN/`.

Each track also owns `tracks/<track>/phase-summaries/phase-NNN.md`. Write one phase summary and one `baseline-vNNN/` baseline after each completed batch. The default batch size is 10 ordinary iteration rounds only when the launch prompt does not specify another number.

User guidance is optional and shared read-only by both tracks. If `docs/autoresearch/guidance/phase-NNN.md` exists, read it for the batch that targets `baseline-vNNN`. If absent, do not block; continue from the latest phase summary's `Direction For Next Batch` and the latest compressed baseline's `Resume Packet`.

## User Guidance Template

```markdown
# User Guidance For Phase NNN

Target baseline: baseline-vNNN
Applies to: codex, claude-code
Batch size: 10

## Carry Forward

- ...

## Priority Focus

- ...

## Explore But Control Scope

- ...

## Do Not Do

- ...

## Selection Criteria

- ...

## Compression Requirements

- ...
```

## Research Log Template

```markdown
# Research Log

Version:
Base version:
Status: retained | rejected
Date:

## Hypotheses

1. ...

## Actions

- ...

## Decisions

- ...

## Rejected Ideas

- ...

## Resume Notes

- ...
```

## Scorecard Template

```markdown
# Scorecard

Version:
Base version:

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity | 1-5 | ... |
| Architecture consistency | 1-5 | ... |
| Implementation readiness | 1-5 | ... |
| Testability and acceptance criteria | 1-5 | ... |
| Risk coverage | 1-5 | ... |
| Recovery and observability | 1-5 | ... |
| Scope control for v1 | 1-5 | ... |

## Quality Signals

- Evidence density:
- Unresolved ambiguity count:
- Contradiction count:
- Acceptance-test coverage:
- Implementation taskability:
- Novelty worth adopting:

Decision: retained | rejected
Reason:
```

## Diff Template

```markdown
# Semantic Diff

Base version:
New version:

## Added

- ...

## Changed

- ...

## Removed

- ...

## Compatibility Notes

- ...
```

## Cross-Route Reference Template

```markdown
# Cross-Route Reference

Track:
Base version:
Peer track:
Peer latest retained:
Peer floor retained:

## Strategy

- Own-track latest retained is the only base for copying and scoring.
- Peer-track docs are hypothesis input only.
- Scores are compared only within the same track.

## Adopted From Peer

- ...

## Deferred Or Rejected From Peer

- ...
```

## Phase Summary Template

```markdown
# Phase Summary

Track:
Phase:
Batch size:
Covered versions:
Latest retained:
Date:

## Batch Direction

- ...

## Version Outcomes

| Version | Decision | Scores |
| --- | --- | --- |
| v001 | retained/rejected | Req=... |

## Quality Signals

- Evidence density:
- Unresolved ambiguity count:
- Contradiction count:
- Acceptance-test coverage:
- Implementation taskability:
- Novelty worth adopting:

## Retained Decisions

- ...

## Rejected Or Deferred Ideas

- ...

## Cross-Route Signals

- ...

## Direction For Next Batch

- ...

## Context Reset Packet

- Start the next batch from this track's latest retained version only.
- Read this phase summary, the latest retained docs, latest retained next hypotheses, and the new cross-route reference.
- Do not rely on prior chat context.
```

## Compression Report Template

```markdown
# Compression Report

Track:
Phase:
Compressed version:
Source version:
Date:

## Candidate Window

- v001

## Evaluator Verdict

- Selected source version:
- Rationale:

## Composite Rules

- The compressed docs are the canonical usable baseline for the next big round.
- All inherited rules are consistent across requirement, design, data model, state machine, events, metrics, and tests.
- Any candidate idea without complete schema/state/test/recovery support is excluded or deferred.

## Evolution Explanation

- What improved:
- What was rejected:
- What was deferred:
- Why this baseline is safer than carrying the full candidate window:

## Compression Quality Gate

- Requirement/design consistency checked:
- No unresolved contradiction inherited:
- v1 scope boundary checked:
- Acceptance and recovery behavior checked:
- Next-round hypotheses separated from baseline commitments:

## Synthesis Notes

- ...

## Excluded Ideas

- ...

## Resume Packet

- Start the next batch from this compressed version.
- Treat this version as a baseline reset.
- Do not include this compressed version in future compression candidate windows.
```

## Iteration Heuristics

Prefer improvements that make future implementation less ambiguous:

- Convert prose rules into state machines, data models, APIs, file layouts, events, and acceptance criteria.
- Resolve conflicts between requirement and design docs.
- Mark v1/v2 boundaries explicitly.
- Add failure and recovery behavior before adding new product scope.
- Strengthen security and approval boundaries without weakening the requested autonomy.
- Keep one iteration focused. A version should have a clear thesis.

## Batch And Context Protocol

Run one batch per invocation. Default to 10 ordinary iteration rounds when the launch prompt does not specify a count. If the user asks for a different count, pass that number as `--batch-size <N>` to all `prepare_iteration.py` commands in that invocation. `--batch-size` counts ordinary editor/critic rounds only; compressed baselines do not count as rounds.

At the end of a batch:

- run `scripts/prepare_iteration.py phase-summary --track <track> --batch-size <N>`;
- fill in the phase summary with the actual batch direction, retained decisions, rejected/deferred ideas, peer signals, and next-batch direction;
- dispatch the Evaluator sub-agent to choose the best non-compressed source version and synthesis direction;
- run `scripts/prepare_iteration.py compress --track <track> --source-version <winner> --batch-size <N>`;
- fill `baseline-vNNN/compression.md` from the Evaluator verdict;
- stop and report the summary plus compressed baseline to the user for guidance.

Each new version must start from file context, not accumulated chat memory. Read the latest retained docs, latest phase summary, optional `docs/autoresearch/guidance/phase-NNN.md` for the current batch if present, latest retained `next-hypotheses.md`, and the generated `cross-route-reference.md`. If a decision matters, write it into the version artifacts or phase summary.

## Compression Protocol

Compression prevents a long run from carrying N full iteration rounds of context into the next big round. It triggers at the end of the current batch, after all ordinary versions in the batch have critic decisions and the phase summary exists.

Rules:

- Candidate windows contain ordinary iteration directories from the completed round window only. Exclude `initial-v000` unless the Evaluator explicitly selects it as a conservative fallback in phase-001. Always exclude `baseline-vNNN`.
- The compressed version is named by phase number, for example `baseline-v001` after phase-001. Ordinary `vNNN` labels are phase-local process labels; every new batch restarts at `v001` after the previous batch's process directories are removed or archived.
- Intermediate ordinary version directories are process artifacts after compression. By default `compress` removes the just-closed batch's process directories; pass `--keep-process` only when a short-term audit need requires preserving them. With `--keep-process`, the script moves them under `tracks/<track>/process-artifacts/phase-NNN/` so active process labels can restart at `v001`. The next big round always starts from the compressed baseline.
- The compressed baseline must be a usable composite document pair: complete `requirement.md`, complete `design.md`, no known requirement/design contradiction, no unresolved schema/state/test/recovery gap inherited as a baseline commitment.
- `compression.md` must explain the evolution from the batch window into the compressed baseline.
- `baseline-vNNN/scorecard.md` uses `Decision: baseline`; scores reset after compression.
- The next ordinary version copies from `baseline-vNNN`.
- Compressed versions do not count toward the next batch size because they are baseline resets, not ordinary rounds.
- A compressed version cannot be compressed again and cannot be selected by the Evaluator as a source.

### Evaluator Prompt Template

```text
You are an independent autoresearch batch evaluator. You have no chat history with the editor.

Read:
- {ABS}/docs/autoresearch/tracks/{TRACK}/phase-summaries/{PHASE}.md
- all ordinary candidate directories in this phase window: {CANDIDATE_DIRS}
- the previous compressed baseline if present: {PREVIOUS_COMPRESSED}

Do NOT edit files.
Do NOT select any baseline-vNNN directory as the source.

Choose the best non-compressed source version for the compressed baseline. Prefer valid retained
versions. You may mine rejected versions for ideas, but do not select an invalid retained/rejected
version as safe unless you explicitly explain what must be removed during synthesis.

Output exactly:
1. selected source version
2. rationale
3. ideas to keep
4. ideas to discard
5. next-batch direction
```

## Promotion Policy

Do not promote a generated version back to project-root `requirement.md` or `design.md` unless the user explicitly requests promotion. Promotion means copying the selected `tracks/<track>/vNNN/requirement.md` and `tracks/<track>/vNNN/design.md` over the root docs and noting the promoted version in `tracks/<track>/index.md` or a track-local `promotion-log.md`. Do not create a shared global promotion index.

## Cross-Route Reference Protocol

Codex and Claude Code iterate independently and may run at different speeds. Treat the peer route as a research source, not as a base branch.

Rules:

- Copy forward only from the current route's latest retained version.
- Select the critic base only from the current route's latest retained version.
- Read peer floor retained for comparable context: the peer retained version with phase/timeline order less than or equal to the current route's base version. Ordinary `vNNN` labels reset every phase, so never compare only the bare label.
- Read peer latest retained for newer ideas if the peer is ahead.
- Never compare scores across routes. `codex/phase-002/v007` and `claude-code/phase-002/v003` may have different baselines and critic distributions.
- Any idea borrowed from the peer must be rewritten into the current route and pass the current route's critic.
- Adopted ideas MUST be paraphrased in this track's voice. Verbatim copying of peer wording is forbidden — if both tracks read identically on the borrowed passage, the dual-track value is gone and the iteration should be rejected.
- Record adopted and deferred peer ideas in `cross-route-reference.md` and summarize them in `research-log.md`.

## Critic Sub-Agent Protocol

The critic exists to break the editor's self-evaluation loop. It must be dispatched in a fresh context with no shared chat history, no inherited reasoning, and no view of the editor's research log for the version under review.

### Critic Inputs

The editor passes the critic exactly:

- The absolute path to the new version directory `vNNN/`.
- The absolute path to the previous retained version directory in the same track.
- The scoring rubric (the Scorecard Template above).
- The retain rule: at least one rubric dimension must improve and no critical dimension may drop more than one point.
- A reminder that ambiguity defaults to `Decision: rejected`.

The editor MUST NOT pass:

- The current iteration's `research-log.md` or any drafted reasoning.
- Peer-route interpretation notes or `cross-route-reference.md`.
- The hypotheses list, conversation excerpts, or chat-mode framing.
- Any pre-filled scores or "expected" verdicts.

### Critic Permitted Reads

- `tracks/<track>/vNNN/requirement.md`
- `tracks/<track>/vNNN/design.md`
- `tracks/<track>/vNNN/diff.md`
- `tracks/<track>/v(prev)/requirement.md`
- `tracks/<track>/v(prev)/design.md`
- `tracks/<track>/v(prev)/next-hypotheses.md` (only as evidence of what was promised)

The critic MUST NOT read `vNNN/research-log.md`, `vNNN/next-hypotheses.md`, `vNNN/cross-route-reference.md`, or peer-track files.

### Critic Output

The critic writes `vNNN/scorecard.md` only. The file must follow the Scorecard Template, fill every rubric row with a numeric 1-5 score and a one-line justification anchored in concrete file evidence (cite section or bullet), and end with a final `Decision: retained` or `Decision: rejected` plus a `Reason:` line. The critic does not write to any other file.

### Score Anchors

Use these anchors so scores are comparable across iterations and across critic dispatches:

| Score | Meaning |
| ---: | --- |
| 1 | Missing or contradictory; cannot act on it. |
| 2 | Partial; major gaps or unresolved conflicts. |
| 3 | Complete in prose but ambiguous for implementation. |
| 4 | Implementable with minor judgment calls; clear acceptance criteria. |
| 5 | Implementable as written; explicit schemas, state machines, and tests. |

A version `v(N)` may be retained only if, within the same track, at least one dimension has a strictly higher score than the previous retained version AND no dimension dropped by more than one point AND no dimension fell below 3.

Scores are a retain gate, not a long-run ranking system. Once retained versions cluster at 4/5, select direction from Quality Signals and concrete artifact review: more cited evidence, fewer unresolved ambiguities, fewer contradictions, stronger acceptance coverage, clearer implementation taskability, and useful novelty are better tie-breakers than another identical score total. Quality Signals may be unbounded counts or concise evidence lists, but they do not override the retain rule.

### Critic Prompt Template

When dispatching the critic sub-agent, use a prompt of this shape (substitute concrete absolute paths):

```text
You are an independent documentation critic. You have no chat history with the editor.

Read these files only:
- {ABS}/docs/autoresearch/tracks/{TRACK}/{NEW}/requirement.md
- {ABS}/docs/autoresearch/tracks/{TRACK}/{NEW}/design.md
- {ABS}/docs/autoresearch/tracks/{TRACK}/{NEW}/diff.md
- {ABS}/docs/autoresearch/tracks/{TRACK}/{PREV}/requirement.md
- {ABS}/docs/autoresearch/tracks/{TRACK}/{PREV}/design.md
- {ABS}/docs/autoresearch/tracks/{TRACK}/{PREV}/next-hypotheses.md

Do NOT read:
- {ABS}/docs/autoresearch/tracks/{TRACK}/{NEW}/research-log.md
- {ABS}/docs/autoresearch/tracks/{TRACK}/{NEW}/next-hypotheses.md
- {ABS}/docs/autoresearch/tracks/{TRACK}/{NEW}/cross-route-reference.md
- any file under the peer track
- any chat history or editor notes

Score the new version against the previous one using the rubric and anchors in
{SKILL_DIR}/references/doc-loop.md (Critic Sub-Agent Protocol).

Retain rule:
- at least one rubric dimension must strictly improve, AND
- no dimension may drop more than one point, AND
- no dimension may fall below 3.

If anything is ambiguous, set Decision: rejected.

Write the scorecard to:
{ABS}/docs/autoresearch/tracks/{TRACK}/{NEW}/scorecard.md

Use the Scorecard Template. Each row needs a numeric score and a one-line justification
that cites a specific section or bullet from the new files. Fill Quality Signals with concise
counts or bullets when they help distinguish saturated 4/5 outputs. End with:
Decision: retained | rejected
Reason: <one short sentence>

Output nothing else. Do not edit any other file.
```

### Editor Response To Verdict

After the critic returns:

- Run `scripts/prepare_iteration.py index --track <track>` so the track-local `index.md` and `state.json` reflect the critic decision before the next iteration or any pause.
- `retained`: continue the loop with the next iteration.
- `rejected`: leave `vNNN/` and its `scorecard.md` untouched. Append a "Critic Verdict" block to `vNNN/research-log.md` quoting the critic's `Reason:` line, then immediately begin `v(N+1)`.

The editor never re-dispatches the critic for the same version, never edits the critic's scorecard, and never writes a competing scorecard elsewhere.
