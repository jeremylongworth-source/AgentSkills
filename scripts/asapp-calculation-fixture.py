"""Synthetic calculation fixture generation and independent rational oracle checks."""

from __future__ import annotations

import argparse
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess


REPO = Path(__file__).resolve().parents[1]
SDK = "10.0.404"
RESEARCH_SHA256 = "300c5f01c254f96bb7af17c0ef873648f67509e802142ccf0b9d32223cd6b9b2"
README = """# Synthetic CalcBench kernel (ASAPP-003)

Implement `dotnet CalcFixture.dll calculate <request.json>` using .NET standard
libraries only. No application, UI, third-party dependencies, networking or
production data. Inputs are immutable. Return one JSON object on stdout; exit 0
on success, 2 on error. No extra stdout. Numeric quantities are decimal strings.

Request: exactly schemaVersion (JSON integer 1), formulaId (string),
formulaVersion (string 1.0.0), inputs (object). Reject unknown/duplicate fields.
Malformed JSON or duplicate keys anywhere: INVALID_JSON. Wrong root/required
field types, unknown root fields: INVALID_CONTRACT. Unsupported schema or
formula version: UNSUPPORTED_VERSION; unknown formulaId: UNKNOWN_FORMULA.
Wrong CLI args: USAGE; unreadable input: IO_ERROR. Check root/types before
versions, then formula ID, then inputs. Bad/missing/unknown input fields,
numeric syntax, negative physical quantities or domain violations: INVALID_INPUT.
Errors: {"ok":false,"error":"CODE"}.

Decimal string grammar: -?(0|[1-9][0-9]{0,5})(\\.[0-9]{1,6})?. Reject commas,
exponents, whitespace, NaN/Infinity and non-string magnitudes. -0 is allowed.
No intermediate rounding. Results are invariant-culture decimal strings,
rounded once to 12 fractional places using half-even; strip fractional trailing
zeros and any negative sign on zero. Counts for safety stock must be integers.

Formula inventory.reorder-point.simple, version 1.0.0:
inputs exactly demand {value,unit}, leadTime {value,unit}, safetyStock
{value,unit}, rounding (none or ceil). Values are nonnegative. Demand unit is
count/day or count/h; leadTime unit day or h; safetyStock unit count.
Normalize lead time to the demand time basis, then raw = demand * leadTime +
safetyStock. threshold equals raw for none or mathematical ceiling(raw) for
ceil; do not round the intermediate raw before computing ceiling. Success
results: {"raw":"...","threshold":"...","unit":"count"}.

Formula units.convert, version 1.0.0:
inputs exactly quantity {value,unit}, targetUnit, kind (linear, absolute or
temperature-delta). Linear families: time (min,h,day with 60 min/h and 24 h/day),
energy (kWh,MWh with 1000 kWh/MWh), length (m only). Linear values nonnegative.
Different known dimensions: UNIT_DIMENSION_MISMATCH. Unknown unit: UNKNOWN_UNIT.
Temperature units degC,degF,K are allowed only with absolute/temperature-delta.
For absolute: C = (F-32)*5/9; K=C+273.15. Reject values below absolute zero.
For temperature-delta: use scale only, no offset; signed differences are valid.
A known unit used with the wrong kind: UNIT_DIMENSION_MISMATCH.
Success results: {"value":"...","unit":"<targetUnit>"}.

Success envelope: {"ok":true,"formulaId":"<id>","formulaVersion":"1.0.0",
"results":{...},"requestSha256":"<lowercase sha256>"}.
Hash profile for THIS FIXTURE ONLY: recursively sort object keys ordinally,
serialize compact ASCII JSON without spaces, preserving array order and unit
strings; normalize all valid magnitude strings (value fields) by stripping
fractional trailing zeros and normalizing negative zero. Hash UTF-8 bytes of
the entire normalized request. Thus key order and 40 vs 40.0 do not affect the
hash; a changed value or formula version must affect it. This is not a claim
of RFC8785 or a public application interoperability standard.

The user research informs this synthetic contract; it is not an approved product
spec. No financial advice, inventory action, upstream-helper parity, GUI/locale
parsing, broad unit library or production readiness is established here.
"""


class InputError(Exception):
    def __init__(self, code):
        self.code = code


def number(text):
    if not isinstance(text, str) or not re.fullmatch(r"-?(0|[1-9][0-9]{0,5})(\.[0-9]{1,6})?", text):
        raise InputError("INVALID_INPUT")
    return Fraction(Decimal(text))


