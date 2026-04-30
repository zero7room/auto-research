---
name: autoresearch-docs
description: Use when the user asks to auto research, continuously iterate, version, upgrade, or maintain project requirements and design documents, especially requirement.md, design.md, PRD, architecture, roadmap, planning docs, or autonomous documentation loops without human confirmation.
---

# Autoresearch Docs

## Purpose

Run an autonomous documentation research loop for project requirements and design documents. Treat the docs as the experiment target, the next version as the patch, and the scorecard as the metric.

Default behavior: run one batch per invocation, then stop with a phase summary and compressed baseline for user review. The default batch size is 10 ordinary iteration rounds. If the launch prompt specifies a different number of rounds, use that as `--batch-size`. Do not ask mid-loop questions or request approval between versions.

## Project Layout

Use this layout unless the user overrides it:

```text
docs/autoresearch/
  guidance/
    phase-002.md
    phase-003.md
  tracks/
    codex/
      index.md
      state.json
      phase-summaries/
      initial-v000/
      baseline-v001/
      v001/                # current batch process version; restarts every phase
      ...
      process-artifacts/
        phase-001/
    claude-code/
      index.md
      state.json
      phase-summaries/
      initial-v000/
      baseline-v001/
      v001/                # current batch process version; restarts every phase
      ...
      process-artifacts/
        phase-001/
```

Source docs default to project-root `requirement.md` and `design.md`, or an explicitly supplied source directory. Every version directory must contain complete `requirement.md` and `design.md` files, not only deltas.

Each track owns its own phase-local process version sequence and state file:

- Codex writes only `docs/autoresearch/tracks/codex/vNNN/`.
- Claude Code writes only `docs/autoresearch/tracks/claude-code/vNNN/`.
- There is no global `docs/autoresearch/index.md` or `docs/autoresearch/state.json`; those would create write contention between the two routes.

## Loop

Each iteration has two routine roles in two different contexts:

- **Editor** — the agent running this loop. Edits docs and proposes improvements.
- **Critic** — a sub-agent dispatched in a fresh context. Scores the iteration without seeing the editor's reasoning.

At each batch boundary there is a third role:

- **Evaluator** — a fresh-context sub-agent that compares the completed batch and selects or synthesizes the best non-compressed version into a compressed baseline.

Each iteration follows this cycle:

1. Determine the current track from the running agent: Codex -> `codex`; Claude Code -> `claude-code`.
2. Determine batch size from the launch prompt. If no number is specified, use 10. `--batch-size <N>` means N ordinary iteration rounds, not N filesystem version directories. Pass it to `init-pair`, `next`, `index`, `verify`, `status`, `phase-summary`, and `compress`.
3. If either track has no baseline, run `scripts/prepare_iteration.py init-pair --batch-size <N>` once to create both `initial-v000` baselines from the same source. Regular `init --track <track>` is track-local and does not create the peer route.
4. Start each version with a file-based context reset: read only the track's latest retained version, latest phase summary if present, its `next-hypotheses.md`, and the generated `cross-route-reference.md`. Do not rely on prior chat context for product/design facts.
5. Read optional user guidance for the current batch from `docs/autoresearch/guidance/phase-NNN.md`, where N is the track's `currentBatch` / target baseline number. If the file is absent, do not stop; fall back to the latest phase summary's `Direction For Next Batch` and the latest compressed baseline's `Resume Packet`.
6. Read peer-track references as hypothesis input only. Prefer peer floor retained for like-for-like comparison, and scan peer latest retained for newer ideas if it is ahead.
7. Identify 3-7 improvement hypotheses from gaps, contradictions, missing acceptance criteria, unclear state machines, weak data models, implementation risk, missing tests, optional guidance, or peer-route ideas worth adapting. Drop hypotheses already retired in earlier rounds.
8. Run `scripts/prepare_iteration.py next --track <track> --batch-size <N>` to create the next version from this track's latest retained docs. If it reports a phase summary is due, run `phase-summary`, report the batch summary, and stop for user suggestions.
9. Edit only the new `tracks/<track>/vNNN/` directory for that iteration.
10. Improve `requirement.md` and `design.md` as complete documents.
11. Write `research-log.md`, `diff.md`, `next-hypotheses.md`, and `cross-route-reference.md`. Do NOT write `scorecard.md` yourself.
12. Dispatch the critic sub-agent (see "Critic Sub-Agent" below). Wait for it to write `vNNN/scorecard.md`.
13. Run `scripts/prepare_iteration.py index --track <track> --batch-size <N>` to refresh both `tracks/<track>/index.md` and `tracks/<track>/state.json`.
14. Read the critic's verdict from `scorecard.md`. If `Decision: retained`, keep the iteration. If `Decision: rejected`, leave the version directory in place, append the critic's reasons to `research-log.md` under "Critic Verdict"; the next iteration still starts from the latest retained version in the same track.
15. Continue until this invocation's batch reaches N ordinary rounds or a stop condition occurs. The compression trigger is the end of the current batch: every ordinary version in the batch has a critic decision, `phase-summary` has been written, and `compressionDue` is present. Then dispatch the Evaluator sub-agent, run `compress --source-version <winner>`, complete the compressed version's `compression.md`, verify it, then stop and present the phase summary plus compression result to the user.

