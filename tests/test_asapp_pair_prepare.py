"""Verify immutable guidance selection and separation of paired trial inputs."""

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location(
    "asapp_pair_prepare", Path(__file__).resolve().parents[1] / "scripts/asapp-prepare-pair.py"
)
pair = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pair)


class PairPreparationTests(unittest.TestCase):
    def guidance(self, root, revision, prefix):
        return {"SKILL.md": f"# Guidance from {revision}/{prefix}\n".encode()}

    def test_pair_has_equal_inputs_and_only_b_has_external_guidance(self):
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary) / "pair"
            with patch.object(pair, "skill_files", side_effect=self.guidance):
                manifest = pair.prepare(destination, "N2", Path(temporary), 2)
            self.assertEqual(manifest["dispatch_order"], ["b", "a"])
            self.assertEqual(manifest["conditions"]["a"]["fixture_inputs"],
                             manifest["conditions"]["b"]["fixture_inputs"])
            self.assertTrue((destination / "b/guidance/msbuild/SKILL.md").is_file())
            self.assertFalse((destination / "a/guidance/msbuild").exists())
            for condition in ("a", "b"):
                for relative, expected in manifest["conditions"][condition]["guidance_sha256"].items():
                    self.assertEqual(pair.fixture.digest(destination / condition / relative), expected)
            self.assertEqual(json.loads((destination / "pair-manifest.json").read_text()), manifest)

    def test_existing_pair_is_preserved(self):
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary)
            sentinel = destination / "user.txt"
            sentinel.write_text("preserve")
            with patch.object(pair, "skill_files", side_effect=self.guidance):
                with self.assertRaises(FileExistsError):
                    pair.prepare(destination, "N2", destination, 1)
            self.assertEqual(sentinel.read_text(), "preserve")
            self.assertEqual(list(destination.iterdir()), [sentinel])

    def test_repository_output_and_invalid_replica_are_rejected(self):
        with patch.object(pair, "skill_files") as reader:
            for destination, replica in [(pair.REPO / "never-created", 1), (Path("unused"), 0)]:
                with self.assertRaises(ValueError):
                    pair.prepare(destination, "N2", pair.REPO, replica)
        reader.assert_not_called()

    def test_executable_or_script_guidance_is_not_materialized(self):
        for mode, name in [("100755", "SKILL.md"), ("100644", "install.py"), ("120000", "SKILL.md")]:
            listing = f"{mode} blob abc\tskills/example/{name}\n".encode()
            with patch.object(pair, "git", return_value=listing):
                with self.assertRaises(ValueError):
                    pair.skill_files(pair.REPO, pair.BASELINE, "skills/example")

    def test_missing_entry_point_is_not_silently_accepted(self):
        with patch.object(pair, "git", return_value=b""):
            with self.assertRaises(ValueError):
                pair.skill_files(pair.REPO, pair.BASELINE, "skills/absent")

    def test_pinned_repository_source_is_read_from_git_not_worktree(self):
        files = pair.skill_files(pair.REPO, pair.BASELINE, "skills/unit-test-generation")
        self.assertIn("SKILL.md", files)
        self.assertIn(b"name: unit-test-generation", files["SKILL.md"])

    def test_mismatched_fixture_pair_gets_no_valid_manifest(self):
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary) / "pair"
            original_create = pair.fixture.create_fixture
            def create(path, scenario):
                result = original_create(path, scenario)
                if path.name == "b":
                    result["sdk"] = "unexpected"
                return result
            with patch.object(pair, "skill_files", side_effect=self.guidance), \
                    patch.object(pair.fixture, "create_fixture", side_effect=create):
                with self.assertRaises(RuntimeError):
                    pair.prepare(destination, "N2", Path(temporary), 1)
            self.assertFalse((destination / "pair-manifest.json").exists())


if __name__ == "__main__":
    unittest.main()
