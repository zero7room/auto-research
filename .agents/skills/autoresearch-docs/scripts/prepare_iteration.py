#!/usr/bin/env python3
"""Prepare versioned documentation directories for autoresearch-docs."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

REQUIRED_DOCS = ("requirement.md", "design.md")
TRACKS = ("codex", "claude-code")
BATCH_SIZE = 10
TRACK_ALIASES = {
    "codex": "codex",
    "claude": "claude-code",
    "claude-code": "claude-code",
    "claude_code": "claude-code",
}
ITERATION_SUPPORT_FILES = ("research-log.md", "diff.md", "next-hypotheses.md")
INITIAL_SUPPORT_FILES = (*ITERATION_SUPPORT_FILES, "scorecard.md")
VERSION_REQUIRED_FILES = (
    *REQUIRED_DOCS,
    "research-log.md",
    "diff.md",
    "next-hypotheses.md",
    "cross-route-reference.md",
)
VERSION_RE = re.compile(r"^(?:v|initial-v|baseline-v)(\d{3})$")
ITERATION_LABEL_RE = re.compile(r"^v\d{3}$")
INITIAL_LABEL = "initial-v000"
INITIAL_PREFIX = "initial-v"
BASELINE_LABEL_PREFIX = "baseline-v"
PHASE_SUMMARY_RE = re.compile(r"^phase-(\d{3})\.md$")
RUBRIC_DIMENSIONS = (
    "Requirement clarity",
    "Architecture consistency",
    "Implementation readiness",
    "Testability and acceptance criteria",
    "Risk coverage",
    "Recovery and observability",
    "Scope control for v1",
)
RUBRIC_SHORT = {
    "Requirement clarity": "Req",
    "Architecture consistency": "Arch",
    "Implementation readiness": "Impl",
    "Testability and acceptance criteria": "Test",
    "Risk coverage": "Risk",
    "Recovery and observability": "R&O",
    "Scope control for v1": "Scope",
}
SKILL_PATHS = (
    Path(".claude/skills/autoresearch-docs"),
    Path(".agents/skills/autoresearch-docs"),
)
SKILL_FILES = (
    "SKILL.md",
    "agents/openai.yaml",
    "references/doc-loop.md",
    "scripts/prepare_iteration.py",
    "scripts/test_prepare_iteration.py",
)
PHASE_SUMMARY_REQUIRED_HEADINGS = (
    "## Batch Direction",
    "## Version Outcomes",
    "## Quality Signals",
    "## Retained Decisions",
    "## Rejected Or Deferred Ideas",
    "## Cross-Route Signals",
    "## Direction For Next Batch",
    "## Context Reset Packet",
)
GUIDANCE_REQUIRED_HEADINGS = (
    "## Carry Forward",
    "## Priority Focus",
    "## Explore But Control Scope",
    "## Do Not Do",
    "## Selection Criteria",
    "## Compression Requirements",
)
COMPRESSION_REQUIRED_HEADINGS = (
    "## Candidate Window",
    "## Evaluator Verdict",
    "## Composite Rules",
    "## Evolution Explanation",
    "## Compression Quality Gate",
    "## Synthesis Notes",
    "## Excluded Ideas",
    "## Resume Packet",
)


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def normalize_batch_size(batch_size: int | None) -> int:
    if batch_size is None:
        return BATCH_SIZE
    if batch_size < 1:
        raise SystemExit("--batch-size must be at least 1")
    return batch_size


def normalize_track(track: str) -> str:
    normalized = TRACK_ALIASES.get(track)
    if not normalized:
        allowed = ", ".join(TRACKS)
        raise SystemExit(f"Unknown track '{track}'. Allowed: {allowed}")
    return normalized


def find_project_root(start: Path) -> Path:
    current = start.resolve()
    for candidate in (current, *current.parents):
        if all((candidate / doc).is_file() for doc in REQUIRED_DOCS):
            return candidate
    raise SystemExit("Could not find project root containing requirement.md and design.md")


def autoresearch_root(project_root: Path) -> Path:
    return project_root / "docs" / "autoresearch"


def tracks_root(project_root: Path) -> Path:
    return autoresearch_root(project_root) / "tracks"


def guidance_root(project_root: Path) -> Path:
    return autoresearch_root(project_root) / "guidance"


def track_root(project_root: Path, track: str) -> Path:
    return tracks_root(project_root) / normalize_track(track)


def version_number(path: Path) -> int | None:
    match = VERSION_RE.match(path.name)
    return int(match.group(1)) if match else None


def version_timeline_number(path: Path) -> int | None:
    number = version_number(path)
    if number is None:
        return None
    if path.name.startswith(INITIAL_PREFIX):
        return 0
    if path.name.startswith(BASELINE_LABEL_PREFIX):
        phase = compression_phase_number(path) or number
        return phase * 1000
    phase = current_phase_number(path.parent)
    return phase * 1000 + number


def version_sort_key(path: Path) -> tuple[int, int, str]:
    number = version_timeline_number(path)
    if number is None:
        number = -1
    if path.name.startswith(INITIAL_PREFIX):
        kind = 0
    elif path.name.startswith(BASELINE_LABEL_PREFIX):
        kind = 2
    else:
        kind = 1
    return (number, kind, path.name)


def version_dirs(root: Path) -> list[Path]:
    if not root.exists():
        return []
    dirs = [path for path in root.iterdir() if path.is_dir() and version_number(path) is not None]
    return sorted(dirs, key=version_sort_key)


def is_initial_version(path: Path) -> bool:
    return path.name.startswith(INITIAL_PREFIX)


def is_baseline_version(path: Path) -> bool:
    """A baseline version is the synthesized full-state directory that closes
    a batch and serves as the next batch's stable starting point."""
    return path.name.startswith(BASELINE_LABEL_PREFIX)


def iteration_version_dirs(root: Path) -> list[Path]:
    return [
        directory
        for directory in version_dirs(root)
        if not is_initial_version(directory) and not is_baseline_version(directory)
    ]


def phase_summary_number(path: Path) -> int | None:
    match = PHASE_SUMMARY_RE.match(path.name)
    return int(match.group(1)) if match else None


