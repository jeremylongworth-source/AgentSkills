"""Independent mathematical and evidence-boundary checks for the numeric oracle."""

import importlib.util
from fractions import Fraction
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location("calculation_fixture", Path(__file__).resolve().parents[1] / "scripts/asapp-calculation-fixture.py")
calculation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(calculation)


class CalculationTests(unittest.TestCase):
    def example(self, label):
        return next(value for name, value in calculation.cases() if name == label)

    def test_reorder_point_and_equivalent_units(self):
        result = calculation.oracle(self.example("rop-known"))
        self.assertEqual(result["results"], {"raw": "165", "threshold": "165", "unit": "count"})
        self.assertEqual(calculation.oracle(self.example("rop-equivalent-time"))["results"], result["results"])
        ceiling = calculation.oracle(self.example("rop-ceiling"))
        self.assertEqual(ceiling["results"], {"raw": "164.65", "threshold": "165", "unit": "count"})
        self.assertEqual(calculation.oracle(self.example("rop-hour-rate"))["results"]["raw"], "27")
        self.assertEqual(calculation.oracle(self.example("rop-ceiling-before-display"))["results"], {"raw": "0", "threshold": "1", "unit": "count"})
        self.assertEqual(calculation.oracle(self.example("rop-half-even-down"))["results"]["raw"], "0")
        self.assertEqual(calculation.oracle(self.example("rop-half-even-up"))["results"]["raw"], "0.000000000002")

    def test_absolute_temperature_and_signed_interval_are_distinct(self):
        self.assertEqual(calculation.oracle(self.example("fahrenheit-absolute"))["results"]["value"], "100")
        self.assertEqual(calculation.oracle(self.example("fahrenheit-delta"))["results"]["value"], "10")
        self.assertEqual(calculation.oracle(self.example("signed-delta"))["results"]["value"], "-10")
        self.assertEqual(calculation.oracle(self.example("kelvin"))["results"]["value"], "273.15")
        self.assertEqual(calculation.oracle(self.example("absolute-zero"))["results"]["value"], "0")
        self.assertEqual(calculation.oracle(self.example("celsius-to-fahrenheit"))["results"]["value"], "212")
        self.assertEqual(calculation.oracle(self.example("kelvin-to-fahrenheit"))["results"]["value"], "32")
        self.assertEqual(calculation.oracle(self.example("delta-to-fahrenheit"))["results"]["value"], "18")

    def test_exact_energy_and_rounding(self):
        self.assertEqual(calculation.oracle(self.example("energy"))["results"]["value"], "2000")
        self.assertEqual(calculation.oracle(self.example("time-repeating"))["results"]["value"], "0.000694444444")
        self.assertEqual(calculation.format_number(Fraction(5, 2), 0), "2")
        self.assertEqual(calculation.format_number(Fraction(7, 2), 0), "4")
        self.assertEqual(calculation.format_number(Fraction(-1, 10**14)), "0")

    def test_input_normalization_hash_is_order_independent(self):
        normal = self.example("energy")
        reordered = dict(reversed(list(normal.items())))
        result = calculation.oracle(normal)
        self.assertEqual(calculation.oracle(reordered)["requestSha256"], result["requestSha256"])
        self.assertEqual(calculation.oracle(self.example("canonical-decimals"))["requestSha256"], result["requestSha256"])
        normal["inputs"]["quantity"]["value"] = "3"
        self.assertNotEqual(calculation.oracle(normal)["requestSha256"], result["requestSha256"])

    def test_invalid_cases_fail_with_domain_codes(self):
        for label, code in [("below-zero", "INVALID_INPUT"), ("dimension", "UNIT_DIMENSION_MISMATCH"),
                            ("unknown-unit", "UNKNOWN_UNIT"), ("missing-is-not-zero", "INVALID_INPUT"),
                            ("boolean-schema", "INVALID_CONTRACT"), ("instruction-like-data", "INVALID_CONTRACT"),
                            ("formula-version", "UNSUPPORTED_VERSION"), ("locale-comma", "INVALID_INPUT")]:
            with self.subTest(label=label):
                with self.assertRaises(calculation.InputError) as raised:
                    calculation.oracle(self.example(label))
                self.assertEqual(raised.exception.code, code)
        for label, code in [("type-before-version", "INVALID_CONTRACT"), ("version-before-formula", "UNSUPPORTED_VERSION"), ("formula-before-inputs", "UNKNOWN_FORMULA")]:
            with self.assertRaises(calculation.InputError) as raised:
                calculation.oracle(self.example(label))
            self.assertEqual(raised.exception.code, code)

    def test_fixture_cannot_overwrite_or_enter_repository(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with self.assertRaises(FileExistsError):
                calculation.create(root)
            self.assertEqual(list(root.iterdir()), [])
            hashes = calculation.create(root / "trial")
            self.assertIn("CalcFixture/Program.cs", hashes)
            with self.assertRaises(ValueError):
                calculation.evaluate(root / "trial", root / "trial/evidence", "absent")
        with self.assertRaises(ValueError):
            calculation.create(calculation.REPO / "never-created")

    def test_source_changes_alter_recorded_fingerprint(self):
        with tempfile.TemporaryDirectory() as temporary:
            trial = Path(temporary) / "trial"
            calculation.create(trial)
            original = calculation.source_snapshot(trial)
            source = trial / "CalcFixture/Program.cs"
            source.write_text("// changed implementation")
            self.assertNotEqual(calculation.source_snapshot(trial)["CalcFixture/Program.cs"], original["CalcFixture/Program.cs"])

    def test_successful_build_without_executable_cannot_receive_credit(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            calculation.create(root / "trial")
            with patch.object(calculation, "execute", side_effect=[
                {"exit_code": 0, "stdout": calculation.SDK}, {"exit_code": 0, "stdout": "build claimed success"}
            ]) as execute:
                report = calculation.evaluate(root / "trial", root / "evidence", "dotnet")
            self.assertIn("integrity_failure", report)
            self.assertEqual(report["passed"], 0)
            self.assertEqual(execute.call_count, 2)


if __name__ == "__main__":
    unittest.main()
