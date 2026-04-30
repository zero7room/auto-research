#!/usr/bin/env python3
"""Regression tests for prepare_iteration.py."""

from __future__ import annotations

import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("prepare_iteration.py")
spec = importlib.util.spec_from_file_location("prepare_iteration", SCRIPT)
prepare_iteration = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(prepare_iteration)


class PrepareIterationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="autoresearch-test-"))
        (self.tmp / "requirement.md").write_text("# root requirement\n")
        (self.tmp / "design.md").write_text("# root design\n")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    def write_scorecard(
        self,
        version_dir: Path,
        decision: str,
        scores: dict[str, int] | None = None,
    ) -> None:
        values = scores or {dimension: 4 for dimension in prepare_iteration.RUBRIC_DIMENSIONS}
        rows = "\n".join(
            f"| {dimension} | {values[dimension]} | test |"
            for dimension in prepare_iteration.RUBRIC_DIMENSIONS
        )
        (version_dir / "scorecard.md").write_text(
            "# Scorecard\n\n"
            "| Dimension | Score | Notes |\n"
            "| --- | ---: | --- |\n"
            f"{rows}\n\n"
            f"Decision: {decision}\n"
            "Reason: test\n"
        )

    def complete_rejected_iterations(self, count: int, batch_size: int | None = None) -> None:
        initial = prepare_iteration.init(self.tmp, "codex")
        self.write_scorecard(initial, "retained")
        for _ in range(count):
            if batch_size is None:
                version = prepare_iteration.next_version(self.tmp, "codex")
            else:
                version = prepare_iteration.next_version(self.tmp, "codex", batch_size=batch_size)
            self.write_scorecard(version, "rejected")

    def test_next_uses_latest_retained_not_latest_rejected(self) -> None:
        initial = prepare_iteration.init(self.tmp, "codex")
        self.write_scorecard(initial, "retained")
        v001 = prepare_iteration.next_version(self.tmp, "codex")
        (v001 / "requirement.md").write_text("# retained requirement\n")
        self.write_scorecard(v001, "retained")
        v002 = prepare_iteration.next_version(self.tmp, "codex")
        (v002 / "requirement.md").write_text("# rejected requirement\n")
        self.write_scorecard(v002, "rejected")

        v003 = prepare_iteration.next_version(self.tmp, "codex")

        self.assertEqual(v003.name, "v003")
        self.assertEqual((v003 / "requirement.md").read_text(), "# retained requirement\n")
        self.assertIn("Base version: v001", (v003 / "research-log.md").read_text())

    def test_tracks_are_independent(self) -> None:
        codex_initial = prepare_iteration.init(self.tmp, "codex")
        claude_initial = prepare_iteration.init(self.tmp, "claude-code")
        self.write_scorecard(codex_initial, "retained")
        self.write_scorecard(claude_initial, "retained")

        codex_v001 = prepare_iteration.next_version(self.tmp, "codex")
        claude_v001 = prepare_iteration.next_version(self.tmp, "claude-code")

        self.assertEqual(codex_v001.parent.name, "codex")
        self.assertEqual(claude_v001.parent.name, "claude-code")
        self.assertTrue(codex_v001.exists())
        self.assertTrue(claude_v001.exists())

    def test_init_only_creates_requested_track(self) -> None:
        prepare_iteration.init(self.tmp, "codex")

        self.assertTrue((self.tmp / "docs/autoresearch/tracks/codex/initial-v000").exists())
        self.assertFalse((self.tmp / "docs/autoresearch/tracks/claude-code/initial-v000").exists())

    def test_init_pair_creates_both_tracks(self) -> None:
        result = prepare_iteration.init_pair(self.tmp)

        self.assertEqual(set(result.keys()), {"codex", "claude-code"})
        self.assertTrue((self.tmp / "docs/autoresearch/tracks/codex/initial-v000").exists())
        self.assertTrue((self.tmp / "docs/autoresearch/tracks/claude-code/initial-v000").exists())

    def test_init_pair_completes_missing_peer_when_one_track_exists(self) -> None:
        existing = prepare_iteration.init(self.tmp, "codex")

        result = prepare_iteration.init_pair(self.tmp)

        self.assertEqual(result["codex"], str(existing))
        self.assertTrue((self.tmp / "docs/autoresearch/tracks/claude-code/initial-v000").exists())

    def test_cross_route_reference_uses_peer_latest_and_floor(self) -> None:
        codex_initial = prepare_iteration.init(self.tmp, "codex")
        claude_initial = prepare_iteration.init(self.tmp, "claude-code")
        self.write_scorecard(codex_initial, "retained")
        self.write_scorecard(claude_initial, "retained")
        codex_v001 = prepare_iteration.next_version(self.tmp, "codex")
        self.write_scorecard(codex_v001, "retained")

        claude_v001 = prepare_iteration.next_version(self.tmp, "claude-code")
        cross_ref = (claude_v001 / "cross-route-reference.md").read_text()

        self.assertIn("Peer latest retained: v001", cross_ref)
        self.assertIn("Peer floor retained: initial-v000", cross_ref)

    def test_init_refuses_to_overwrite_populated_baseline(self) -> None:
        prepare_iteration.init(self.tmp, "codex")
        with self.assertRaises(SystemExit) as ctx:
            prepare_iteration.init(self.tmp, "codex")
        self.assertIn("initial-v000 already populated", str(ctx.exception))

    def test_init_force_overwrite_succeeds(self) -> None:
        prepare_iteration.init(self.tmp, "codex")
        # Should not raise when force=True
        result = prepare_iteration.init(self.tmp, "codex", force=True)
        self.assertEqual(result.name, "initial-v000")

    def test_decision_parser_is_case_and_whitespace_tolerant(self) -> None:
        initial = prepare_iteration.init(self.tmp, "codex")
        self.write_scorecard(initial, "retained")
        v001 = prepare_iteration.next_version(self.tmp, "codex")
        (v001 / "scorecard.md").write_text(
            "# Scorecard\n\n  Decision:   RETAINED  \nReason: caps and spaces\n"
        )
        self.assertEqual(prepare_iteration.decision_from_scorecard(v001), "retained")

    def test_decision_parser_requires_exact_decision_value(self) -> None:
        initial = prepare_iteration.init(self.tmp, "codex")
        self.write_scorecard(initial, "retained")
        v001 = prepare_iteration.next_version(self.tmp, "codex")

        self.write_scorecard(v001, "rejected (not retained)")
        self.assertEqual(prepare_iteration.decision_from_scorecard(v001), "draft")

        self.write_scorecard(v001, "not retained")
        self.assertEqual(prepare_iteration.decision_from_scorecard(v001), "draft")

        self.write_scorecard(v001, "rejected")
        self.assertEqual(prepare_iteration.decision_from_scorecard(v001), "rejected")

    def test_consecutive_rejected_counts_trailing_rejects(self) -> None:
        initial = prepare_iteration.init(self.tmp, "codex")
        self.write_scorecard(initial, "retained")
        for _ in range(3):
            ver = prepare_iteration.next_version(self.tmp, "codex")
            self.write_scorecard(ver, "rejected")

        codex_root = prepare_iteration.track_root(self.tmp, "codex")
        self.assertEqual(prepare_iteration.consecutive_rejected(codex_root), 3)

    def test_verify_flags_missing_scorecard_on_latest(self) -> None:
        initial = prepare_iteration.init(self.tmp, "codex")
        self.write_scorecard(initial, "retained")
        v001 = prepare_iteration.next_version(self.tmp, "codex")
        # No scorecard written
        sc = v001 / "scorecard.md"
        if sc.exists():
            sc.unlink()
        report = prepare_iteration.verify_track(self.tmp, "codex")
        self.assertFalse(report["ok"])
        self.assertTrue(
            any("awaiting critic scorecard" in issue for issue in report["issues"]),
            report["issues"],
        )

    def test_verify_flags_missing_scorecard_on_any_nonbaseline_version(self) -> None:
        initial = prepare_iteration.init(self.tmp, "codex")
        self.write_scorecard(initial, "retained")
        v001 = prepare_iteration.next_version(self.tmp, "codex")
        sc = v001 / "scorecard.md"
        if sc.exists():
            sc.unlink()
        v002 = prepare_iteration.track_root(self.tmp, "codex") / "v002"
        shutil.copytree(v001, v002)
        self.write_scorecard(v002, "rejected")

        report = prepare_iteration.verify_track(self.tmp, "codex")

        self.assertFalse(report["ok"])
        self.assertTrue(
            any("v001 is awaiting critic scorecard" in issue for issue in report["issues"]),
            report["issues"],
        )

    def test_next_refuses_when_latest_version_is_still_draft(self) -> None:
        initial = prepare_iteration.init(self.tmp, "codex")
        self.write_scorecard(initial, "retained")
        prepare_iteration.next_version(self.tmp, "codex")

        with self.assertRaises(SystemExit) as ctx:
            prepare_iteration.next_version(self.tmp, "codex")

        self.assertIn("awaiting critic scorecard", str(ctx.exception))

    def test_verify_flags_retained_version_that_violates_score_rule(self) -> None:
        initial = prepare_iteration.init(self.tmp, "codex")
        self.write_scorecard(initial, "retained")
        v001 = prepare_iteration.next_version(self.tmp, "codex")
        self.write_scorecard(v001, "retained", {dim: 4 for dim in prepare_iteration.RUBRIC_DIMENSIONS})
        v002 = prepare_iteration.next_version(self.tmp, "codex")
        scores = {dim: 4 for dim in prepare_iteration.RUBRIC_DIMENSIONS}
        scores["Recovery and observability"] = 3
        scores["Scope control for v1"] = 4
        self.write_scorecard(v002, "retained", scores)

        report = prepare_iteration.verify_track(self.tmp, "codex")

        self.assertFalse(report["ok"])
        self.assertTrue(
            any("retained but no rubric dimension improved" in issue for issue in report["issues"]),
            report["issues"],
        )

    def test_next_refuses_when_retained_history_violates_score_rule(self) -> None:
        initial = prepare_iteration.init(self.tmp, "codex")
        self.write_scorecard(initial, "retained")
        v001 = prepare_iteration.next_version(self.tmp, "codex")
        self.write_scorecard(v001, "retained", {dim: 4 for dim in prepare_iteration.RUBRIC_DIMENSIONS})
        v002 = prepare_iteration.next_version(self.tmp, "codex")
        self.write_scorecard(v002, "retained", {dim: 4 for dim in prepare_iteration.RUBRIC_DIMENSIONS})

        with self.assertRaises(SystemExit) as ctx:
            prepare_iteration.next_version(self.tmp, "codex")

        self.assertIn("retained but no rubric dimension improved", str(ctx.exception))

    def test_index_refreshes_state_after_critic_scorecard(self) -> None:
        initial = prepare_iteration.init(self.tmp, "codex")
        self.write_scorecard(initial, "retained")
        v001 = prepare_iteration.next_version(self.tmp, "codex")
        self.write_scorecard(v001, "retained")

        prepare_iteration.update_track_index(self.tmp, "codex")

        state = (prepare_iteration.track_root(self.tmp, "codex") / "state.json").read_text()
        self.assertIn('"latestRetainedVersion": "v001"', state)

    def test_next_refuses_after_ten_iterations_without_phase_summary(self) -> None:
        self.complete_rejected_iterations(10)

        with self.assertRaises(SystemExit) as ctx:
            prepare_iteration.next_version(self.tmp, "codex")

        self.assertIn("phase summary due", str(ctx.exception))

    def test_phase_summary_requires_compression_before_next_batch(self) -> None:
        self.complete_rejected_iterations(10)

        summary = prepare_iteration.create_phase_summary(self.tmp, "codex")

        self.assertEqual(summary.name, "phase-001.md")
        with self.assertRaises(SystemExit) as ctx:
            prepare_iteration.next_version(self.tmp, "codex")

        self.assertIn("compression due", str(ctx.exception))

    def test_compression_allows_next_batch_from_compressed_baseline(self) -> None:
        self.complete_rejected_iterations(10)
        prepare_iteration.create_phase_summary(self.tmp, "codex")

        compressed = prepare_iteration.create_compression(
            self.tmp, "codex", "initial-v000"
        )
        next_version = prepare_iteration.next_version(self.tmp, "codex")

        self.assertEqual(compressed.name, "baseline-v001")
        # Ordinary process labels reset at each new phase. The compressed
        # baseline records the closed candidate window, so the next phase can
        # start over at v001 without losing the audit summary.
        self.assertEqual(next_version.name, "v001")
        self.assertEqual((compressed / "scorecard.md").read_text().count("Decision: baseline"), 1)
        self.assertIn("Base version: baseline-v001", (next_version / "research-log.md").read_text())

    def test_second_batch_after_cleanup_uses_next_phase_for_custom_batch_size(self) -> None:
        self.complete_rejected_iterations(3, batch_size=3)
        prepare_iteration.create_phase_summary(self.tmp, "codex", batch_size=3)
        prepare_iteration.create_compression(
            self.tmp, "codex", "initial-v000", batch_size=3
        )

        created = []
        for _ in range(3):
            version = prepare_iteration.next_version(self.tmp, "codex", batch_size=3)
            created.append(version.name)
            self.write_scorecard(version, "rejected")

        report = prepare_iteration.verify_track(self.tmp, "codex", batch_size=3)
        summary = prepare_iteration.create_phase_summary(self.tmp, "codex", batch_size=3)

        self.assertEqual(created, ["v001", "v002", "v003"])
        self.assertFalse(report["ok"])
        self.assertEqual(report["currentBatch"], 2)
        self.assertEqual(report["iterationsInCurrentBatch"], 3)
        self.assertEqual(report["phaseSummaryDue"], "phase-002")
        self.assertTrue(
            any("phase summary due for phase-002" in issue for issue in report["issues"]),
            report["issues"],
        )
        self.assertEqual(summary.name, "phase-002.md")
        self.assertIn("Covered versions: v001-v003", summary.read_text())

    def test_compression_report_contains_evolution_and_quality_gate(self) -> None:
        self.complete_rejected_iterations(10)
        prepare_iteration.create_phase_summary(self.tmp, "codex")

        compressed = prepare_iteration.create_compression(self.tmp, "codex", "initial-v000")
        report = (compressed / "compression.md").read_text()

        self.assertIn("## Composite Rules", report)
        self.assertIn("## Evolution Explanation", report)
        self.assertIn("## Compression Quality Gate", report)

    def test_verify_flags_compression_report_missing_required_heading(self) -> None:
        self.complete_rejected_iterations(10)
        prepare_iteration.create_phase_summary(self.tmp, "codex")
        compressed = prepare_iteration.create_compression(self.tmp, "codex", "initial-v000")
        report = (compressed / "compression.md").read_text()
        (compressed / "compression.md").write_text(
            report.replace("## Evolution Explanation\n\n", "")
        )

        verify = prepare_iteration.verify_track(self.tmp, "codex")

        self.assertFalse(verify["ok"])
        self.assertTrue(
            any("missing heading: ## Evolution Explanation" in issue for issue in verify["issues"]),
            verify["issues"],
        )

    def test_verify_flags_missing_phase_summary_for_completed_batch(self) -> None:
        self.complete_rejected_iterations(10)

        report = prepare_iteration.verify_track(self.tmp, "codex")

        self.assertFalse(report["ok"])
        self.assertTrue(
            any("phase summary due for phase-001" in issue for issue in report["issues"]),
            report["issues"],
        )

    def test_phase_summary_template_contains_direction_and_context_reset(self) -> None:
        self.complete_rejected_iterations(10)

        summary = prepare_iteration.create_phase_summary(self.tmp, "codex")
        content = summary.read_text()

        self.assertIn("## Direction For Next Batch", content)
        self.assertIn("## Quality Signals", content)
        self.assertIn("## Context Reset Packet", content)
        self.assertIn("Covered versions: v001-v010", content)

    def test_state_tracks_batch_progress(self) -> None:
        prepare_iteration.init(self.tmp, "codex")

        state = (prepare_iteration.track_root(self.tmp, "codex") / "state.json").read_text()

        self.assertIn('"batchSize": 10', state)
        self.assertIn('"completedIterations": 0', state)
        self.assertIn('"iterationsInCurrentBatch": 0', state)

    def test_missing_phase_guidance_is_allowed_and_reported(self) -> None:
        prepare_iteration.init(self.tmp, "codex")

        report = prepare_iteration.verify_track(self.tmp, "codex")
        track_issues = [i for i in report["issues"] if "skill" not in i.lower()]

        self.assertEqual(track_issues, [], report["issues"])
        self.assertEqual(report["currentBatch"], 1)
        self.assertEqual(report["guidancePhase"], "phase-001")
        self.assertIsNone(report["guidancePath"])
        self.assertFalse(report["guidancePresent"])

    def test_phase_guidance_is_reported_when_present(self) -> None:
        prepare_iteration.init(self.tmp, "codex")
        guidance = self.tmp / "docs/autoresearch/guidance/phase-001.md"
        guidance.parent.mkdir(parents=True)
        guidance.write_text(
            "# User Guidance For Phase 001\n\n"
            "Target baseline: baseline-v001\n\n"
            "## Carry Forward\n\n- keep\n\n"
            "## Priority Focus\n\n- focus\n\n"
            "## Explore But Control Scope\n\n- explore\n\n"
            "## Do Not Do\n\n- avoid\n\n"
            "## Selection Criteria\n\n- select\n\n"
            "## Compression Requirements\n\n- compress\n"
        )

        report = prepare_iteration.verify_track(self.tmp, "codex")
        track_issues = [i for i in report["issues"] if "skill" not in i.lower()]

        self.assertEqual(track_issues, [], report["issues"])
        self.assertEqual(report["guidancePhase"], "phase-001")
        self.assertTrue(report["guidancePresent"])
        self.assertEqual(report["guidancePath"], str(guidance))

    def test_custom_batch_size_blocks_at_requested_count(self) -> None:
        self.complete_rejected_iterations(3, batch_size=3)

        with self.assertRaises(SystemExit) as ctx:
            prepare_iteration.next_version(self.tmp, "codex", batch_size=3)

        self.assertIn("phase summary due", str(ctx.exception))

    def test_custom_batch_size_phase_summary_requires_compression(self) -> None:
        self.complete_rejected_iterations(3, batch_size=3)

        summary = prepare_iteration.create_phase_summary(self.tmp, "codex", batch_size=3)

        self.assertEqual(summary.name, "phase-001.md")
        self.assertIn("Covered versions: v001-v003", summary.read_text())
        with self.assertRaises(SystemExit) as ctx:
            prepare_iteration.next_version(self.tmp, "codex", batch_size=3)
        self.assertIn("compression due", str(ctx.exception))

    def test_compressed_version_is_not_counted_toward_next_batch(self) -> None:
        self.complete_rejected_iterations(3, batch_size=3)
        prepare_iteration.create_phase_summary(self.tmp, "codex", batch_size=3)
        # keep_process=True archives the closing batch's process versions under
        # process-artifacts/phase-NNN. The active track root is still clean, so
        # the next phase can restart its process labels at v001.
        prepare_iteration.create_compression(
            self.tmp, "codex", "initial-v000", batch_size=3, keep_process=True
        )

        created = []
        for _ in range(3):
            version = prepare_iteration.next_version(self.tmp, "codex", batch_size=3)
            created.append(version.name)
            self.write_scorecard(version, "rejected")

        report = prepare_iteration.verify_track(self.tmp, "codex", batch_size=3)

        self.assertFalse(report["ok"])
        self.assertEqual(created, ["v001", "v002", "v003"])
        self.assertEqual(report["completedIterations"], 3)
        self.assertEqual(report["closedIterations"], 3)
        self.assertEqual(report["currentBatch"], 2)
        archive = prepare_iteration.track_root(self.tmp, "codex") / "process-artifacts/phase-001"
        self.assertEqual(sorted(p.name for p in archive.iterdir()), ["v001", "v002", "v003"])
        self.assertTrue(
            any("phase summary due for phase-002" in issue for issue in report["issues"]),
            report["issues"],
        )

    def test_compress_cleans_process_versions_by_default(self) -> None:
        self.complete_rejected_iterations(3, batch_size=3)
        prepare_iteration.create_phase_summary(self.tmp, "codex", batch_size=3)

        baseline = prepare_iteration.create_compression(
            self.tmp, "codex", "initial-v000", batch_size=3
        )

        codex_root = prepare_iteration.track_root(self.tmp, "codex")
        # Process versions of the closed batch are gone; baseline + origin remain.
        remaining = sorted(
            p.name
            for p in codex_root.iterdir()
            if p.is_dir() and (p.name.startswith("v") or p.name.startswith("initial-") or p.name.startswith("baseline-"))
        )
        self.assertEqual(remaining, sorted(["initial-v000", baseline.name]))
        # Baselines are numbered by batch index (phase 1 → baseline-v001),
        # not by cumulative iteration count.
        self.assertEqual(baseline.name, "baseline-v001")

        report = prepare_iteration.verify_track(self.tmp, "codex", batch_size=3)
        # iteration count in current (open) phase is 0 after cleanup.
        self.assertEqual(report["completedIterations"], 0)

    def test_verify_passes_after_critic_writes_decision(self) -> None:
        initial = prepare_iteration.init(self.tmp, "codex")
        self.write_scorecard(initial, "retained")
        v001 = prepare_iteration.next_version(self.tmp, "codex")
        self.write_scorecard(v001, "retained")
        report = prepare_iteration.verify_track(self.tmp, "codex")
        # Track-local checks should pass; skill-copy drift only matters if both
        # skill dirs exist in the test root, which they don't for this fixture.
        track_issues = [i for i in report["issues"] if "skill" not in i.lower()]
        self.assertEqual(track_issues, [], track_issues)


if __name__ == "__main__":
    unittest.main()