def phase_summary_root(track_root_path: Path) -> Path:
    return track_root_path / "phase-summaries"


def phase_summary_label(phase_number: int) -> str:
    return f"phase-{phase_number:03d}"


def phase_summary_path(track_root_path: Path, phase_number: int) -> Path:
    return phase_summary_root(track_root_path) / f"{phase_summary_label(phase_number)}.md"


def guidance_path(project_root: Path, phase_number: int) -> Path:
    return guidance_root(project_root) / f"{phase_summary_label(phase_number)}.md"


def phase_summary_dirs(track_root_path: Path) -> list[Path]:
    root = phase_summary_root(track_root_path)
    if not root.exists():
        return []
    summaries = [
        path
        for path in root.iterdir()
        if path.is_file() and phase_summary_number(path) is not None
    ]
    return sorted(summaries, key=lambda path: phase_summary_number(path) or -1)


def compression_candidate_labels(version_dir: Path) -> set[str]:
    report = version_dir / "compression.md"
    if not report.is_file():
        return set()
    labels: set[str] = set()
    in_window = False
    for raw in report.read_text().splitlines():
        line = raw.strip()
        if line == "## Candidate Window":
            in_window = True
            continue
        if in_window and line.startswith("## "):
            break
        if not in_window:
            continue
        match = re.match(r"^- +(v\d{3})$", line)
        if match:
            labels.add(match.group(1))
    return labels


def closed_iteration_labels(track_root_path: Path) -> set[str]:
    labels: set[str] = set()
    for directory in version_dirs(track_root_path):
        if is_baseline_version(directory):
            labels.update(compression_candidate_labels(directory))
    return labels


def open_iteration_version_dirs(track_root_path: Path) -> list[Path]:
    return iteration_version_dirs(track_root_path)


def completed_iteration_count(track_root_path: Path) -> int:
    return len(open_iteration_version_dirs(track_root_path))


def closed_iteration_count(track_root_path: Path) -> int:
    return sum(
        len(compression_candidate_labels(directory))
        for directory in version_dirs(track_root_path)
        if is_baseline_version(directory)
    )


def completed_phase_count(track_root_path: Path) -> int:
    return len(compressed_phase_numbers(track_root_path))


def current_phase_number(track_root_path: Path) -> int:
    compressed = compressed_phase_numbers(track_root_path)
    return (max(compressed) if compressed else 0) + 1


def current_batch_number(track_root_path: Path, batch_size: int = BATCH_SIZE) -> int:
    normalize_batch_size(batch_size)
    return current_phase_number(track_root_path)


def iterations_in_current_batch(track_root_path: Path, batch_size: int = BATCH_SIZE) -> int:
    normalize_batch_size(batch_size)
    return completed_iteration_count(track_root_path)


def missing_phase_summaries(track_root_path: Path, batch_size: int = BATCH_SIZE) -> list[int]:
    batch_size = normalize_batch_size(batch_size)
    phase = current_phase_number(track_root_path)
    if completed_iteration_count(track_root_path) < batch_size:
        return []
    if phase_summary_path(track_root_path, phase).is_file():
        return []
    return [phase]


def phase_summary_due_label(track_root_path: Path, batch_size: int = BATCH_SIZE) -> str | None:
    missing = missing_phase_summaries(track_root_path, batch_size)
    if not missing:
        return None
    return phase_summary_label(missing[0])


def compression_phase_number(version_dir: Path) -> int | None:
    report = version_dir / "compression.md"
    if not report.is_file():
        return None
    for raw in report.read_text().splitlines():
        line = raw.strip()
        if not line.lower().startswith("phase:"):
            continue
        value = line.split(":", 1)[1].strip()
        match = re.match(r"^phase-(\d{3})$", value)
        if match:
            return int(match.group(1))
    return None


def compressed_phase_numbers(track_root_path: Path) -> set[int]:
    if not track_root_path.exists():
        return set()
    return {
        phase
        for phase in (
            compression_phase_number(directory)
            for directory in track_root_path.iterdir()
            if directory.is_dir() and is_baseline_version(directory)
        )
        if phase is not None
    } | {
        fallback
        for fallback in (
            version_number(directory)
            for directory in track_root_path.iterdir()
            if is_baseline_version(directory)
            and compression_phase_number(directory) is None
        )
        if fallback is not None
    }


def missing_compressions(track_root_path: Path, batch_size: int = BATCH_SIZE) -> list[int]:
    batch_size = normalize_batch_size(batch_size)
    phase = current_phase_number(track_root_path)
    if completed_iteration_count(track_root_path) < batch_size:
        return []
    if not phase_summary_path(track_root_path, phase).is_file():
        return []
    return [phase]


def compression_due_label(track_root_path: Path, batch_size: int = BATCH_SIZE) -> str | None:
    missing = missing_compressions(track_root_path, batch_size)
    if not missing:
        return None
    return phase_summary_label(missing[0])


def current_guidance_path(project_root: Path, track: str, batch_size: int = BATCH_SIZE) -> Path:
    current_root = track_root(project_root, track)
    normalize_batch_size(batch_size)
    return guidance_path(project_root, current_phase_number(current_root))


def guidance_issues(project_root: Path, track: str, batch_size: int = BATCH_SIZE) -> list[str]:
    """Guidance files are optional. If present, validate only their shape."""
    target = current_guidance_path(project_root, track, batch_size)
    if not target.exists():
        return []
    issues: list[str] = []
    if not target.is_file():
        issues.append(f"guidance path is not a file: {target.relative_to(project_root)}")
        return issues
    if target.stat().st_size == 0:
        issues.append(f"empty guidance file: {target.relative_to(project_root)}")
        return issues
    text = target.read_text()
    for heading in GUIDANCE_REQUIRED_HEADINGS:
        if heading not in text:
            issues.append(f"{target.relative_to(project_root)} missing heading: {heading}")
    return issues


