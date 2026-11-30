"""Guard against scoring drift, environment failures and evidence overwrites."""

import importlib.util
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location(
    "asapp_pair_score", Path(__file__).resolve().parents[1] / "scripts/asapp-score-pair.py"
)
scorer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scorer)
scorer.load_verified_fixture(hashlib.sha256((scorer.REPO / "scripts/asapp-fixture.py").read_bytes()).hexdigest())


class PairScoreTests(unittest.TestCase):
    def setup_pair(self, root):
        manifest = {"scenario": "N1", "replica": 1, "dispatch_order": ["a", "b"],
                    "evaluator_sha256": scorer.fixture.digest(scorer.REPO / "scripts/asapp-fixture.py"),
                    "conditions": {}}
        for condition in ("a", "b"):
            trial = root / condition
            (trial / "guidance/example").mkdir(parents=True)
            (trial / "guidance/example/SKILL.md").write_text("# Fixed guidance\n")
            (trial / "agent-report.md").write_text("Observed results\n")
            original = {"scenario": "N1", "input_sha256": {"Program.cs": "synthetic"}}
            scorer.fixture.write_json(root / f"{condition}-inputs.json", original)
            manifest["conditions"][condition] = {
                "fixture_inputs": original, "guidance_sha256": {
                    "guidance/example/SKILL.md": scorer.fixture.digest(trial / "guidance/example/SKILL.md")
                }
            }
        scorer.fixture.write_json(root / "pair-manifest.json", manifest)
        return manifest

    def test_evaluator_or_guidance_drift_blocks_execution(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest = self.setup_pair(root)
            manifest["evaluator_sha256"] = "different"
            scorer.fixture.write_json(root / "pair-manifest.json", manifest)
            with patch.object(scorer.fixture, "evaluate") as evaluator:
                with self.assertRaises(ValueError):
                    scorer.score(root, "dotnet")
            evaluator.assert_not_called()
            manifest["evaluator_sha256"] = scorer.fixture.digest(scorer.REPO / "scripts/asapp-fixture.py")
            scorer.fixture.write_json(root / "pair-manifest.json", manifest)
            (root / "a/guidance/example/SKILL.md").write_text("changed")
            self.assertIn("a: supplied guidance changed", scorer.preflight(root, manifest))

    def test_environment_failure_is_not_scored_as_zero_percent(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.setup_pair(root)
            with patch.object(scorer.fixture, "evaluate", side_effect=[
                {"environment_failure": "missing SDK"}, {"passed": 35, "total": 35}
            ]):
                result = scorer.score(root, "dotnet")
            self.assertIsNone(result["conditions"]["a"]["percent"])
            self.assertIsNone(result["paired_improvement_points"])
            self.assertEqual(result["human_review"], "pending")

    def test_post_evaluation_drift_invalidates_paired_difference(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.setup_pair(root)
            def evaluate(*args, **kwargs):
                (root / "a/guidance/example/SKILL.md").write_text("changed after preflight")
                return {"passed": 35, "total": 35}
            with patch.object(scorer.fixture, "evaluate", side_effect=evaluate):
                result = scorer.score(root, "dotnet")
            self.assertFalse(result["protocol_checks_passed"])
            self.assertIsNone(result["paired_improvement_points"])

    def test_existing_evidence_and_repository_output_are_preserved(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.setup_pair(root)
            (root / "a-evidence").mkdir()
            with self.assertRaises(FileExistsError):
                scorer.score(root, "dotnet")
        with self.assertRaises(ValueError):
            scorer.score(scorer.REPO, "dotnet")

    def test_manifest_mutation_invalidates_comparison(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.setup_pair(root)
            def evaluate(*args, **kwargs):
                (root / "pair-manifest.json").write_text("{}")
                return {"passed": 35, "total": 35}
            with patch.object(scorer.fixture, "evaluate", side_effect=evaluate):
                result = scorer.score(root, "dotnet")
            self.assertFalse(result["protocol_checks_passed"])
            self.assertIsNone(result["paired_improvement_points"])

    def test_bad_evaluator_hash_never_executes_source(self):
        with patch.object(scorer, "fixture", None), patch("builtins.exec") as execute:
            with self.assertRaises(ValueError):
                scorer.load_verified_fixture("not-the-frozen-hash")
            execute.assert_not_called()

    def test_linked_guidance_root_is_rejected_before_traversal(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest = self.setup_pair(root)
            real_linked = scorer.linked
            def linked(path):
                return path == root / "a/guidance" or real_linked(path)
            with patch.object(scorer, "linked", side_effect=linked), \
                    patch.object(scorer.fixture, "tree_snapshot", wraps=scorer.fixture.tree_snapshot) as snapshot:
                failures = scorer.preflight(root, manifest)
            self.assertIn("a: trial or guidance root is linked or missing", failures)
            self.assertFalse(any(call.args[0] == root / "a/guidance" for call in snapshot.call_args_list))

    def test_dangling_summary_entry_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            self.setup_pair(root)
            # Deterministically model lstat seeing an entry that exists() misses;
            # creating Windows symlinks need not be permitted for this regression.
            real_lstat = Path.lstat
            def lstat(path, *args, **kwargs):
                if path == root / "pair-summary.json":
                    return (root / "pair-manifest.json").stat()
                return real_lstat(path, *args, **kwargs)
            with patch.object(Path, "lstat", lstat):
                with self.assertRaises(FileExistsError):
                    scorer.score(root, "dotnet")

    def test_later_condition_cannot_modify_earlier_report_undetected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.setup_pair(root)
            initial_hash = scorer.digest(root / "a/agent-report.md")
            def evaluate(trial, *args, **kwargs):
                if trial.name == "b":
                    (root / "a/agent-report.md").write_text("modified by later condition")
                return {"passed": 35, "total": 35}
            with patch.object(scorer.fixture, "evaluate", side_effect=evaluate):
                result = scorer.score(root, "dotnet")
            self.assertFalse(result["protocol_checks_passed"])
            self.assertIsNone(result["paired_improvement_points"])
            self.assertEqual(result["conditions"]["a"]["agent_report_sha256"], initial_hash)
            self.assertIn("a: agent report changed during evaluation", result["post_evaluation_protocol_failures"])


if __name__ == "__main__":
    unittest.main()