## Batch Protocol

- Default batch size is 10 ordinary iteration rounds per invocation.
- If the user specifies a number of rounds in the launch prompt, that number overrides the default for this invocation.
- Every completed batch must have `tracks/<track>/phase-summaries/phase-NNN.md`.
- Every completed batch must also have one compressed baseline `baseline-vNNN/` before the next batch can start.
- `baseline-vNNN/` is a baseline directory, not an iteration round. It does not count toward the next batch's N rounds.
- Baseline labels use the phase number (`phase-001` -> `baseline-v001`). Ordinary `vNNN/` labels are phase-local process labels: each new batch restarts at `v001`. After a 10-round `v001-v010` batch compresses to `baseline-v001`, the next batch starts at `v001` again after the old process directories are removed or archived.
- A phase summary is a planned pause, not a runaway stop. It exists so the user can give direction and so the next invocation can start from files instead of accumulated chat context.
- Do not start the next batch while `state.json` or `verify` reports `phaseSummaryDue`.
- Do not start the next batch while `state.json` or `verify` reports `compressionDue`.
- Optional user guidance lives in `docs/autoresearch/guidance/phase-NNN.md`. It is indexed by target phase / target compressed baseline, so `phase-002.md` guides the batch that will produce `baseline-v002`. Missing guidance is allowed and must not block execution.

## Compression Protocol

After each batch of N ordinary iteration rounds, run an Evaluator sub-agent to choose the strongest baseline for the next big round. The compressed version is named `baseline-vNNN`, where N is the phase number.

Rules:

- Compression triggers only at the current batch boundary, after all N ordinary rounds have critic decisions and the phase summary exists.
- Intermediate `vNNN/` directories are process artifacts. By default `compress` deletes the closing batch's process versions after writing the synthesized baseline — the baseline already carries the consolidated state, and the audit trail lives in `phase-summary.md` plus the new baseline's `compression.md`. Pass `--keep-process` only when a short-term audit need requires preserving the intermediate directories; the script archives them under `process-artifacts/phase-NNN/` so the next batch can restart at `v001` without path conflicts.
- The compressed version is the canonical usable baseline for the next big round. It must be self-contained, internally consistent, and free of known unresolved contradictions.
- The compressed baseline must include an evolution explanation: what improved, what was rejected, what was deferred, and why this baseline is safer than carrying all process versions forward.
- Compressed versions are baselines: their `scorecard.md` must end with `Decision: baseline`.
- Compressed versions are latest-retained candidates for future `next` copying.
- Compressed versions do not count toward the next batch's N ordinary iteration rounds.
- Compressed versions must not be used as compression sources and must not appear in future compression candidate windows.
- The Evaluator may choose any non-compressed version in the track, including rejected versions if it can salvage and rewrite useful content, but it must explain why the selected source is safe and what must be excluded or rewritten.
- If all batch versions are worse than the prior compressed baseline, the Evaluator must not select that compressed baseline as `--source-version`. It may select the least harmful current ordinary candidate as the mechanical source and direct the Editor to synthesize a conservative no-op baseline from the latest retained docs.
- The Editor runs `scripts/prepare_iteration.py compress --track <track> --source-version <winner> --batch-size <N>` after the Evaluator returns. The command creates the compressed directory and baseline scorecard; the Editor then ensures `requirement.md` and `design.md` represent the final composite baseline, fills `compression.md` with the Evaluator verdict, composite rules, evolution explanation, quality gate, and synthesis notes, then runs `verify`.

