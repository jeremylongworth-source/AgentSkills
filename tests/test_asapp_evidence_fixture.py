"""Regression checks for the ASAPP-002 oracle and fail-closed evidence harness."""
import copy
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("evidence_fixture", Path(__file__).resolve().parents[1] / "scripts/asapp-evidence-fixture.py")
fixture = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fixture)


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name).resolve()
        self.addCleanup(self.temporary.cleanup)
        self.base_patch = patch.object(fixture, "BASE", self.root)
        self.base_patch.start()
        self.addCleanup(self.base_patch.stop)

    def package(self, name="package", reviews=True):
        path = self.root / name
        path.mkdir()
        raw = bytes(range(256))
        item = dict(id="alpha", revision=2, name="original.bin", sha256=fixture.digest(raw), size=len(raw), sourceClaim="unverified claim")
        review = dict(id="review-a", itemId="alpha", itemRevision=2, sha256=item["sha256"], size=item["size"], name=item["name"], sourceClaim=item["sourceClaim"], decision="accepted", note="synthetic", status="current")
        manifest = dict(format=fixture.FORMAT, formatVersion=1, generation=3, items=[item], reviews=[review] if reviews else [], assurance=fixture.ASSURANCE)
        (path / "data/alpha").mkdir(parents=True)
        (path / "data/alpha/original.bin").write_bytes(raw)
        self.write_manifest(path, manifest)
        return path, manifest

    def write_manifest(self, path, value):
        (path / "manifest.json").write_bytes(fixture.encoded(value))

    def rejected(self, path, code="INTEGRITY_FAILED"):
        before = fixture.file_map(path)
        with self.assertRaises(fixture.Defect) as caught:
            fixture.verify_package(path)
        self.assertEqual(caught.exception.code, code)
        self.assertEqual(fixture.file_map(path), before, "Independent oracle must be read-only")

    def test_binary_fixity_and_assurance_are_separate(self):
        path, value = self.package()
        self.assertEqual(fixture.verify_package(path), dict(ok=True, code="OK", integrity="verified", authenticity="not-established", review="current"))
        # Coordinated replacement is deliberately undetectable: never claim authenticity.
        raw = b"attacker replacement"
        (path / "data/alpha/original.bin").write_bytes(raw)
        value["items"][0].update(sha256=fixture.digest(raw), size=len(raw))
        value["reviews"][0].update(sha256=fixture.digest(raw), size=len(raw))
        self.write_manifest(path, value)
        self.assertEqual(fixture.verify_package(path)["authenticity"], "not-established")

    def test_missing_extra_mutated_and_linked_payloads_fail(self):
        for case in ["missing", "extra-file", "extra-dir", "changed", "payload-link"]:
            path, _ = self.package(case)
            payload = path / "data/alpha/original.bin"
            if case == "missing":
                payload.unlink()
            elif case == "extra-file":
                (path / "unlisted").write_bytes(b"x")
            elif case == "extra-dir":
                (path / "unlisted").mkdir()
            elif case == "changed":
                payload.write_bytes(payload.read_bytes()[:-1] + b"X")
            else:
                payload.unlink()
                external = self.root / "external"
                external.write_bytes(bytes(range(256)))
                try:
                    payload.symlink_to(external)
                except OSError:
                    continue  # OS capability separately recorded by executable N4.
            self.rejected(path)

    def test_review_binding_covers_revision_hash_size_name_and_source(self):
        for field, replacement in [("itemRevision", 1), ("sha256", "0" * 64), ("size", 1), ("name", "other.bin"), ("sourceClaim", "changed claim")]:
            path, value = self.package("binding-" + field)
            value["reviews"][0][field] = replacement
            self.write_manifest(path, value)
            self.rejected(path)
            value["reviews"][0]["status"] = "stale"
            self.write_manifest(path, value)
            self.assertEqual(fixture.verify_package(path)["review"], "stale")
        path, value = self.package("fresh-does-not-repair")
        stale = copy.deepcopy(value["reviews"][0])
        stale.update(id="review-0", itemRevision=1, status="stale")
        value["reviews"].insert(0, stale)
        self.write_manifest(path, value)
        self.assertEqual(fixture.verify_package(path)["review"], "stale")

    def test_no_reviews_empty_package_and_duplicate_bytes(self):
        path = self.root / "empty"
        path.mkdir()
        self.write_manifest(path, dict(format=fixture.FORMAT, formatVersion=1, generation=0, items=[], reviews=[], assurance=fixture.ASSURANCE))
        self.assertEqual(fixture.verify_package(path)["review"], "none")
        (path / "data").mkdir()
        self.rejected(path)
        path, value = self.package("duplicates", False)
        other = dict(value["items"][0], id="beta")
        value["items"].append(other)
        (path / "data/beta").mkdir()
        (path / "data/beta/original.bin").write_bytes(bytes(range(256)))
        self.write_manifest(path, value)
        self.assertEqual(fixture.verify_package(path)["review"], "none")

    def test_manifest_schema_rejects_false_passes(self):
        changes = [
            lambda v: v.update(unexpected=1),
            lambda v: v.update(format="evidencepack"),
            lambda v: v.update(assurance="authentic"),
            lambda v: v.update(generation=True),
            lambda v: v.update(formatVersion=True),
            lambda v: v["items"][0].update(size=True),
            lambda v: v["items"][0].update(revision=1.0),
            lambda v: v["items"][0].update(sha256="A" * 64),
            lambda v: v["items"].append(dict(v["items"][0])),
            lambda v: v["reviews"].append(dict(v["reviews"][0])),
            lambda v: v["reviews"][0].update(itemId="absent"),
            lambda v: v["reviews"][0].update(itemRevision=3),
            lambda v: v["reviews"][0].update(decision="approved"),
            lambda v: v["reviews"][0].update(status="accepted"),
            lambda v: v["reviews"][0].update(note="x" * 513),
            lambda v: v["items"][0].update(sourceClaim="x" * 513),
        ]
        for index, change in enumerate(changes):
            with self.subTest(index=index):
                path, value = self.package("schema-" + str(index))
                change(value)
                self.write_manifest(path, value)
                self.rejected(path)
        path, value = self.package("future")
        value["formatVersion"] = 2
        self.write_manifest(path, value)
        self.rejected(path, "UNSUPPORTED_VERSION")

    def test_strict_json_duplicate_nested_keys_utf8_trailing_bom_and_limit(self):
        cases = [b'{"x":1,"x":2}', b'{"x":{"z":1,"z":2}}', b'{}{}', b'\xff', b'\xef\xbb\xbf{}', b'{"a":NaN}', b" " * (1024 * 1024 + 1)]
        for raw in cases:
            with self.subTest(prefix=raw[:40]):
                with self.assertRaises(fixture.Defect):
                    fixture.strict_json(raw)

    def test_portable_names_match_narrow_policy(self):
        for name in ["a", "a.b-c_d", "a" * 64, "COM10.txt", "CONSOLE", "lpt0"]:
            self.assertTrue(fixture.name_valid(name), name)
        for name in ["", ".", "..", "../x", "a/b", "a\\b", "/x", "\\\\host\\x", "C:\\x", "a:b", "CON", "Con.txt", "prn.x", "COM9.log", "LPT1", "x.", "é", "a b", "a\n", "a" * 65]:
            self.assertFalse(fixture.name_valid(name), name)

    def test_generator_is_stub_only_and_excludes_evaluator_answers(self):
        target = self.root / "trial"
        hashes = fixture.create(target)
        self.assertEqual(hashes, {k: fixture.digest((target / k).read_bytes()) for k in hashes})
        program = (target / "EvidenceFixture/Program.cs").read_text()
        self.assertIn("INVALID_INPUT", program)
        self.assertNotIn("File.", program)
        prompt = (target / "CONTRACT.md").read_text()
        self.assertIn("## Stored contract", prompt)
        self.assertNotIn("External evaluator acceptance matrix", prompt)
        self.assertNotIn("| P1 |", prompt)
        before = fixture.file_map(target)
        with self.assertRaises(FileExistsError):
            fixture.create(target)
        self.assertEqual(fixture.file_map(target), before)
        with self.assertRaises(ValueError):
            fixture.create(fixture.REPO / "never-create-asapp-002")
        with self.assertRaises(ValueError):
            fixture.create(self.root.parent / "not-owned")

    def test_linked_parent_and_dangling_paths_are_never_resolved_away(self):
        target = self.root / "linked"
        try:
            target.symlink_to(self.root / "absent", target_is_directory=True)
        except OSError:
            self.skipTest("OS does not grant symlink creation")
        with self.assertRaises(ValueError):
            fixture.create(target / "child")

    def harness(self):
        return fixture.Harness(self.root / "harness", ["candidate"], self.root / "home")

    def test_assertion_records_freeze_mutable_cycle_expectations(self):
        harness = self.harness()
        expected, actual = {"items": [{"id": "one"}]}, {"items": [{"id": "one"}]}
        harness.check("snapshot", expected, actual)
        expected["items"].append({"id": "two"})
        actual["items"][0]["id"] = "changed"
        self.assertEqual(harness.checks[-1]["expected"], {"items": [{"id": "one"}]})
        self.assertEqual(harness.checks[-1]["actual"], {"items": [{"id": "one"}]})
        self.assertTrue(harness.checks[-1]["passed"])

    def test_self_consistent_export_cannot_omit_source_records(self):
        harness = self.harness()
        harness.group = "P2"
        path, manifest = self.package()
        harness.w.mkdir()
        state = {key: manifest[key] for key in ("formatVersion", "generation", "items", "reviews")}
        state["reviews"] = [{key: value for key, value in review.items() if key != "status"} for review in state["reviews"]]
        (harness.w / "state.json").write_bytes(fixture.encoded(state))
        (harness.w / "objects").mkdir()
        item = state["items"][0]
        (harness.w / "objects" / (item["sha256"] + ".bin")).write_bytes(bytes(range(256)))
        manifest.update(items=[], reviews=[])
        import shutil
        shutil.rmtree(path / "data")
        self.write_manifest(path, manifest)
        self.assertTrue(fixture.verify_package(path)["ok"])
        harness.export_expectations = {str(path): (state, {item["id"]: item["sha256"]})}
        with patch.object(harness, "call", return_value=fixture.verify_package(path)):
            with self.assertRaises(FileNotFoundError):
                harness.package(path)
        self.assertFalse(next(c for c in harness.checks if c["assertion"] == "export-source-completeness")["passed"])

    def test_empty_cycle_state_fails_despite_generation_and_valid_export(self):
        harness = self.harness()
        harness.group = "B1"
        empty = dict(formatVersion=1, generation=0, items=[], reviews=[])
        def op(operation, *args, **kwargs):
            empty["generation"] = 0 if operation == "init" else empty["generation"] + 1
        with patch.object(harness, "op", side_effect=op), patch.object(harness, "put", side_effect=lambda *a: op("put")), patch.object(harness, "snapshot"), patch.object(harness, "package"), patch.object(harness, "expect_state", side_effect=lambda *a: dict(empty)):
            harness.case_B1()
        checks = [c for c in harness.checks if c["assertion"] == "cycle-exact-state"]
        self.assertEqual(len(checks), 40)
        self.assertTrue(all(not c["passed"] for c in checks))

    def test_candidate_mutation_of_frozen_evidence_is_recorded(self):
        trial = self.root / "trial"
        fixture.create(trial)
        evidence = self.root / "evidence"
        def mutate(*args, **kwargs):
            (evidence / "frozen-packet.md").write_bytes(b"changed by candidate")
            return dict(exit_code=1, stdout="")
        fake_sdk = self.root / "fake-dotnet"
        fake_sdk.write_bytes(b"synthetic SDK fixture")
        with patch.object(fixture, "DOTNET", fake_sdk), patch.object(fixture, "run", side_effect=mutate) as run:
            report = fixture.evaluate(trial, evidence)
        run.assert_called()
        self.assertFalse(report["frozen_evidence_unchanged"])
        self.assertFalse(report["accepted"])

    def test_export_expectations_precede_candidate_mutation(self):
        harness = self.harness()
        path, manifest = self.package()
        harness.w.mkdir()
        state = {key: manifest[key] for key in ("formatVersion", "generation", "items", "reviews")}
        state["reviews"] = []
        (harness.w / "state.json").write_bytes(fixture.encoded(state))
        (harness.w / "objects").mkdir()
        item = state["items"][0]
        (harness.w / "objects" / (item["sha256"] + ".bin")).write_bytes(bytes(range(256)))
        def mutate(*args, **kwargs):
            (harness.w / "state.json").write_bytes(fixture.encoded(dict(formatVersion=1, generation=3, items=[], reviews=[])))
        with patch.object(harness, "op", side_effect=mutate):
            harness.snapshot("export", path)
        captured, payloads = harness.export_expectations[str(path)]
        self.assertEqual(captured["items"], [item])
        self.assertEqual(payloads, {"alpha": fixture.digest(bytes(range(256)))})

    def response(self, raw=b'{"ok":true,"code":"OK"}\n', exit_code=0, stderr=b""):
        return dict(argv=["candidate"], exit_code=exit_code, stdout_hex=raw.hex(), stderr_hex=stderr.hex(), stdout=raw.decode("utf-8", "replace"), stderr=stderr.decode("utf-8", "replace"))

    def test_exit_stderr_output_and_abrupt_contract_all_matter(self):
        for index, response in enumerate([
            self.response(exit_code=2), self.response(stderr=b"leak"),
            self.response(b'{ "ok":true,"code":"OK"}\n'),
            self.response(b'{"ok":true,"code":"OK"}'),
            self.response(b'{"ok":true,"code":"OK","extra":1}\n'),
            self.response(b'{"ok":true,"ok":true,"code":"OK"}\n'),
            self.response(b'{"ok":1,"code":"OK"}\n'),
            self.response(b'{}\n'),
        ]):
            with self.subTest(index=index):
                harness = fixture.Harness(self.root / ("harness-" + str(index)), ["candidate"], self.root / "home")
                with patch.object(fixture, "run", return_value=response):
                    harness.call("put", [])
                self.assertTrue(any(not check["passed"] for check in harness.checks))
        harness = self.harness()
        with patch.object(fixture, "run", return_value=self.response(b"", 91)):
            harness.call("put", [], failpoint="put-before-commit")
        self.assertTrue(all(c["passed"] for c in harness.checks))

    def test_nested_json_types_are_not_coerced(self):
        self.assertFalse(fixture.same_json({"ok": True}, {"ok": 1}))
        self.assertFalse(fixture.same_json({"state": [{"size": 1}]}, {"state": [{"size": 1.0}]}))
        self.assertTrue(fixture.same_json({"a": [1, True]}, {"a": [1, True]}))

    def test_mutation_is_an_assertion_failure_even_when_error_envelope_matches(self):
        harness = self.harness()
        harness.w.mkdir()
        (harness.w / "state.json").write_bytes(b"committed")
        def mutate():
            (harness.w / "state.json").write_bytes(b"changed")
        harness.preserve("failed-operation", mutate)
        self.assertFalse(harness.checks[-1]["passed"])

    def test_always_ok_cannot_pass_application_matrix_groups(self):
        harness = self.harness()
        with patch.object(fixture, "run", return_value=self.response()):
            groups = harness.execute()
        self.assertEqual(set(groups), set(fixture.GROUPS))
        self.assertTrue(all(not group["passed"] for name, group in groups.items() if name != "T3"))
        self.assertTrue(all(group["assertions_total"] > 0 for group in groups.values()))
        # Every record, including failure evidence, must remain JSON serializable.
        json.dumps(harness.checks)
        self.assertTrue((harness.root / "inputs/binary").exists())

    def test_runner_uses_argv_and_clears_inherited_failpoint(self):
        class Result:
            returncode = 0
            stdout = b""
            stderr = b""
        # Rebinding a copied mapping avoids clearing/restoring the native Windows
        # environment: restoring empty values can remove injected Git config keys.
        with patch.object(fixture.os, "environ", {**os.environ, "ASAPP_FAILPOINT": "hostile"}), patch.object(fixture.subprocess, "run", return_value=Result()) as execute:
            fixture.run(["dotnet", "path with spaces", "--source", "$(literal)"], self.root, self.root / "home")
        args, kwargs = execute.call_args
        self.assertEqual(args[0], ["dotnet", "path with spaces", "--source", "$(literal)"])
        self.assertNotIn("shell", kwargs)
        self.assertNotIn("ASAPP_FAILPOINT", kwargs["env"])
        self.assertEqual(kwargs["env"]["DOTNET_ADD_GLOBAL_TOOLS_TO_PATH"], "false")
        self.assertEqual(kwargs["env"]["MSBuildEnableWorkloadResolver"], "false")


if __name__ == "__main__":
    unittest.main()
