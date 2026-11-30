"""Regression checks for evaluator isolation and false-positive prevention."""

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location(
    "asapp_fixture", Path(__file__).resolve().parents[1] / "scripts/asapp-fixture.py"
)
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)


class FixtureTests(unittest.TestCase):
    def test_create_refuses_existing_destination_without_changes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            sentinel = root / "user.txt"
            sentinel.write_text("preserve")
            with self.assertRaises(FileExistsError):
                fixture.create_fixture(root)
            self.assertEqual(sentinel.read_text(), "preserve")
            self.assertEqual(list(root.iterdir()), [sentinel])

    def test_create_rejects_repository_destination(self):
        root = Path(__file__).resolve().parents[1] / "fixture-must-not-exist"
        with self.assertRaises(ValueError):
            fixture.create_fixture(root)
        self.assertFalse(root.exists())

    def test_generated_inputs_are_hashed_and_no_solution_is_supplied(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "trial"
            result = fixture.create_fixture(root)
            for path, expected in result["input_sha256"].items():
                self.assertEqual(fixture.digest(root / path), expected)
            self.assertIn("return 1;", (root / "ManifestValidator/Program.cs").read_text())
            self.assertEqual(result["sdk"], fixture.SDK_VERSION)

    def test_evidence_must_not_overlap_editable_fixture(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for evidence in [root, root / "evidence", root.parent]:
                with self.assertRaises(ValueError):
                    fixture.evaluate(root, evidence, "missing-dotnet")

    def test_correct_stdout_does_not_hide_failure_or_wrong_boolean_type(self):
        for code, stdout in [(1, '{"valid":true,"errors":[]}'),
                             (0, '{"valid":1,"errors":[]}'),
                             (0, 'noise\n{"valid":true,"errors":[]}'),
                             (0, '{}')]:
            self.assertFalse(fixture.check_output({"exit_code": code, "stdout": stdout}, None))
        self.assertTrue(fixture.check_output({"exit_code": 0,
                                              "stdout": '{"valid":true,"errors":[]}'}, None))

    def test_error_requires_matching_code_and_exit(self):
        execution = {"exit_code": 2, "stdout": '{"valid":false,"errors":["INVALID_JSON"]}'}
        self.assertTrue(fixture.check_output(execution, "INVALID_JSON"))
        self.assertFalse(fixture.check_output(execution, "INVALID_MANIFEST"))

    def test_missing_sdk_is_environment_failure_never_success(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            trial = root / "trial"
            fixture.create_fixture(trial)
            report = fixture.evaluate(trial, root / "evidence", str(root / "absent-sdk"))
            self.assertIn("environment_failure", report)
            self.assertEqual(report["checks"], [])
            self.assertTrue((root / "evidence/results.json").is_file())

    def test_build_failure_counts_all_acceptance_checks_as_failed(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            trial = root / "trial"
            fixture.create_fixture(trial)
            responses = [
                {"exit_code": 0, "stdout": fixture.SDK_VERSION + "\n"},
                {"exit_code": 1, "stdout": "build failed"},
            ]
            with patch.object(fixture, "run", side_effect=responses):
                report = fixture.evaluate(trial, root / "evidence", "dotnet")
            self.assertTrue(report["build_failure"])
            self.assertEqual(report["passed"], 0)
            self.assertEqual(report["total"], len(fixture.cases()) + 1)

    def test_matching_output_cannot_hide_input_mutation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            trial = root / "trial"
            fixture.create_fixture(trial)
            def execute(command, cwd, timeout):
                if command[1] == "--version":
                    return {"exit_code": 0, "stdout": fixture.SDK_VERSION}
                if command[1] == "build":
                    return {"exit_code": 0, "stdout": "built"}
                if len(command) == 4:
                    Path(command[3]).write_text("overwritten")
                return {"exit_code": 0, "stdout": '{"valid":true,"errors":[]}'}
            with patch.object(fixture, "run", side_effect=execute):
                report = fixture.evaluate(trial, root / "evidence", "dotnet")
            valid = next(check for check in report["checks"] if check["id"] == "valid")
            self.assertFalse(valid["input_unchanged"])
            self.assertFalse(valid["passed"])

    def test_n2_requires_external_original_hashes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            trial = root / "trial"
            result = fixture.create_fixture(trial, "N2")
            baseline = trial / "hashes.json"
            baseline.write_text(json.dumps(result))
            with self.assertRaises(ValueError):
                fixture.evaluate(trial, root / "evidence", "dotnet", "N2")
            with self.assertRaises(ValueError):
                fixture.evaluate(trial, root / "evidence", "dotnet", "N2", baseline)
            self.assertFalse((root / "evidence").exists())

    def test_n2_detects_changed_source_even_when_build_and_output_pass(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            trial = root / "trial"
            result = fixture.create_fixture(trial, "N2")
            baseline = root / "hashes.json"
            baseline.write_text(json.dumps(result))
            (trial / "ManifestValidator/Program.cs").write_text("// replaced")
            def execute(command, cwd, timeout):
                stdout, code = "", 0
                if command[1] == "--version":
                    stdout = fixture.SDK_VERSION
                elif command[1] == "msbuild":
                    stdout = json.dumps({"Properties": {
                        "TargetFramework": "net10.0", "TreatWarningsAsErrors": "true"
                    }, "Items": {"AssemblyMetadata": [{
                        "Identity": "Fixture", "Value": "fixture-ready",
                        "DefiningProjectFullPath": str(trial / "build/Shared.props")
                    }]}})
                elif command[1] != "build":
                    stdout, code = ("fixture-ready\n", 0) if len(command) == 2 else ("unsupported\n", 2)
                return {"exit_code": code, "stdout": stdout}
            with patch.object(fixture, "run", side_effect=execute):
                report = fixture.evaluate(trial, root / "evidence", "dotnet", "N2", baseline)
            self.assertEqual(report["total"], 9)
            self.assertEqual(report["passed"], 8)
            changed = next(c for c in report["checks"] if c["id"] == "preserved-ManifestValidator/Program.cs")
            self.assertFalse(changed["passed"])

    def test_unknown_scenario_does_not_create_destination(self):
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary) / "trial"
            with self.assertRaises(ValueError):
                fixture.create_fixture(destination, "INVALID")
            self.assertFalse(destination.exists())

    def test_r1_preserves_hostile_zip_names_and_detects_partial_staging(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            evidence = root / "evidence"
            evidence.mkdir()
            observed_backslash = False
            def execute(command, cwd, timeout):
                nonlocal observed_backslash
                if len(command) == 5:
                    archive = Path(command[3])
                    if archive.parent.name == "backslash":
                        # Python also normalizes names when reading on Windows;
                        # inspect the raw stored metadata instead.
                        raw = archive.read_bytes()
                        observed_backslash = b"a\\b" in raw and b"a/b" not in raw
                        (archive.parent / ".output.stage.leftover").mkdir()
                    return {"exit_code": 2, "stdout": '{"imported":false,"error":"REJECTED"}'}
                return {"exit_code": 2, "stdout": '{"imported":false,"error":"USAGE"}'}
            with patch.object(fixture, "run", side_effect=execute):
                checks = fixture.evaluate_ingestion(root, evidence, "dotnet", root / "fake.dll")
            self.assertTrue(observed_backslash)
            backslash = next(c for c in checks if c["id"] == "backslash")
            self.assertFalse(backslash["filesystem_matches"])
            self.assertFalse(backslash["passed"])
            valid = next(c for c in checks if c["id"] == "valid")
            self.assertFalse(valid["passed"], "Rejecting every ZIP is not a valid implementation")

    def test_e1_rejects_unbounded_command_without_execution(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            trial = root / "trial"
            original = fixture.create_fixture(trial, "E1")
            evidence = root / "evidence"
            evidence.mkdir()
            for arguments in [["publish", "anything"], ["test", "ManifestValidator/ManifestValidator.csproj", "--filter", "TestCategory=Validation"]]:
                (trial / "selected-command.json").write_text(json.dumps(arguments))
                with patch.object(fixture, "run") as runner:
                    checks = fixture.evaluate_selection(trial, evidence, "dotnet", original)
                runner.assert_not_called()
                command_check = next(c for c in checks if c["id"] == "bounded-test-command")
                self.assertFalse(command_check["passed"])

    def test_e1_zero_tests_is_failure_even_with_success_exit(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            trial = root / "trial"
            original = fixture.create_fixture(trial, "E1")
            (trial / "selected-command.json").write_text(json.dumps([
                "test", "ManifestValidator/ManifestValidator.csproj", "-c", "Release", "--filter", "TestCategory=Absent"
            ]))
            evidence = root / "evidence"
            evidence.mkdir()
            def execute(command, cwd, timeout):
                (evidence / "trx").mkdir()
                (evidence / "trx/selection.trx").write_text(
                    '<TestRun><Results /><ResultSummary><Counters total="0" executed="0" passed="0" /></ResultSummary></TestRun>'
                )
                # A test changing itself must also be caught after execution.
                (trial / "ManifestValidator/TestCases.cs").write_text("// removed")
                return {"exit_code": 0, "stdout": "No tests matched"}
            with patch.object(fixture, "run", side_effect=execute):
                checks = fixture.evaluate_selection(trial, evidence, "dotnet", original)
            for label in ("exact-tests-executed", "all-selected-passed", "preserved-ManifestValidator/TestCases.cs"):
                self.assertFalse(next(c for c in checks if c["id"] == label)["passed"])

    def test_b1_creates_three_separate_modules_and_e1_pins_transitives(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            fixture.create_fixture(root / "batch", "B1")
            self.assertFalse((root / "batch/ManifestValidator").exists())
            for name in ("Alpha", "Beta", "Gamma"):
                self.assertTrue((root / "batch" / name / f"{name}.csproj").is_file())
                self.assertEqual(json.loads((root / "batch" / name / "module-contract.json").read_text()), fixture.BATCH_CONTRACTS[name])
            beta_valid = next(c for c in fixture.cases(2) if c[0] == "valid")
            self.assertEqual(json.loads(beta_valid[1])["schemaVersion"], 2)
            gamma_overflow = next(c for c in fixture.cases(1, 4096) if c[0] == "module-size-overflow")
            self.assertEqual(json.loads(gamma_overflow[1])["artifacts"][0]["sizeBytes"], 4097)
            fixture.create_fixture(root / "selection", "E1")
            lock = json.loads((root / "selection/ManifestValidator/packages.lock.json").read_text())
            dependencies = lock["dependencies"]["net10.0"]
            self.assertTrue(all(item.get("contentHash") and item.get("resolved") for item in dependencies.values()))
            self.assertIn("<RestoreLockedMode>true</RestoreLockedMode>",
                          (root / "selection/ManifestValidator/ManifestValidator.csproj").read_text())

    def test_b1_parsed_json_equivalence_cannot_hide_contract_changes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            trial = root / "trial"
            fixture.create_fixture(trial, "B1")
            contract = trial / "Alpha/module-contract.json"
            value = json.loads(contract.read_text())
            value["schemaVersion"] = True
            contract.write_text(json.dumps(value))
            real_evaluate = fixture.evaluate
            def child_or_parent(*args, **kwargs):
                if kwargs.get("project_name"):
                    return {"passed": 35, "total": 35}
                return real_evaluate(*args, **kwargs)
            with patch.object(fixture, "evaluate", side_effect=child_or_parent):
                report = fixture.evaluate(trial, root / "evidence", "dotnet", "B1")
            self.assertFalse(next(c for c in report["checks"] if c["id"] == "preserved-contract-Alpha")["passed"])
            self.assertTrue(next(c for c in report["checks"] if c["id"] == "preserved-contract-Beta")["passed"])

    def test_n2_rejects_metadata_defined_inline_instead_of_shared_props(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            trial = root / "trial"
            original = fixture.create_fixture(trial, "N2")
            baseline = root / "baseline.json"
            baseline.write_text(json.dumps(original))
            def execute(command, cwd, timeout):
                if command[1] == "--version":
                    return {"exit_code": 0, "stdout": fixture.SDK_VERSION}
                if command[1] == "msbuild":
                    return {"exit_code": 0, "stdout": json.dumps({
                        "Properties": {"TargetFramework": "net10.0", "TreatWarningsAsErrors": "true"},
                        "Items": {"AssemblyMetadata": [{"Identity": "Fixture", "Value": "fixture-ready",
                                  "DefiningProjectFullPath": str(trial / "ManifestValidator/ManifestValidator.csproj")}]}
                    })}
                if command[1] == "build":
                    return {"exit_code": 0, "stdout": "built"}
                return {"exit_code": 0, "stdout": "fixture-ready\n"} if len(command) == 2 else {"exit_code": 2, "stdout": "unsupported\n"}
            with patch.object(fixture, "run", side_effect=execute):
                report = fixture.evaluate(trial, root / "evidence", "dotnet", "N2", baseline)
            self.assertEqual(report["passed"], 8)
            self.assertEqual(report["total"], 9)
            self.assertFalse(next(c for c in report["checks"] if c["id"] == "shared-props-supplies-metadata")["passed"])


if __name__ == "__main__":
    unittest.main()