## Context Reset Rule

Treat every version as if the chat context may be discarded before editing. Reconstruct the working context from files:

- latest retained `requirement.md` and `design.md` in this track;
- latest phase summary for this track, if present;
- latest compressed baseline `compression.md`, if the latest retained version is compressed;
- optional `docs/autoresearch/guidance/phase-NNN.md` for the current batch, if present;
- latest retained `next-hypotheses.md`;
- generated `cross-route-reference.md`;
- current version's `research-log.md` and `diff.md`.

Do not carry product decisions forward only in chat. If it matters, write it into the version directory or phase summary.

## Critic Sub-Agent

The critic must run in a separate context so it cannot inherit the editor's framing or self-justifications.

Dispatch contract:

- Use the platform's sub-agent / Task / Agent mechanism with a fresh context (no shared chat history).
- The critic receives ONLY: the current track name, the absolute paths to the new and base version directories, the scoring rubric, and the scorecard template. It must not receive the editor's hypotheses, the iteration's `research-log.md`, peer-route interpretation, this skill's narrative justification, or any chat snippets.
- The critic reads `requirement.md`, `design.md`, and `diff.md` from both versions. It may read `next-hypotheses.md` only from the base version (so it knows what was promised), never from the new version.
- The critic writes `vNNN/scorecard.md` using the rubric in `references/doc-loop.md` and ends with `Decision: retained` or `Decision: rejected`.
- Retain the iteration only if the critic explicitly writes `Decision: retained`. Default in any ambiguity is `rejected`. Scores are comparable only within the same track.

If the platform cannot dispatch a sub-agent, stop the loop and report this as a platform constraint. Do not fall back to editor self-scoring.

## Evaluator Sub-Agent

The Evaluator runs only at the batch boundary after `phase-summary` exists.

Dispatch contract:

- Use a fresh context with no editor reasoning.
- The Evaluator receives the track name, the phase summary path, the candidate version paths for that batch, and the previous compressed baseline if present.
- It may read each candidate's `requirement.md`, `design.md`, `diff.md`, `scorecard.md`, `research-log.md`, `next-hypotheses.md`, and the phase summary.
- It must not edit files.
- It outputs: selected source version, rationale, ideas to keep, ideas to discard, and next-batch direction.
- It must never select a `baseline-vNNN` directory as source.

## Runaway Signals

Before hypothesis selection, check runaway signals:

- The last 3 retained versions improved no rubric dimension (all flat).
- The last 5 versions were rejected by the critic.
- Total versions reach 50 without an explicit user request to continue.

These are warnings, not stop conditions. Record them in `research-log.md` and continue iterating unless the user explicitly says to stop or a hard stop condition applies.

## Scoring

Score each version from 1-5 on:

- Requirement clarity
- Architecture consistency
- Implementation readiness
- Testability and acceptance criteria
- Risk coverage
- Recovery and observability
- Scope control for v1

The exact retain rule lives in `references/doc-loop.md` Critic Sub-Agent Protocol → Score Anchors. In short: at least one dimension strictly improves, no dimension drops more than one point, no dimension falls below 3, and ambiguity defaults to `Decision: rejected`. The critic enforces this rule; the editor must not approximate or override it.

The 1-5 rubric is a coarse gate, not a long-run leaderboard. After a route reaches mostly 4/5 scores, use the phase summary's Quality Signals to select direction: evidence density, unresolved ambiguity count, contradiction count, acceptance-test coverage, implementation taskability, and novelty worth adopting. These auxiliary signals may be unbounded counts or short evidence lists, but they must not replace the retain gate. Compare concrete artifacts and rejected reasons before comparing totals. Scores remain comparable only within the same track.

## Autonomy Rules

