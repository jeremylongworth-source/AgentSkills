"""Independent regressions for the ASAPP-004 contract oracle and evidence gates."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("interop_fixture", Path(__file__).resolve().parents[1] / "scripts/asapp-interop-fixture.py")
fixture = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fixture)


class InteropTests(unittest.TestCase):
    def test_helper_import_does_not_mutate_trial_with_bytecode(self):
        with tempfile.TemporaryDirectory(dir=Path(tempfile.gettempdir()).resolve()) as folder:
            root = Path(folder)
            (root / "helper.py").write_text("value = 'imported'\n")
            script = root / "interop.py"
            script.write_text("import helper\nprint(helper.value)\n")
            before = fixture.io.file_map(root)
            environment = {key: value for key, value in fixture.io.os.environ.items()
                           if key not in {"PYTHONDONTWRITEBYTECODE", "PYTHONPYCACHEPREFIX"}}
            with patch.object(fixture.io.os, "environ", environment):
                result = fixture.io.run(fixture.python_command(script), root, root / "home")
            self.assertEqual(result["exit_code"], 0)
            self.assertEqual(result["stdout"].strip(), "imported")
            self.assertEqual(fixture.io.file_map(root), before)

    def test_exact_values_and_cross_language_document_stability(self):
        original = fixture.document()
        before = copy.deepcopy(original)
        result = fixture.oracle(fixture.io.encoded(original))
        self.assertTrue(result["ok"])
        self.assertEqual(original, before)
        self.assertEqual([r["id"] for r in result["document"]["records"]], ["alpha", "beta", "zeta"])
        self.assertEqual(result["document"]["records"][0]["amount"], "-0.000")
        self.assertEqual(result["document"]["records"][-1]["amount"], "999999999999999999.123456789012")
        self.assertEqual(result["document"]["records"][-1]["sequence"], "9223372036854775807")
        self.assertEqual(result["document"]["records"][-1]["label"], "é e\u0301 😀\n中文")
        for _ in range(3):
            self.assertEqual(fixture.oracle(fixture.io.encoded(result["document"])), result)

    def test_strict_parser_catches_duplicates_utf8_and_surrogates(self):
        for raw in [b'{"a":1,"a":2}', b'{"x":{"a":1,"a":2}}', b'"\\ud800"',
                    b'"\xff"', b'\xef\xbb\xbf{}', b'{}{}', b'{"x":NaN}']:
            with self.subTest(raw=raw):
                self.assertEqual(fixture.oracle(raw), fixture.error("INVALID_JSON"))
        self.assertEqual(fixture.parse(b'"\\ud83d\\ude00"'), "😀")

    def test_type_and_error_precedence(self):
        base = fixture.document()
        self.assertEqual(fixture.oracle(None, "../x"), fixture.error("USAGE"))
        self.assertEqual(fixture.oracle(None), fixture.error("IO_ERROR"))
        self.assertEqual(fixture.oracle(b" " * (1024 * 1024 + 1)), fixture.error("INVALID_CONTRACT"))
        for value in [True, 1.0, "1", None]:
            self.assertEqual(fixture.oracle(fixture.io.encoded({**base, "schemaVersion": value})), fixture.error("INVALID_CONTRACT"))
        self.assertEqual(fixture.oracle(fixture.io.encoded({**base, "schemaVersion": 2, "records": [None]})), fixture.error("UNSUPPORTED_VERSION"))
        self.assertEqual(fixture.oracle(fixture.io.encoded({**base, "records": [None]}), "python-analysis"), fixture.error("INVALID_RECORD"))
        raw = b'{"schemaVersion":' + b'9' * 5000 + b',"sourceSha256":"' + b'a' * 64 + b'","records":[]}'
        self.assertEqual(fixture.oracle(raw), fixture.error("UNSUPPORTED_VERSION"))

    def test_adapter_is_optional_and_never_invoked_by_oracle(self):
        raw = fixture.io.encoded(fixture.document())
        with patch.object(fixture.io.subprocess, "run", side_effect=AssertionError("oracle executed a process")):
            self.assertTrue(fixture.oracle(raw)["ok"])
            self.assertEqual(fixture.oracle(raw, "python-analysis"), fixture.error("ADAPTER_UNAVAILABLE"))

    def test_boundary_scalar_counts_and_record_counts(self):
        doc = fixture.document()
        doc["records"][0]["label"] = "😀" * 128
        self.assertTrue(fixture.oracle(fixture.io.encoded(doc))["ok"])
        doc["records"][0]["label"] += "😀"
        self.assertEqual(fixture.oracle(fixture.io.encoded(doc)), fixture.error("INVALID_RECORD"))
        doc["records"] = [dict(fixture.document()["records"][0], id="r" + str(i)) for i in range(100)]
        self.assertTrue(fixture.oracle(fixture.io.encoded(doc))["ok"])
        doc["records"].append(dict(doc["records"][0], id="extra"))
        self.assertEqual(fixture.oracle(fixture.io.encoded(doc)), fixture.error("INVALID_RECORD"))

    def test_float_and_locale_coercion_are_rejected(self):
        for key, value in [("amount", 1.25), ("amount", "1,25"), ("amount", "1e2"),
                           ("sequence", 9223372036854775807), ("sequence", "9223372036854775808")]:
            doc = fixture.document()
            doc["records"][0][key] = value
            self.assertEqual(fixture.oracle(fixture.io.encoded(doc)), fixture.error("INVALID_RECORD"))

    def test_corpus_is_unique_and_includes_positive_and_negative_cases(self):
        corpus = list(fixture.cases())
        self.assertEqual(len(corpus), len({label for label, _, _ in corpus}))
        self.assertGreaterEqual(len(corpus), 50)
        results = [fixture.oracle(raw, flags[1] if flags else "none") for _, raw, flags in corpus]
        self.assertTrue(any(r["ok"] for r in results))
        self.assertIn(fixture.error("UNSUPPORTED_VERSION"), results)
        self.assertIn(fixture.error("ADAPTER_UNAVAILABLE"), results)
        units = {record["unit"] for result in results if result["ok"] for record in result["document"]["records"]}
        self.assertEqual(units, {"count", "kWh", "h"})

    def test_response_compactness_preserves_spaces_inside_strings(self):
        expected = fixture.oracle(fixture.io.encoded(fixture.document()))
        self.assertTrue(fixture.valid_response(fixture.io.encoded(expected), expected))
        self.assertTrue(fixture.valid_response((json.dumps(expected, separators=(",", ":")) + "\n").encode(), expected))
        for raw in [(json.dumps(expected) + "\n").encode(), b" " + fixture.io.encoded(expected),
                    fixture.io.encoded(expected).replace(b',"adapter"', b',\t"adapter"'),
                    fixture.io.encoded(expected).replace(b'"ok":', b'"ok":\r'), fixture.io.encoded(expected) + b"\n"]:
            self.assertFalse(fixture.valid_response(raw, expected))

    def test_generator_omits_answers_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory(dir=Path(tempfile.gettempdir()).resolve()) as folder, \
                patch.object(fixture, "BASE", Path(folder)):
            trial = Path(folder) / "trial"
            fixture.create(trial)
            self.assertNotIn("External evaluator obligations", (trial / "README.md").read_text())
            self.assertNotIn("oracle", (trial / "interop.py").read_text())
            self.assertIn('print("{}")', (trial / "interop.py").read_text())
            with self.assertRaises(FileExistsError):
                fixture.create(trial)

    def test_frozen_mutation_is_rejected_and_evidence_preserved(self):
        with tempfile.TemporaryDirectory(dir=Path(tempfile.gettempdir()).resolve()) as folder, \
                patch.object(fixture, "BASE", Path(folder)):
            trial, evidence = Path(folder) / "trial", Path(folder) / "evidence"
            fixture.create(trial)
            def mutate(*args, **kwargs):
                (evidence / "frozen-contract.md").write_bytes(b"changed")
                return {"exit_code": 1, "stdout": ""}
            with patch.object(fixture.io, "run", side_effect=mutate):
                result = fixture.evaluate(trial, evidence, "sdk")
            self.assertFalse(result["frozen_unchanged"])
            self.assertFalse(result["accepted"])
            self.assertEqual(result["total"], 0)
            with self.assertRaises(ValueError):
                fixture.evaluate(trial, evidence, "sdk")


if __name__ == "__main__":
    unittest.main()