def decision_from_scorecard(version_dir: Path) -> str:
    if is_initial_version(version_dir):
        return "baseline"
    scorecard = version_dir / "scorecard.md"
    if not scorecard.exists():
        return "draft"
    for raw in scorecard.read_text().splitlines():
        line = raw.strip()
        if line.lower().startswith("decision:"):
            decision = line.split(":", 1)[1].strip().lower()
            return decision if decision in {"retained", "rejected", "baseline"} else "draft"
    return "draft"


def scores_from_scorecard(version_dir: Path) -> dict[str, int]:
    scorecard = version_dir / "scorecard.md"
    if not scorecard.exists():
        return {}
    scores: dict[str, int] = {}
    for raw in scorecard.read_text().splitlines():
        if not raw.lstrip().startswith("|"):
            continue
        cells = [cell.strip() for cell in raw.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        dim = cells[0]
        if dim not in RUBRIC_DIMENSIONS:
            continue
        try:
            scores[dim] = int(cells[1])
        except ValueError:
            continue
    return scores


def complete_scores(scores: dict[str, int]) -> bool:
    return all(dimension in scores for dimension in RUBRIC_DIMENSIONS) and all(
        1 <= score <= 5 for score in scores.values()
    )


def score_issues(version_dir: Path) -> list[str]:
    scores = scores_from_scorecard(version_dir)
    missing = [dimension for dimension in RUBRIC_DIMENSIONS if dimension not in scores]
    issues: list[str] = []
    if missing:
        issues.append(
            f"version {version_dir.name} scorecard missing rubric scores: {', '.join(missing)}"
        )
    out_of_range = [
        f"{dimension}={score}"
        for dimension, score in scores.items()
        if score < 1 or score > 5
    ]
    if out_of_range:
        issues.append(
            f"version {version_dir.name} scorecard has out-of-range scores: {', '.join(out_of_range)}"
        )
    return issues


def retained_rule_issues(version_dir: Path, previous_retained: Path | None) -> list[str]:
    scores = scores_from_scorecard(version_dir)
    if not complete_scores(scores):
        return []

    issues: list[str] = []
    below_floor = [
        f"{dimension}={scores[dimension]}"
        for dimension in RUBRIC_DIMENSIONS
        if scores[dimension] < 3
    ]
    if below_floor:
        issues.append(
            f"version {version_dir.name} retained but dimensions fell below 3: {', '.join(below_floor)}"
        )

    if previous_retained is None or is_initial_version(previous_retained):
        return issues

    previous_scores = scores_from_scorecard(previous_retained)
    if not complete_scores(previous_scores):
        return issues

    if not any(scores[dimension] > previous_scores[dimension] for dimension in RUBRIC_DIMENSIONS):
        issues.append(
            f"version {version_dir.name} retained but no rubric dimension improved over {previous_retained.name}"
        )

    drops = [
        f"{dimension}: {previous_scores[dimension]}->{scores[dimension]}"
        for dimension in RUBRIC_DIMENSIONS
        if scores[dimension] < previous_scores[dimension] - 1
    ]
    if drops:
        issues.append(
            f"version {version_dir.name} retained but dimensions dropped by more than one point: {', '.join(drops)}"
        )
    return issues


def track_artifact_issues(project_root: Path, track_root_path: Path) -> list[str]:
    versions = version_dirs(track_root_path)
    issues: list[str] = []

    if not versions:
        try:
            track_label = track_root_path.relative_to(tracks_root(project_root)).as_posix()
        except ValueError:
            track_label = track_root_path.name
        issues.append(f"track '{track_label}' has no versions; run init first")

    for directory in versions:
        for required in VERSION_REQUIRED_FILES:
            target = directory / required
            if not target.is_file():
                issues.append(f"missing file: {target.relative_to(project_root)}")
                continue
            if target.stat().st_size == 0:
                issues.append(f"empty file: {target.relative_to(project_root)}")
        if is_baseline_version(directory):
            target = directory / "compression.md"
            if not target.is_file():
                issues.append(f"missing file: {target.relative_to(project_root)}")
            elif target.stat().st_size == 0:
                issues.append(f"empty file: {target.relative_to(project_root)}")
            elif compression_phase_number(directory) is None:
                issues.append(f"version {directory.name} compression.md missing valid 'Phase:' line")

    previous_retained: Path | None = None
    for directory in versions:
        decision = decision_from_scorecard(directory)
        if is_initial_version(directory):
            previous_retained = directory
            continue
        if decision == "draft":
            sc = directory / "scorecard.md"
            if not sc.is_file():
                issues.append(f"version {directory.name} is awaiting critic scorecard.md")
            else:
                issues.append(
                    f"version {directory.name} scorecard.md missing valid 'Decision:' line"
                )
            continue

        if decision == "baseline":
            previous_retained = directory
            continue

        issues.extend(score_issues(directory))
        if decision == "retained":
            retained_issues = retained_rule_issues(directory, previous_retained)
            issues.extend(retained_issues)
            if not retained_issues:
                previous_retained = directory

    return issues


def consecutive_rejected(track_root_path: Path) -> int:
    count = 0
    for directory in reversed(version_dirs(track_root_path)):
        if decision_from_scorecard(directory) == "rejected":
            count += 1
            continue
        break
    return count


def consecutive_flat_retained(track_root_path: Path) -> int:
    retained = retained_dirs(track_root_path)
    if len(retained) < 2:
        return 0
    flat = 0
    for prev, current in zip(retained[:-1], retained[1:]):
        prev_scores = scores_from_scorecard(prev)
        cur_scores = scores_from_scorecard(current)
        if not prev_scores or not cur_scores:
            break
        if all(cur_scores.get(dim) == prev_scores.get(dim) for dim in RUBRIC_DIMENSIONS):
            flat += 1
        else:
            flat = 0
    return flat


def retained_dirs(root: Path) -> list[Path]:
    return [
        directory
        for directory in version_dirs(root)
        if decision_from_scorecard(directory) in {"baseline", "retained"}
    ]


def latest_retained_dir(root: Path) -> Path | None:
    retained = retained_dirs(root)
    return retained[-1] if retained else None


def next_version_label(root: Path) -> str:
    open_versions = open_iteration_version_dirs(root)
    if not open_versions:
        return "v001"
    latest_number = max((version_number(directory) for directory in open_versions), default=None)
    if latest_number is None:
        raise SystemExit(f"Invalid latest version directory: {open_versions[-1]}")
    return f"v{latest_number + 1:03d}"


def write_if_missing(path: Path, content: str) -> None:
    if not path.exists():
        path.write_text(content)


def copy_doc_set(source: Path, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    for doc in REQUIRED_DOCS:
        src = source / doc
        if not src.is_file():
            raise SystemExit(f"Missing required source doc: {src}")
        dst = destination / doc
        if not dst.exists():
            shutil.copy2(src, dst)


def support_template(name: str, version: str, base: str) -> str:
    if name == "research-log.md":
        return f"""# Research Log

Version: {version}
Base version: {base}
Status: draft
Date: {utc_now()}

## Hypotheses

1. 

## Actions

- 

## Decisions

- 

## Rejected Ideas

- 

## Cross-Route References

- 

## Resume Notes

- 
"""
    if name == "diff.md":
        return f"""# Semantic Diff

Base version: {base}
New version: {version}

## Added

- 

## Changed

- 

## Removed

- 

## Compatibility Notes

- 
"""
    if name == "scorecard.md":
        return f"""# Scorecard

Version: {version}
Base version: {base}

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity |  |  |
| Architecture consistency |  |  |
| Implementation readiness |  |  |
| Testability and acceptance criteria |  |  |
| Risk coverage |  |  |
| Recovery and observability |  |  |
| Scope control for v1 |  |  |

Decision: baseline
Reason: Initial track baseline.
"""
    return f"""# Next Hypotheses

Version: {version}
Base version: {base}

1. 
"""


def ensure_support_files(version_dir: Path, version: str, base: str, *, initial: bool) -> None:
    names = INITIAL_SUPPORT_FILES if initial else ITERATION_SUPPORT_FILES
    for name in names:
        write_if_missing(version_dir / name, support_template(name, version, base))


def peer_track(track: str) -> str:
    current = normalize_track(track)
    return "claude-code" if current == "codex" else "codex"


def peer_reference(project_root: Path, track: str, base: Path) -> str:
    peer = peer_track(track)
    peer_root = track_root(project_root, peer)
    latest_peer = latest_retained_dir(peer_root)
    base_number = version_timeline_number(base)
    floor_peer = None
    if base_number is not None:
        candidates = [
            directory
            for directory in retained_dirs(peer_root)
            if (version_timeline_number(directory) or -1) <= base_number
        ]
        floor_peer = candidates[-1] if candidates else None

    def label(path: Path | None) -> str:
        return path.name if path else "none"

    return f"""# Cross-Route Reference

Track: {normalize_track(track)}
Base version: {base.name}
Peer track: {peer}
Peer latest retained: {label(latest_peer)}
Peer floor retained: {label(floor_peer)}

## Strategy

- Use own-track latest retained version as the only base for copying and scoring.
- Use peer-track references only as hypothesis input; never copy peer changes directly without rewriting them into this track's version and passing this track's critic.
- Compare scores only within the same track. Do not compare Codex vNNN scores with Claude Code vMMM scores.
- Prefer peer floor retained by phase/timeline order for like-for-like comparison. Also scan peer latest retained for newer ideas if it is ahead.
- Adopted ideas MUST be paraphrased in this track's voice. Never copy peer wording verbatim; if the borrowed text reads identically across tracks, the dual-track value is gone.

## Adopted From Peer

-

## Deferred Or Rejected From Peer

-
"""


def write_cross_reference(project_root: Path, track: str, version_dir: Path, base: Path) -> None:
    (version_dir / "cross-route-reference.md").write_text(peer_reference(project_root, track, base))


def update_track_state(
    project_root: Path,
    track: str,
    active: str,
    base: str | None,
    batch_size: int = BATCH_SIZE,
) -> None:
    current_root = track_root(project_root, track)
    batch_size = normalize_batch_size(batch_size)
    completed = completed_iteration_count(current_root)
    guidance = current_guidance_path(project_root, track, batch_size)
    state = {
        "track": normalize_track(track),
        "activeVersion": active,
        "baseVersion": base,
        "latestRetainedVersion": latest_retained_dir(current_root).name
        if latest_retained_dir(current_root)
        else None,
        "updatedAt": utc_now(),
        "versionCount": len(version_dirs(current_root)),
        "batchSize": batch_size,
        "completedIterations": completed,
        "closedIterations": closed_iteration_count(current_root),
        "completedPhases": completed_phase_count(current_root),
        "currentBatch": current_batch_number(current_root, batch_size),
        "iterationsInCurrentBatch": iterations_in_current_batch(current_root, batch_size),
        "guidancePhase": phase_summary_label(current_phase_number(current_root)),
        "guidancePath": str(guidance.relative_to(project_root)) if guidance.is_file() else None,
        "guidancePresent": guidance.is_file(),
        "phaseSummaryDue": phase_summary_due_label(current_root, batch_size),
        "compressionDue": compression_due_label(current_root, batch_size),
        "consecutiveRejected": consecutive_rejected(current_root),
        "consecutiveFlatRetained": consecutive_flat_retained(current_root),
    }
    (current_root / "state.json").write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n")


def base_version_from_files(version_dir: Path) -> str | None:
    if is_initial_version(version_dir):
        return "project-root"
    for name in ("research-log.md", "diff.md", "scorecard.md"):
        target = version_dir / name
        if not target.is_file():
            continue
        for raw in target.read_text().splitlines():
            line = raw.strip()
            if line.lower().startswith("base version:"):
                value = line.split(":", 1)[1].strip()
                if value:
                    return value
    return None


def refresh_track_state(project_root: Path, track: str, batch_size: int = BATCH_SIZE) -> None:
    current_root = track_root(project_root, track)
    versions = version_dirs(current_root)
    if not versions:
        return
    latest = versions[-1]
    update_track_state(project_root, track, latest.name, base_version_from_files(latest), batch_size)


def phase_summary_template(
    project_root: Path,
    track: str,
    phase_number: int,
    batch_size: int = BATCH_SIZE,
) -> str:
    current_root = track_root(project_root, track)
    batch_size = normalize_batch_size(batch_size)
    versions = open_iteration_version_dirs(current_root)
    covered = f"{versions[0].name}-{versions[-1].name}" if versions else "none"
    rows = "\n".join(
        f"| {directory.name} | {decision_from_scorecard(directory)} | "
        f"{', '.join(f'{RUBRIC_SHORT[dim]}={scores_from_scorecard(directory).get(dim, '—')}' for dim in RUBRIC_DIMENSIONS)} |"
        for directory in versions
    )
    if not rows:
        rows = "| _(no versions)_ |  |  |"

    latest_retained = latest_retained_dir(current_root)
    return f"""# Phase Summary

Track: {normalize_track(track)}
Phase: {phase_summary_label(phase_number)}
Batch size: {batch_size}
Covered versions: {covered}
Latest retained: {latest_retained.name if latest_retained else "none"}
Date: {utc_now()}

## Batch Direction

- 

## Version Outcomes

| Version | Decision | Scores |
| --- | --- | --- |
{rows}

## Quality Signals

- Evidence density:
- Unresolved ambiguity count:
- Contradiction count:
- Acceptance-test coverage:
- Implementation taskability:
- Novelty worth adopting:

## Retained Decisions

- 

## Rejected Or Deferred Ideas

- 

## Cross-Route Signals

- 

## Direction For Next Batch

- 

## Context Reset Packet

- Start the next batch from this track's latest retained version only.
- If `docs/autoresearch/guidance/{phase_summary_label(phase_number + 1)}.md` exists, read it as user guidance for the next batch. If it does not exist, continue from this phase summary's `Direction For Next Batch`.
- Read this phase summary, the latest retained `requirement.md` and `design.md`, latest retained `next-hypotheses.md`, and the new version's generated `cross-route-reference.md`.
- Do not rely on prior chat context; restate assumptions from files before editing the next version.
"""


def create_phase_summary(
    project_root: Path,
    track: str,
    batch_size: int = BATCH_SIZE,
) -> Path:
    current_root = track_root(project_root, track)
    batch_size = normalize_batch_size(batch_size)
    missing = missing_phase_summaries(current_root, batch_size)
    if not missing:
        raise SystemExit(f"No phase summary is due for track '{normalize_track(track)}'")
    phase_number = missing[0]
    target = phase_summary_path(current_root, phase_number)
    target.parent.mkdir(parents=True, exist_ok=True)
    write_if_missing(target, phase_summary_template(project_root, track, phase_number, batch_size))
    refresh_track_state(project_root, track, batch_size)
    return target


def phase_summary_issues(track_root_path: Path, batch_size: int = BATCH_SIZE) -> list[str]:
    batch_size = normalize_batch_size(batch_size)
    issues: list[str] = []
    for phase in missing_phase_summaries(track_root_path, batch_size):
        issues.append(f"phase summary due for {phase_summary_label(phase)}")
    for summary in phase_summary_dirs(track_root_path):
        text = summary.read_text()
        for heading in PHASE_SUMMARY_REQUIRED_HEADINGS:
            if heading not in text:
                issues.append(f"{summary.relative_to(track_root_path)} missing heading: {heading}")
    return issues


def compression_issues(track_root_path: Path, batch_size: int = BATCH_SIZE) -> list[str]:
    issues = [
        f"compression due for {phase_summary_label(phase)}"
        for phase in missing_compressions(track_root_path, batch_size)
    ]
    for directory in version_dirs(track_root_path):
        if not is_baseline_version(directory):
            continue
        report = directory / "compression.md"
        if not report.is_file():
            continue
        text = report.read_text()
        for heading in COMPRESSION_REQUIRED_HEADINGS:
            if heading not in text:
                issues.append(f"{directory.name}/compression.md missing heading: {heading}")
    return issues


def _score_cell(directory: Path, dimension: str) -> str:
    value = scores_from_scorecard(directory).get(dimension)
    return "—" if value is None else str(value)


def _index_row(directory: Path, project_root: Path) -> str:
    cells = [directory.name, decision_from_scorecard(directory)]
    cells.extend(_score_cell(directory, dim) for dim in RUBRIC_DIMENSIONS)
    cells.append(f"`{directory.relative_to(project_root)}`")
    return "| " + " | ".join(cells) + " |"


def update_track_index(project_root: Path, track: str, batch_size: int = BATCH_SIZE) -> None:
    """Write tracks/<track>/index.md. Each track manages only its own table to
    avoid contention between codex and claude-code processes."""
    current_root = track_root(project_root, track)
    current_root.mkdir(parents=True, exist_ok=True)
    rows = [_index_row(d, project_root) for d in version_dirs(current_root)]

    short_headers = [RUBRIC_SHORT[dim] for dim in RUBRIC_DIMENSIONS]
    header = "| " + " | ".join(["Version", "Status", *short_headers, "Path"]) + " |"
    separator = "| " + " | ".join(["---", "---", *(["---:"] * len(RUBRIC_DIMENSIONS)), "---"]) + " |"
    legend_lines = "\n".join(f"- **{RUBRIC_SHORT[dim]}** — {dim}" for dim in RUBRIC_DIMENSIONS)
    body = "\n".join(rows) if rows else "| _(no versions yet)_ |  |  |  |  |  |  |  |  |  |"

    track_label = normalize_track(track)
    content = (
        f"# {track_label} track — autoresearch index\n\n"
        f"This file is owned by the **{track_label}** track only. The peer track maintains its own "
        f"`tracks/<peer>/index.md`. Scores are not comparable across tracks.\n\n"
        f"Regenerate with: `python3 <skill-dir>/scripts/prepare_iteration.py "
        f"index --track {track_label} --root .`\n\n"
        f"Scores are 1-5 written by the critic sub-agent. `—` means baseline or no scorecard yet.\n\n"
        + header + "\n"
        + separator + "\n"
        + body + "\n\n"
        "## Legend\n\n"
        + legend_lines + "\n"
    )
    (current_root / "index.md").write_text(content)
    refresh_track_state(project_root, track, batch_size)


def resolve_source(project_root: Path, source: str | None) -> Path:
    if source:
        candidate = Path(source)
        if not candidate.is_absolute():
            candidate = project_root / candidate
        if not all((candidate / doc).is_file() for doc in REQUIRED_DOCS):
            raise SystemExit(f"Source must contain requirement.md and design.md: {candidate}")
        return candidate
    return project_root


def init(
    project_root: Path,
    track: str,
    source: str | None = None,
    *,
    force: bool = False,
    batch_size: int = BATCH_SIZE,
) -> Path:
    current_root = track_root(project_root, track)
    current_root.mkdir(parents=True, exist_ok=True)
    initial = current_root / INITIAL_LABEL
    if initial.exists() and any(initial.iterdir()) and not force:
        raise SystemExit(
            f"{INITIAL_LABEL} already populated for track '{normalize_track(track)}': {initial}. "
            f"Refusing to silently overwrite. Use --force to recreate."
        )
    source_dir = resolve_source(project_root, source)
    copy_doc_set(source_dir, initial)
    ensure_support_files(initial, INITIAL_LABEL, "project-root", initial=True)
    write_cross_reference(project_root, track, initial, initial)
    update_track_state(project_root, track, INITIAL_LABEL, "project-root", batch_size)
    update_track_index(project_root, track, batch_size)
    return initial


def baseline_is_complete(version_dir: Path) -> bool:
    required = (*VERSION_REQUIRED_FILES, "scorecard.md")
    return version_dir.is_dir() and all((version_dir / name).is_file() for name in required)


def init_pair(
    project_root: Path,
    source: str | None = None,
    *,
    force: bool = False,
    batch_size: int = BATCH_SIZE,
) -> dict[str, str]:
    """Create both route baselines from the same source.

    This is the explicit bootstrap command for the twin-track loop. Normal
    init/next operations stay track-local; init-pair is the only operation that
    intentionally writes both tracks.
    """
    created: dict[str, str] = {}
    for track in TRACKS:
        initial = track_root(project_root, track) / INITIAL_LABEL
        if not force and baseline_is_complete(initial):
            update_track_index(project_root, track, batch_size)
            created[track] = str(initial)
            continue
        created[track] = str(init(project_root, track, source, force=force, batch_size=batch_size))
    return created


def compressed_scorecard_template(version: str, source_version: str, phase_label: str) -> str:
    return f"""# Scorecard

Version: {version}
Base version: {source_version}

| Dimension | Score | Notes |
| --- | ---: | --- |
| Requirement clarity |  | compressed baseline; score reset |
| Architecture consistency |  | compressed baseline; score reset |
| Implementation readiness |  | compressed baseline; score reset |
| Testability and acceptance criteria |  | compressed baseline; score reset |
| Risk coverage |  | compressed baseline; score reset |
| Recovery and observability |  | compressed baseline; score reset |
| Scope control for v1 |  | compressed baseline; score reset |

Decision: baseline
Reason: Compressed baseline for {phase_label}; not eligible for future compression.
"""


def compression_template(
    project_root: Path,
    track: str,
    phase_number: int,
    compressed_version: str,
    source_version: str,
    batch_size: int = BATCH_SIZE,
) -> str:
    current_root = track_root(project_root, track)
    batch_size = normalize_batch_size(batch_size)
    candidates = open_iteration_version_dirs(current_root)
    candidate_lines = "\n".join(f"- {candidate.name}" for candidate in candidates) or "- none"
    phase_label = phase_summary_label(phase_number)
    return f"""# Compression Report

Track: {normalize_track(track)}
Phase: {phase_label}
Compressed version: {compressed_version}
Source version: {source_version}
Date: {utc_now()}

## Candidate Window

{candidate_lines}

## Evaluator Verdict

- Selected source version: {source_version}
- Rationale:

## Composite Rules

- The compressed `requirement.md` and `design.md` are the canonical usable baseline for the next big round.
- Keep only rules that are internally consistent across requirements, design, data models, state machines, events, metrics, and tests.
- Remove or explicitly defer any candidate idea that lacks a complete schema, state machine, acceptance criterion, or recovery path.

## Evolution Explanation

- This compression condenses the completed round window into one baseline reset.
- Explain which capabilities evolved, which rejected ideas were intentionally excluded, and why the result is safer than carrying the whole candidate window forward.

## Compression Quality Gate

- Requirement/design consistency checked:
- No unresolved contradiction inherited:
- v1 scope boundary checked:
- Acceptance and recovery behavior checked:
- Next-round hypotheses separated from baseline commitments:

## Synthesis Notes

- 

## Excluded Ideas

- 

## Resume Packet

- Start the next batch from `{compressed_version}`.
- Treat `{compressed_version}` as a baseline reset; do not score future retained versions against pre-compression scores.
- Do not include `{compressed_version}` in future compression candidate windows.
"""


def version_dir_by_name(track_root_path: Path, label: str) -> Path:
    candidate = track_root_path / label
    if not candidate.is_dir() or version_number(candidate) is None:
        raise SystemExit(f"Unknown version for compression source: {label}")
    return candidate


def create_compression(
    project_root: Path,
    track: str,
    source_version: str,
    batch_size: int = BATCH_SIZE,
    *,
    keep_process: bool = False,
) -> Path:
    current_root = track_root(project_root, track)
    batch_size = normalize_batch_size(batch_size)

    integrity_issues = track_artifact_issues(project_root, current_root)
    if integrity_issues:
        preview = "; ".join(integrity_issues[:3])
        extra = "" if len(integrity_issues) <= 3 else f"; ... {len(integrity_issues) - 3} more"
        raise SystemExit(
            f"track '{normalize_track(track)}' has unresolved verification issues before compression: "
            f"{preview}{extra}"
        )

    due_phase_summary = phase_summary_due_label(current_root, batch_size)
    if due_phase_summary is not None:
        raise SystemExit(
            f"phase summary due for {due_phase_summary}; run phase-summary before compression"
        )

    missing = missing_compressions(current_root, batch_size)
    if not missing:
        raise SystemExit(f"No compression is due for track '{normalize_track(track)}'")
    phase_number = missing[0]
    phase_label = phase_summary_label(phase_number)
    candidate_versions = open_iteration_version_dirs(current_root)
    candidate_labels = {candidate.name for candidate in candidate_versions}
    source = version_dir_by_name(current_root, source_version)
    if is_baseline_version(source):
        raise SystemExit(f"Compressed source cannot be compressed again: {source.name}")
    if source.name == INITIAL_LABEL and phase_number != 1:
        raise SystemExit(f"Initial baseline can only be used as a conservative fallback in phase-001")
    if source.name != INITIAL_LABEL and source.name not in candidate_labels:
        raise SystemExit(
            f"Compression source {source.name} is outside the current candidate window for {phase_label}"
        )
    if decision_from_scorecard(source) == "draft":
        raise SystemExit(f"Compression source {source.name} lacks a valid scorecard decision")

    # Baselines are numbered by batch / phase index, not by cumulative
    # iteration count. After cleanup, the surviving directories are
    # initial-v000, baseline-v001 (batch 1), baseline-v002 (batch 2), ...
    # which makes the timeline of stable releases readable at a glance.
    # The state prefix (`initial-` / `baseline-`) leads so directory listings
    # group naturally; the version suffix carries the batch number.
    new_label = f"{BASELINE_LABEL_PREFIX}{phase_number:03d}"
    destination = current_root / new_label
    if destination.exists():
        raise SystemExit(f"Baseline version already exists: {destination}")

    copy_doc_set(source, destination)
    ensure_support_files(destination, new_label, source.name, initial=True)
    write_cross_reference(project_root, track, destination, source)
    (destination / "scorecard.md").write_text(
        compressed_scorecard_template(new_label, source.name, phase_label)
    )
    (destination / "compression.md").write_text(
        compression_template(project_root, track, phase_number, new_label, source.name, batch_size)
    )

    # Synthesis is complete: the baseline now carries the consolidated state of
    # this phase. Remove or archive the per-iteration process directories of the
    # just-closed phase. The synthesis source itself is included because its docs
    # were already copied into the new baseline. Archived process versions live
    # outside the active track root so the next phase can restart at v001.
    cleaned: list[str] = []
    if keep_process:
        archive_root = current_root / "process-artifacts" / phase_label
        archive_root.mkdir(parents=True, exist_ok=True)
        for victim in candidate_versions:
            archived = archive_root / victim.name
            if archived.exists():
                raise SystemExit(f"Archived process version already exists: {archived}")
            shutil.move(str(victim), str(archived))
            cleaned.append(victim.name)
    else:
        for victim in candidate_versions:
            shutil.rmtree(victim)
            cleaned.append(victim.name)

    update_track_state(project_root, track, new_label, source.name, batch_size)
    update_track_index(project_root, track, batch_size)
    return destination


def next_version(project_root: Path, track: str, batch_size: int = BATCH_SIZE) -> Path:
    current_root = track_root(project_root, track)
    batch_size = normalize_batch_size(batch_size)
    if not version_dirs(current_root):
        init(project_root, track, batch_size=batch_size)
    versions = version_dirs(current_root)
    integrity_issues = track_artifact_issues(project_root, current_root)
    if integrity_issues:
        preview = "; ".join(integrity_issues[:3])
        extra = "" if len(integrity_issues) <= 3 else f"; ... {len(integrity_issues) - 3} more"
        raise SystemExit(
            f"track '{normalize_track(track)}' has unresolved verification issues before next: "
            f"{preview}{extra}"
        )
    latest = versions[-1] if versions else None
    if latest is not None and not is_initial_version(latest):
        latest_decision = decision_from_scorecard(latest)
        if latest_decision == "draft":
            sc = latest / "scorecard.md"
            if not sc.is_file():
                raise SystemExit(f"latest version {latest.name} is awaiting critic scorecard.md")
            raise SystemExit(f"latest version {latest.name} scorecard.md missing valid 'Decision:' line")
    due = phase_summary_due_label(current_root, batch_size)
    if due is not None:
        raise SystemExit(
            f"phase summary due for {due}; run phase-summary before starting the next batch"
        )
    compression_due = compression_due_label(current_root, batch_size)
    if compression_due is not None:
        raise SystemExit(
            f"compression due for {compression_due}; run compress before starting the next batch"
        )
    base = latest_retained_dir(current_root)
    if base is None:
        raise SystemExit(f"No retained baseline exists for track: {track}")
    new_label = next_version_label(current_root)
    destination = current_root / new_label
    if destination.exists():
        raise SystemExit(f"Next version already exists: {destination}")
    copy_doc_set(base, destination)
    ensure_support_files(destination, new_label, base.name, initial=False)
    write_cross_reference(project_root, track, destination, base)
    update_track_state(project_root, track, new_label, base.name, batch_size)
    update_track_index(project_root, track, batch_size)
    return destination


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def skill_sync_issues(project_root: Path) -> list[str]:
    issues: list[str] = []
    base = project_root / SKILL_PATHS[0]
    other = project_root / SKILL_PATHS[1]
    if not base.is_dir() or not other.is_dir():
        issues.append(f"missing skill directory: {base if not base.is_dir() else other}")
        return issues
    for relative in SKILL_FILES:
        a = base / relative
        b = other / relative
        if not a.is_file():
            issues.append(f"missing in {SKILL_PATHS[0]}: {relative}")
            continue
        if not b.is_file():
            issues.append(f"missing in {SKILL_PATHS[1]}: {relative}")
            continue
        if file_sha256(a) != file_sha256(b):
            issues.append(f"skill copy drift: {relative}")
    return issues


def verify_track(project_root: Path, track: str, batch_size: int = BATCH_SIZE) -> dict:
    current_root = track_root(project_root, track)
    batch_size = normalize_batch_size(batch_size)
    versions = version_dirs(current_root)
    issues = track_artifact_issues(project_root, current_root)

    issues.extend(phase_summary_issues(current_root, batch_size))
    issues.extend(compression_issues(current_root, batch_size))
    issues.extend(guidance_issues(project_root, track, batch_size))

    latest = versions[-1] if versions else None

    sync_issues = skill_sync_issues(project_root)
    issues.extend(sync_issues)
    guidance = current_guidance_path(project_root, track, batch_size)

    report = {
        "track": normalize_track(track),
        "trackRoot": str(current_root),
        "versions": [
            {
                "version": directory.name,
                "decision": decision_from_scorecard(directory),
                "scores": scores_from_scorecard(directory),
            }
            for directory in versions
        ],
        "latestVersion": latest.name if latest else None,
        "batchSize": batch_size,
        "completedIterations": completed_iteration_count(current_root),
        "closedIterations": closed_iteration_count(current_root),
        "completedPhases": completed_phase_count(current_root),
        "currentBatch": current_batch_number(current_root, batch_size),
        "iterationsInCurrentBatch": iterations_in_current_batch(current_root, batch_size),
        "guidancePhase": phase_summary_label(current_phase_number(current_root)),
        "guidancePath": str(guidance) if guidance.is_file() else None,
        "guidancePresent": guidance.is_file(),
        "phaseSummaryDue": phase_summary_due_label(current_root, batch_size),
        "compressionDue": compression_due_label(current_root, batch_size),
        "consecutiveRejected": consecutive_rejected(current_root),
        "consecutiveFlatRetained": consecutive_flat_retained(current_root),
        "skillCopyDrift": sync_issues,
        "issues": issues,
        "ok": not issues,
    }
    return report


def status(project_root: Path, batch_size: int = BATCH_SIZE) -> None:
    """Read-only cross-track snapshot. Does not write any file. Each track owns
    its own index.md / state.json; this command merely reports what it sees."""
    batch_size = normalize_batch_size(batch_size)
    def track_status(track: str) -> dict:
        root = track_root(project_root, track)
        guidance = current_guidance_path(project_root, track, batch_size)
        return {
            "root": str(root),
            "versions": [
                {
                    "version": path.name,
                    "decision": decision_from_scorecard(path),
                    "scores": scores_from_scorecard(path),
                }
                for path in version_dirs(root)
            ],
            "latestRetainedVersion": latest_retained_dir(root).name
            if latest_retained_dir(root)
            else None,
            "completedIterations": completed_iteration_count(root),
            "closedIterations": closed_iteration_count(root),
            "completedPhases": completed_phase_count(root),
            "currentBatch": current_batch_number(root, batch_size),
            "iterationsInCurrentBatch": iterations_in_current_batch(root, batch_size),
            "guidancePhase": phase_summary_label(current_phase_number(root)),
            "guidancePath": str(guidance.relative_to(project_root)) if guidance.is_file() else None,
            "guidancePresent": guidance.is_file(),
            "phaseSummaryDue": phase_summary_due_label(root, batch_size),
            "compressionDue": compression_due_label(root, batch_size),
            "phaseSummaries": [
                str(path.relative_to(project_root))
                for path in phase_summary_dirs(root)
            ],
            "compressedVersions": [
                str(path.relative_to(project_root))
                for path in version_dirs(root)
                if is_baseline_version(path)
            ],
        }

    payload = {
        "projectRoot": str(project_root),
        "autoresearchRoot": str(autoresearch_root(project_root)),
        "batchSize": batch_size,
        "guidanceRoot": str(guidance_root(project_root)),
        "tracks": {track: track_status(track) for track in TRACKS},
        "strayRootVersions": [
            {
                "version": path.name,
                "decision": decision_from_scorecard(path),
                "scores": scores_from_scorecard(path),
            }
            for path in version_dirs(autoresearch_root(project_root))
        ],
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "command",
        choices=("init", "init-pair", "next", "status", "verify", "index", "phase-summary", "compress"),
    )
    parser.add_argument("--root", default=".", help="Project root or any path inside the project")
    parser.add_argument(
        "--track",
        default=None,
        help="Iteration track: codex or claude-code. Required for init, next, verify, index, phase-summary.",
    )
    parser.add_argument("--source", help="Optional source directory containing requirement.md and design.md")
    parser.add_argument(
        "--source-version",
        help="Evaluator-selected non-compressed version to seed a compressed baseline.",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=BATCH_SIZE,
        help="Iterations per phase summary batch. Defaults to 10 when not specified in the launch prompt.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Used by init: recreate the origin baseline (initial-vNNN) even if it already has files. Refused by default.",
    )
    parser.add_argument(
        "--keep-process",
        action="store_true",
        help=(
            "Used by compress: archive the per-iteration process versions of the closing batch "
            "under process-artifacts/phase-NNN instead of removing them. Default behaviour cleans "
            "them since the synthesized baseline already carries the consolidated state."
        ),
    )
    args = parser.parse_args()

    project_root = find_project_root(Path(args.root))
    batch_size = normalize_batch_size(args.batch_size)

    if args.command in ("init", "next", "verify", "index", "phase-summary", "compress"):
        if not args.track:
            raise SystemExit(
                f"--track is required for '{args.command}'. "
                f"Use one of: {', '.join(TRACKS)}. No default is provided to prevent silent track misrouting."
            )
        track = normalize_track(args.track)

    if args.command == "init":
        print(init(project_root, track, args.source, force=args.force, batch_size=batch_size))
    elif args.command == "init-pair":
        print(json.dumps(init_pair(project_root, args.source, force=args.force, batch_size=batch_size), ensure_ascii=False, indent=2))
    elif args.command == "next":
        print(next_version(project_root, track, batch_size=batch_size))
    elif args.command == "verify":
        report = verify_track(project_root, track, batch_size=batch_size)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        if not report["ok"]:
            sys.exit(1)
    elif args.command == "index":
        update_track_index(project_root, track, batch_size=batch_size)
        print(track_root(project_root, track) / "index.md")
    elif args.command == "phase-summary":
        print(create_phase_summary(project_root, track, batch_size=batch_size))
    elif args.command == "compress":
        keep_process_flag = bool(getattr(args, "keep_process", False))
        if not args.source_version:
            raise SystemExit("--source-version is required for 'compress'")
        print(create_compression(project_root, track, args.source_version, batch_size=batch_size, keep_process=keep_process_flag))
    else:
        status(project_root, batch_size=batch_size)


if __name__ == "__main__":
    main()