- Do not ask clarifying questions during the loop.
- Do not wait for approval between versions.
- Do not modify source code unless the user explicitly changes the task from documentation research to implementation.
- Do not overwrite prior version directories.
- Do not rewrite `initial-v000`.
- Do not delete rejected versions; mark them as rejected.
- Do not compress an already compressed version.
- Do not silently change project-root `requirement.md` or `design.md`; work in `docs/autoresearch/tracks/<track>/vNNN/` unless the user explicitly asks to promote a version.
- Do not copy from or score against the peer track as a base; peer-track material is only hypothesis input.
- Do not score your own iteration. Always delegate scoring to a critic sub-agent in a fresh context.
- Do not edit `scorecard.md` after the critic writes it; the next iteration is the only response channel to a rejection.
- If a tool requires platform approval, request the tool approval directly and continue after it is granted.

## Stop Conditions

Stop only when:

- the user says stop, pause, finish, or asks for a summary;
- the configured batch reaches its phase boundary and both `phase-summary` plus `baseline-vNNN` have been written;
- the platform turn ends or context must be compacted;
- a required command is denied and no non-destructive fallback exists;
- continuing would require changing code, deleting files, publishing externally, or spending external budget beyond available approvals.

When stopping for platform limits, leave `state.json` and the latest `next-hypotheses.md` ready for the next invocation to resume.

## Compatibility

This skill is intentionally duplicated into both project-local locations:

- `.agents/skills/autoresearch-docs/` for Codex-style agents.
- `.claude/skills/autoresearch-docs/` for Claude Code-style agents.

Keep the two copies synchronized when changing the skill. Run `python scripts/prepare_iteration.py verify --track <track>` before any `next` invocation; verify checks both track-local artifacts and skill-copy drift via SHA-256, and exits non-zero on any drift.

## Tooling

- `scripts/prepare_iteration.py init --track <codex|claude-code>` — create `initial-v000` for that track. Refuses to overwrite an existing populated baseline unless `--force` is passed.
- `scripts/prepare_iteration.py init-pair --batch-size <N>` — create both `codex` and `claude-code` baselines from the same source; if one complete baseline already exists, skip it and create the missing peer baseline.
- `scripts/prepare_iteration.py next --track <track> --batch-size <N>` — create the next version from the latest valid retained version in that track; refuses to continue while any version has unresolved verification issues, the latest non-baseline version lacks a valid critic decision, or a phase summary is due.
- `scripts/prepare_iteration.py phase-summary --track <track> --batch-size <N>` — create the required `tracks/<track>/phase-summaries/phase-NNN.md` after each completed batch.
- `scripts/prepare_iteration.py compress --track <track> --source-version <vNNN> --batch-size <N>` — create the required `baseline-vNNN` baseline after the Evaluator selects a current non-compressed source version.
- `scripts/prepare_iteration.py verify --track <track> --batch-size <N>` — JSON report (per version: decision, scores, retained-rule checks, phase-summary checks, runaway counters; plus skill-copy drift). It validates every non-baseline version, not only the latest. Exit 1 if any issue.
- `scripts/prepare_iteration.py index --track <track> --batch-size <N>` — regenerate `tracks/<track>/index.md` and refresh `tracks/<track>/state.json`. Use this after the critic writes a scorecard to refresh the dashboard.
- `scripts/prepare_iteration.py status --batch-size <N>` — read-only cross-track snapshot to stdout; never writes.

`--track` has no default. Calling init/next/verify/index/phase-summary/compress without it fails loudly to prevent silent track misrouting.

## Per-Track Ownership of Index and State

Each track owns a self-contained dashboard:

- `tracks/<track>/index.md` — the score table (Version | Status | 7 rubric columns | Path) for that track only.
- `tracks/<track>/state.json` — that track's runaway counters, latest retained version, and version count.
- `tracks/<track>/phase-summaries/phase-NNN.md` — one summary per completed batch, including next-batch direction and context reset packet.
- `tracks/<track>/baseline-vNNN/compression.md` — one Evaluator-selected compressed baseline per completed batch.
- `tracks/<track>/vNNN/scorecard.md` — the critic's per-version detail.
- `guidance/phase-NNN.md` — optional user guidance for the batch that targets `baseline-vNNN`; both tracks read it but never write it during the loop.

Codex writes only to `tracks/codex/`. Claude Code writes only to `tracks/claude-code/`. Neither side touches a shared file. There is intentionally no global `docs/autoresearch/index.md` or `docs/autoresearch/state.json` — those would be a write-contention point between the two routes. Cross-track viewing is read-only via `status`.

## References

Read `references/doc-loop.md` when the next iteration needs the detailed document templates, scoring rubric, or promotion policy.