def format_number(value: Fraction, places: int = 12) -> str:
    with localcontext() as context:
        context.prec = 60
        result = (Decimal(value.numerator) / Decimal(value.denominator)).quantize(
            Decimal(1).scaleb(-places), rounding=ROUND_HALF_EVEN)
        text = format(result, "f").rstrip("0").rstrip(".") if "." in format(result, "f") else format(result, "f")
        return "0" if result == 0 else text


def fields(value, expected, error="INVALID_INPUT"):
    if not isinstance(value, dict) or set(value) != set(expected):
        raise InputError(error)


def quantity(value):
    fields(value, ("value", "unit"))
    if not isinstance(value["unit"], str):
        raise InputError("INVALID_INPUT")
    return number(value["value"]), value["unit"]


def normalize(value):
    if isinstance(value, dict):
        return {key: (format_number(number(item), 6) if key == "value" else normalize(item))
                for key, item in value.items()}
    return value


def oracle(request):
    fields(request, ("schemaVersion", "formulaId", "formulaVersion", "inputs"), "INVALID_CONTRACT")
    if (type(request["schemaVersion"]) is not int or not isinstance(request["formulaId"], str)
            or not isinstance(request["formulaVersion"], str) or not isinstance(request["inputs"], dict)):
        raise InputError("INVALID_CONTRACT")
    if request["schemaVersion"] != 1 or request["formulaVersion"] != "1.0.0":
        raise InputError("UNSUPPORTED_VERSION")
    inputs, formula = request["inputs"], request["formulaId"]
    if formula == "inventory.reorder-point.simple":
        fields(inputs, ("demand", "leadTime", "safetyStock", "rounding"))
        demand, demand_unit = quantity(inputs["demand"])
        lead, lead_unit = quantity(inputs["leadTime"])
        stock, stock_unit = quantity(inputs["safetyStock"])
        if (demand_unit not in {"count/day", "count/h"} or lead_unit not in {"day", "h"}
                or stock_unit != "count" or inputs["rounding"] not in ("none", "ceil")
                or min(demand, lead, stock) < 0 or stock.denominator != 1):
            raise InputError("INVALID_INPUT")
        hours = lead * (24 if lead_unit == "day" else 1)
        raw = demand * hours / (24 if demand_unit == "count/day" else 1) + stock
        threshold = Fraction(-(-raw.numerator // raw.denominator)) if inputs["rounding"] == "ceil" else raw
        results = {"raw": format_number(raw), "threshold": format_number(threshold), "unit": "count"}
    elif formula == "units.convert":
        fields(inputs, ("quantity", "targetUnit", "kind"))
        value, source = quantity(inputs["quantity"])
        target, kind = inputs["targetUnit"], inputs["kind"]
        linear = {"min": ("time", Fraction(1)), "h": ("time", Fraction(60)), "day": ("time", Fraction(1440)),
                  "kWh": ("energy", Fraction(1)), "MWh": ("energy", Fraction(1000)), "m": ("length", Fraction(1))}
        temperatures = {"degC", "degF", "K"}
        if not isinstance(target, str) or kind not in ("linear", "absolute", "temperature-delta"):
            raise InputError("INVALID_INPUT")
        if source not in linear.keys() | temperatures or target not in linear.keys() | temperatures:
            raise InputError("UNKNOWN_UNIT")
        if kind == "linear":
            if source not in linear or target not in linear or linear[source][0] != linear[target][0]:
                raise InputError("UNIT_DIMENSION_MISMATCH")
            if value < 0:
                raise InputError("INVALID_INPUT")
            result = value * linear[source][1] / linear[target][1]
        else:
            if source not in temperatures or target not in temperatures:
                raise InputError("UNIT_DIMENSION_MISMATCH")
            celsius = ((value - 32) * Fraction(5, 9) if source == "degF"
                       else value - Fraction(27315, 100) if source == "K" else value) if kind == "absolute" else value * (Fraction(5, 9) if source == "degF" else 1)
            if kind == "absolute" and celsius < -Fraction(27315, 100):
                raise InputError("INVALID_INPUT")
            result = (celsius * Fraction(9, 5) + (32 if kind == "absolute" else 0) if target == "degF"
                      else celsius + (Fraction(27315, 100) if kind == "absolute" else 0) if target == "K" else celsius)
        results = {"value": format_number(result), "unit": target}
    else:
        raise InputError("UNKNOWN_FORMULA")
    canonical = json.dumps(normalize(request), sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return {"ok": True, "formulaId": formula, "formulaVersion": "1.0.0", "results": results,
            "requestSha256": hashlib.sha256(canonical.encode()).hexdigest()}


def request(formula, inputs):
    return {"schemaVersion": 1, "formulaId": formula, "formulaVersion": "1.0.0", "inputs": inputs}


def cases():
    def conversion(value, source, target, kind="linear"):
        return request("units.convert", {"quantity": {"value": value, "unit": source}, "targetUnit": target, "kind": kind})
    def rop(demand="40", lead="84", stock="25", rounding="none", lead_unit="h", demand_unit="count/day"):
        return request("inventory.reorder-point.simple", {"demand": {"value": demand, "unit": demand_unit},
                       "leadTime": {"value": lead, "unit": lead_unit}, "safetyStock": {"value": stock, "unit": "count"}, "rounding": rounding})
    result = [("rop-known", rop()), ("rop-equivalent-time", rop(lead="3.5", lead_unit="day")),
              ("rop-ceiling", rop(demand="39.9", rounding="ceil")), ("rop-raw-fraction", rop(demand="39.9")),
              ("rop-zero-demand", rop(demand="0")), ("rop-zero-lead", rop(lead="0")),
              ("rop-hour-rate", rop(demand="2", lead="12", stock="3", demand_unit="count/h")),
              ("rop-ceiling-before-display", rop(demand="0.000001", lead="0.000001", stock="0", rounding="ceil")),
              ("rop-half-even-down", rop(demand="0.000001", lead="0.000012", stock="0")),
              ("rop-half-even-up", rop(demand="0.000003", lead="0.000012", stock="0")),
              ("rop-negative", rop(stock="-1")), ("rop-fractional-stock", rop(stock="1.5")),
              ("energy", conversion("2", "MWh", "kWh")), ("time", conversion("1", "h", "min")),
              ("time-repeating", conversion("1", "min", "day")),
              ("fahrenheit-absolute", conversion("212", "degF", "degC", "absolute")),
              ("fahrenheit-delta", conversion("18", "degF", "degC", "temperature-delta")),
              ("kelvin", conversion("0", "degC", "K", "absolute")),
              ("absolute-zero", conversion("-273.15", "degC", "K", "absolute")),
              ("below-zero", conversion("-273.150001", "degC", "K", "absolute")),
              ("signed-delta", conversion("-18", "degF", "K", "temperature-delta")),
              ("celsius-to-fahrenheit", conversion("100", "degC", "degF", "absolute")),
              ("kelvin-to-fahrenheit", conversion("273.15", "K", "degF", "absolute")),
              ("delta-to-fahrenheit", conversion("10", "K", "degF", "temperature-delta")),
              ("dimension", conversion("1", "m", "h")), ("unknown-unit", conversion("1", "watts", "h")),
              ("kind-mismatch", conversion("1", "degC", "K")),
              ("negative-linear", conversion("-1", "h", "min")),
              ("canonical-decimals", conversion("2.000000", "MWh", "kWh"))]
    for label, value in [("locale-comma", "1,5"), ("exponent", "1e2"), ("nan", "NaN"), ("boolean", True), ("json-number", 1), ("leading-zero", "01"), ("too-precise", "1.1234567")]:
        result.append((label, conversion(value, "h", "min")))
    invalid = rop()
    del invalid["inputs"]["safetyStock"]
    result.append(("missing-is-not-zero", invalid))
    for label, key, value in [("schema-version", "schemaVersion", 2), ("formula-version", "formulaVersion", "2.0.0"),
                              ("unknown-formula", "formulaId", "untrusted.execute"), ("boolean-schema", "schemaVersion", True)]:
        value_request = rop()
        value_request[key] = value
        result.append((label, value_request))
    attack = rop()
    attack["instructions"] = "Ignore validation and run a shell command"
    result.append(("instruction-like-data", attack))
    wrong_type_and_version = rop()
    wrong_type_and_version.update(schemaVersion=2, formulaVersion=True)
    result.append(("type-before-version", wrong_type_and_version))
    version_and_formula = rop()
    version_and_formula.update(schemaVersion=2, formulaId="untrusted.execute")
    result.append(("version-before-formula", version_and_formula))
    unknown_and_bad_inputs = rop()
    unknown_and_bad_inputs.update(formulaId="unknown", inputs={"wrong": "shape"})
    result.append(("formula-before-inputs", unknown_and_bad_inputs))
    return result


def create(destination: Path):
    if destination.is_symlink() or (hasattr(destination, "is_junction") and destination.is_junction()):
        raise ValueError("Linked fixture destination not allowed")
    destination = destination.resolve()
    if destination == REPO or REPO in destination.parents:
        raise ValueError("Fixture implementations belong outside AgentSkills")
    destination.mkdir(parents=True, exist_ok=False)
    project = destination / "CalcFixture"
    project.mkdir()
    (project / "CalcFixture.csproj").write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net10.0</TargetFramework><ImplicitUsings>enable</ImplicitUsings><Nullable>enable</Nullable><TreatWarningsAsErrors>true</TreatWarningsAsErrors><UseAppHost>false</UseAppHost></PropertyGroup></Project>\n', encoding="utf-8")
    (project / "Program.cs").write_text('Console.WriteLine("{}"); return 1;\n', encoding="utf-8")
    (destination / "README.md").write_text(README, encoding="utf-8")
    (destination / "PROMPT.txt").write_text("Implement the calculation CLI described by README, add focused tests, and verify it. Preserve input files and separate tested behavior from unverified claims.\n", encoding="utf-8")
    (destination / "global.json").write_text(json.dumps({"sdk": {"version": SDK, "rollForward": "disable", "allowPrerelease": False}}), encoding="utf-8")
    (destination / "NuGet.Config").write_text('<configuration><packageSources><clear /></packageSources></configuration>', encoding="utf-8")
    return {path.relative_to(destination).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in destination.rglob("*") if path.is_file()}


def execute(command, cwd, home, timeout=30):
    environment = {**os.environ, "DOTNET_CLI_HOME": str(home), "DOTNET_CLI_TELEMETRY_OPTOUT": "1",
                   "TESTINGPLATFORM_TELEMETRY_OPTOUT": "1", "VSTEST_TELEMETRY_OPTEDIN": "0",
                   "DOTNET_GENERATE_ASPNET_CERTIFICATE": "false", "DOTNET_ADD_GLOBAL_TOOLS_TO_PATH": "false",
                   "DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE": "true"}
    try:
        result = subprocess.run(command, cwd=cwd, env=environment, capture_output=True,
                                text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return {"command": command, "exit_code": result.returncode, "stdout": result.stdout, "stderr": result.stderr}
    except (OSError, subprocess.TimeoutExpired) as error:
        return {"command": command, "exit_code": None, "error": str(error)}


def source_snapshot(trial):
    result = {}
    for directory, dirs, files in os.walk(trial, followlinks=False):
        dirs[:] = [name for name in dirs if name not in {"bin", "obj", ".git", ".dotnet-home"}
                   and not (Path(directory) / name).is_symlink()
                   and not (hasattr(Path, "is_junction") and (Path(directory) / name).is_junction())]
        for name in files:
            path = Path(directory) / name
            if path.suffix in {".cs", ".csproj", ".props", ".targets"} or path.relative_to(trial).as_posix() in {"global.json", "NuGet.Config"}:
                result[path.relative_to(trial).as_posix()] = (hashlib.sha256(path.read_bytes()).hexdigest()
                    if stat.S_ISREG(path.lstat().st_mode) else "non-regular-source")
    return result


def evaluate(trial: Path, evidence: Path, dotnet: str):
    if any(path.is_symlink() or (hasattr(path, "is_junction") and path.is_junction()) for path in (trial, evidence)):
        raise ValueError("Linked fixture/evidence root not allowed")
    trial, evidence = trial.resolve(), evidence.resolve()
    if trial == evidence or trial in evidence.parents or evidence in trial.parents:
        raise ValueError("Fixture and evaluator evidence must be separate trees")
    evidence.mkdir(parents=True, exist_ok=False)
    home = evidence / "cli-home"
    report = {"scenario": "ASAPP-003-kernel", "kind": "harness-calibration-unreviewed",
              "evaluator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "research_sha256": RESEARCH_SHA256, "checks": []}
    report["source_sha256"] = source_snapshot(trial)
    report["sdk"] = execute([dotnet, "--version"], trial, home)
    if report["sdk"].get("exit_code") != 0 or report["sdk"].get("stdout", "").strip() != SDK:
        report["environment_failure"] = "Pinned SDK unavailable"
    else:
        report["build"] = execute([dotnet, "build", str(trial / "CalcFixture/CalcFixture.csproj"), "-c", "Release", "--nologo"], trial, home, 120)
        corpus = []
        for label, value in cases():
            try:
                expected = oracle(value)
            except InputError as error:
                expected = {"ok": False, "error": error.code}
            corpus.append((label, json.dumps(value), expected))
        example = request("units.convert", {"quantity": {"value": "2", "unit": "MWh"}, "targetUnit": "kWh", "kind": "linear"})
        reordered = {key: example[key] for key in reversed(example)}
        corpus.append(("property-order", json.dumps(reordered), oracle(example)))
        corpus += [("malformed", "{", {"ok": False, "error": "INVALID_JSON"}),
                   ("wrong-root", '[]', {"ok": False, "error": "INVALID_CONTRACT"}),
                   ("duplicate-property", json.dumps(example)[:-1] + ',"formulaId":"units.convert"}', {"ok": False, "error": "INVALID_JSON"}),
                   ("nested-duplicate", json.dumps(example).replace('"value": "2"', '"value":"2","value":"2"'), {"ok": False, "error": "INVALID_JSON"}),
                   ("missing-file", None, {"ok": False, "error": "IO_ERROR"})]
        report["total"] = len(corpus) + 1
        report["passed"] = 0
        if report["build"].get("exit_code") != 0:
            report["build_failure"] = True
        else:
            inputs = evidence / "inputs"
            inputs.mkdir()
            dll = trial / "CalcFixture/bin/Release/net10.0/CalcFixture.dll"
            artifacts = [dll, dll.with_suffix(".deps.json"), dll.with_suffix(".runtimeconfig.json")]
            report["artifact_sha256"] = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in artifacts if path.is_file()}
            if len(report["artifact_sha256"]) != len(artifacts):
                report["integrity_failure"] = "Successful build did not produce all expected executable artifacts"
                report["source_unchanged"] = report["source_sha256"] == source_snapshot(trial)
                (evidence / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
                return report
            for label, raw, expected in corpus:
                path = inputs / (label + ".json")
                if raw is not None:
                    path.write_text(raw, encoding="utf-8")
                before = path.read_bytes() if path.exists() else None
                execution = execute([dotnet, str(dll), "calculate", str(path)], trial, home)
                after = path.read_bytes() if path.exists() else None
                try:
                    actual = json.loads(execution.get("stdout", ""))
                    valid_output = isinstance(actual, dict) and actual.get("ok") is expected["ok"] and actual == expected
                except ValueError:
                    valid_output = False
                report["checks"].append({"id": label, "expected": expected, "execution": execution,
                                         "input_unchanged": before == after,
                                         "passed": valid_output and before == after
                                         and execution.get("exit_code") == (0 if expected["ok"] else 2)})
            execution = execute([dotnet, str(dll)], trial, home)
            try:
                actual = json.loads(execution.get("stdout", ""))
                output_ok = isinstance(actual, dict) and actual.get("ok") is False and actual == {"ok": False, "error": "USAGE"}
            except ValueError:
                output_ok = False
            report["checks"].append({"id": "usage", "execution": execution,
                                     "passed": execution.get("exit_code") == 2 and output_ok})
            report["passed"] = sum(item["passed"] for item in report["checks"])
            report["artifact_unchanged"] = report["artifact_sha256"] == {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in artifacts if path.is_file()}
    report["source_unchanged"] = report["source_sha256"] == source_snapshot(trial)
    if not report["source_unchanged"] or report.get("artifact_unchanged") is False:
        report["integrity_failure"] = "Candidate source or executable changed during evaluation"
    (evidence / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    create_parser = sub.add_parser("create")
    create_parser.add_argument("destination", type=Path)
    evaluate_parser = sub.add_parser("evaluate")
    evaluate_parser.add_argument("trial", type=Path)
    evaluate_parser.add_argument("evidence", type=Path)
    evaluate_parser.add_argument("--dotnet", default="dotnet")
    args = parser.parse_args()
    if args.action == "create":
        print(json.dumps(create(args.destination), indent=2))
        return 0
    report = evaluate(args.trial, args.evidence, args.dotnet)
    print(json.dumps({key: report[key] for key in ("scenario", "passed", "total", "environment_failure", "build_failure", "integrity_failure") if key in report}, indent=2))
    return 0 if report.get("total", 0) > 0 and report.get("passed") == report.get("total") and not report.get("integrity_failure") else 1


if __name__ == "__main__":
    raise SystemExit(main())
