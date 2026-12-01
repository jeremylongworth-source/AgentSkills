"""Native-process failures must stop PowerShell validation and release checks."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
HOST = shutil.which("pwsh") or shutil.which("powershell.exe")
VALIDATORS = ["validate-skill-files.py", "validate-skillsets.py", "validate-scenarios.py", "validate-docs.py"]


@unittest.skipUnless(HOST, "PowerShell host unavailable")
class FailurePropagationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.addCleanup(self.temporary.cleanup)
        (self.root / "scripts").mkdir()
        (self.root / "skills").mkdir()


    def run_script(self, name, *args):
        command = [HOST, "-NoProfile"]

        if sys.platform == "win32":
            command.extend(["-ExecutionPolicy", "Bypass"])

        command.extend([
            "-File",
            str(REPO / "scripts" / name),
            "-RepoRoot",
            str(self.root),
            *map(str, args),
        ])

        return subprocess.run(
            command,
            cwd=self.root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )


    def validators(self, failing=None):
        for name in VALIDATORS:
            (self.root / "scripts" / name).write_text(
                f"print('ran:{name}')\nraise SystemExit({7 if name == failing else 0})\n")

    def check_validator_failure(self, failing):
        self.validators(failing)
        result = self.run_script("validate-skills.ps1", "-Validator", self.root / "absent.py")
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("ran:" + failing, result.stdout)
        for later in VALIDATORS[VALIDATORS.index(failing) + 1:]:
            self.assertNotIn("ran:" + later, result.stdout)

    def test_skill_file_failure_stops_following_validators(self):
        self.check_validator_failure(VALIDATORS[0])

    def test_skillset_failure_stops_following_validators(self):
        self.check_validator_failure(VALIDATORS[1])

    def test_scenario_failure_stops_documentation_validator(self):
        self.check_validator_failure(VALIDATORS[2])

    def test_documentation_failure_is_nonzero(self):
        self.check_validator_failure(VALIDATORS[3])

    def test_external_validator_failure_is_not_discarded(self):
        self.validators()
        (self.root / "skills/demo").mkdir()
        validator = self.root / "external.py"
        validator.write_text("raise SystemExit(9)\n")
        result = self.run_script("validate-skills.ps1", "-Validator", validator)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("ran:" + VALIDATORS[0], result.stdout)

    def git_init(self):
        subprocess.run(["git", "init", "--quiet", str(self.root)], check=True, capture_output=True)

    def test_child_powershell_failure_stops_release_check(self):
        self.git_init()
        (self.root / "scripts/validate-skills.ps1").write_text("Write-Host 'injected validation failure'\nexit 7\n")
        result = self.run_script("release-check.ps1", "-SkipPublishDryRun")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("injected validation failure", result.stdout)
        self.assertNotIn("ok: skill and skillset validation", result.stdout)
        self.assertNotIn("Release check complete.", result.stdout)

    def test_git_failure_stops_before_validation(self):
        (self.root / "scripts/validate-skills.ps1").write_text("Write-Host 'must not run'\n")
        result = self.run_script("release-check.ps1", "-SkipPublishDryRun")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("must not run", result.stdout)
        self.assertNotIn("ok: git diff whitespace", result.stdout)

    def ready_release_fixture(self):
        self.git_init()
        (self.root / "skillsets").mkdir()
        (self.root / "tests").mkdir()

        for name in [
            "validate-skills.ps1",
            "install-skillset.ps1",
            "test-fresh-codex-home.ps1",
            "list-skillsets.ps1",
        ]:
            (self.root / "scripts" / name).write_text(
                "exit 0\n",
                encoding="utf-8",
            )

        for name in [
            "test_install_skillset.py",
            "test_pmgate_repository.py",
            "test_pmgate_portfolio_audit.py",
            "test_release_check.py",
        ]:
            (self.root / "tests" / name).write_text(
                "raise SystemExit(0)\n",
                encoding="utf-8",
            )

        (self.root / "tests/test_asapp_fake.py").write_text(
            "import unittest\n"
            "class FakeGate(unittest.TestCase):\n"
            "    def test_ready(self):\n"
            "        self.assertTrue(True)\n",
            encoding="utf-8",
        )

    def test_publish_dry_run_failure_cannot_print_completion(self):
        self.ready_release_fixture()
        # Python acts as a fake native GitHub CLI.
        result = self.run_script(
            "release-check.ps1",
            "-GhPath",
            sys.executable,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn(
            "==> gh skill publish dry run",
            result.stdout,
            result.stderr,
        )
        self.assertNotIn(
            "Release check complete.",
            result.stdout,
        )

    def test_no_origin_continues_without_funding_gate(self):
        self.ready_release_fixture()
        result = self.run_script("release-check.ps1", "-SkipPublishDryRun")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("==> PMGate GitHub funding configuration", result.stdout)
        self.assertIn("Release check complete.", result.stdout)

    def test_external_fork_skips_funding_gate(self):
        self.ready_release_fixture()
        subprocess.run(["git", "-C", str(self.root), "remote", "add", "origin",
                        "https://github.com/example/AgentSkills.git"], check=True)
        result = self.run_script("release-check.ps1", "-SkipPublishDryRun")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("==> PMGate GitHub funding configuration", result.stdout)

    def test_canonical_funding_failure_stops_release(self):
        self.git_init()
        subprocess.run(["git", "-C", str(self.root), "remote", "add", "origin",
                        "https://github.com/jeremylongworth-source/AgentSkills.git"], check=True)
        (self.root / "scripts/validate-github-funding.ps1").write_text(
            "Write-Host 'injected funding failure'\nexit 7\n", encoding="utf-8")
        result = self.run_script("release-check.ps1", "-SkipPublishDryRun")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("injected funding failure", result.stdout, result.stderr)
        self.assertNotIn("==> skill and skillset validation", result.stdout)

    def test_worktree_local_path_blocks_release(self):
        self.ready_release_fixture()
        (self.root / "notes.md").write_text("C:" + "/" + "Users/example/private\n", encoding="utf-8")
        result = self.run_script("release-check.ps1", "-SkipPublishDryRun")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("local path scan found matches", result.stderr)
        self.assertNotIn("Release check complete.", result.stdout)

    def test_staged_local_path_blocks_release(self):
        self.ready_release_fixture()
        path = self.root / "notes.md"
        path.write_text("D:" + "/OpenApps/private\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.root), "add", "notes.md"], check=True)
        path.write_text("sanitized\n", encoding="utf-8")
        result = self.run_script("release-check.ps1", "-SkipPublishDryRun")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("local path scan found matches in the index", result.stderr)
        self.assertNotIn("Release check complete.", result.stdout)


if __name__ == "__main__":
    unittest.main()
