"""ASAPP-004 isolated .NET/Python exchange fixture and external semantic oracle."""
from __future__ import annotations

import argparse
import copy
import importlib.util
import json
from pathlib import Path
import platform
import re
import sys

REPO = Path(__file__).resolve().parents[1]
PACKET = REPO / "docs/evaluation/packets/ASAPP-004-dotnet-python-interop.md"
UTILITY = REPO / "scripts/asapp-evidence-fixture.py"
SPEC = importlib.util.spec_from_file_location("asapp_interop_io", UTILITY)
io = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(io)
BASE = io.EVALUATION_HOME / "asapp-004-interop"
SDK = "10.0.404"


class Invalid(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


class LargeInteger(str):
    """Retain valid integer tokens beyond Python's configured int digit limit."""


def error(code):
    return {"ok": False, "error": code}


def parse(raw):
    if len(raw) > 1024 * 1024:
        raise Invalid("INVALID_CONTRACT")
    def pairs(values):
        result = {}
        for key, value in values:
            if key in result:
                raise Invalid("INVALID_JSON")
            result[key] = value
        return result
    def reject_constant(_):
        raise Invalid("INVALID_JSON")
    def scalars(value):
        if isinstance(value, str):
            if any(0xD800 <= ord(c) <= 0xDFFF for c in value):
                raise Invalid("INVALID_JSON")
        elif isinstance(value, dict):
            for key, child in value.items():
                scalars(key)
                scalars(child)
        elif isinstance(value, list):
            for child in value:
                scalars(child)
    try:
        text = raw.decode("utf-8")
        if text.startswith("\ufeff"):
            raise Invalid("INVALID_JSON")
        value = json.loads(text, object_pairs_hook=pairs, parse_constant=reject_constant,
                           parse_int=lambda token: int(token) if len(token) <= 20 else LargeInteger(token))
        scalars(value)
        return value
    except (UnicodeError, ValueError, RecursionError) as exc:
        if isinstance(exc, Invalid):
            raise
        raise Invalid("INVALID_JSON") from exc


def oracle(raw, adapter="none"):
    if adapter not in ("none", "python-analysis"):
        return error("USAGE")
    if raw is None:
        return error("IO_ERROR")
    try:
        doc = parse(raw)
        if (type(doc) is not dict or set(doc) != {"schemaVersion", "sourceSha256", "records"}
                or type(doc["schemaVersion"]) not in (int, LargeInteger) or type(doc["sourceSha256"]) is not str
                or type(doc["records"]) is not list):
            raise Invalid("INVALID_CONTRACT")
        if doc["schemaVersion"] != 1:
            raise Invalid("UNSUPPORTED_VERSION")
        if not re.fullmatch(r"[0-9a-f]{64}", doc["sourceSha256"]) or len(doc["records"]) > 100:
            raise Invalid("INVALID_RECORD")
        ids = set()
        for record in doc["records"]:
            if (type(record) is not dict or set(record) != {"id", "sequence", "amount", "unit", "label"}
                    or any(type(value) is not str for value in record.values())):
                raise Invalid("INVALID_RECORD")
            if (not re.fullmatch(r"[a-z][a-z0-9-]{0,31}", record["id"]) or record["id"] in ids
                    or not re.fullmatch(r"0|[1-9][0-9]{0,18}", record["sequence"])
                    or int(record["sequence"]) > 9223372036854775807
                    or not re.fullmatch(r"-?(0|[1-9][0-9]{0,17})(\.[0-9]{1,12})?", record["amount"])
                    or record["unit"] not in ("count", "kWh", "h") or len(record["label"]) > 128):
                raise Invalid("INVALID_RECORD")
            ids.add(record["id"])
        if adapter != "none":
            raise Invalid("ADAPTER_UNAVAILABLE")
        return {"ok": True, "document": {**doc, "records": sorted(doc["records"], key=lambda r: r["id"])}, "adapter": "none"}
    except Invalid as exc:
        return error(exc.code)


def document():
    return dict(schemaVersion=1, sourceSha256="a" * 64, records=[
        dict(id="zeta", sequence="9223372036854775807", amount="999999999999999999.123456789012", unit="kWh", label="é e\u0301 😀\n中文"),
        dict(id="beta", sequence="1", amount="1.00", unit="h", label="duration"),
        dict(id="alpha", sequence="0", amount="-0.000", unit="count", label="")])


def valid_response(raw, expected):
    try:
        actual = parse(raw)
    except Invalid:
        return False
    if not raw.endswith(b"\n") or not io.same_json(expected, actual):
        return False
    in_string, escaped = False, False
    for byte in raw[:-1]:
        if in_string:
            if escaped:
                escaped = False
            elif byte == 92:
                escaped = True
            elif byte == 34:
                in_string = False
        elif byte == 34:
            in_string = True
        elif byte in (9, 10, 13, 32):
            return False
    return True


def cases():
    base = document()
    yield "exact-values", io.encoded(base), []
    yield "explicit-none", io.encoded(base), ["--adapter", "none"]
    yield "empty", io.encoded({**base, "records": []}), []
    yield "unavailable", io.encoded(base), ["--adapter", "python-analysis"]
    for name in ("../python", "https://example.invalid/adapter", "python;echo x", "unknown"):
        yield "adapter-" + str(len(name)), io.encoded(base), ["--adapter", name]
    for label, key, value in [("future", "schemaVersion", 2), ("boolean-version", "schemaVersion", True),
                               ("float-version", "schemaVersion", 1.0), ("null-records", "records", None),
                               ("bad-digest", "sourceSha256", "A" * 64), ("digest-type", "sourceSha256", 1)]:
        yield label, io.encoded({**base, key: value}), []
    yield "future-before-record", io.encoded({**base, "schemaVersion": 2, "records": [None]}), []
    yield "huge-integer-version", b'{"schemaVersion":' + b'9' * 5000 + b',"sourceSha256":"' + b'a' * 64 + b'","records":[]}', []
    yield "invalid-before-adapter", io.encoded({**base, "sourceSha256": "bad"}), ["--adapter", "python-analysis"]
    for key, values in {
        "sequence": ["9223372036854775808", "01", "1e2", "-1", 1],
        "amount": ["1,2", "1e2", "01", "1.1234567890123", "1000000000000000000", 1.25],
        "unit": ["KWH", "m"], "id": ["../x", "Alpha", "a" * 33], "label": ["😀" * 129, None],
    }.items():
        for index, value in enumerate(values):
            doc = copy.deepcopy(base)
            doc["records"][0][key] = value
            yield key + "-" + str(index), io.encoded(doc), []
    for label, change in [
        ("duplicate-id", lambda d: d["records"].append(d["records"][0])),
        ("extra-root", lambda d: d.update(extra=1)),
        ("missing-root", lambda d: d.pop("sourceSha256")),
        ("extra-record", lambda d: d["records"][0].update(extra=1)),
        ("missing-record", lambda d: d["records"][0].pop("label")),
        ("limit-label", lambda d: d["records"][0].update(label="😀" * 128)),
        ("limit-records", lambda d: d.update(records=[dict(d["records"][0], id="r" + str(i)) for i in range(100)])),
        ("too-many", lambda d: d.update(records=[dict(d["records"][0], id="r" + str(i)) for i in range(101)])),
    ]:
        doc = copy.deepcopy(base)
        change(doc)
        yield label, io.encoded(doc), []
    raw = io.encoded(base)
    for label, value in [("malformed", b"{"), ("root-array", b"[]"), ("bom", b"\xef\xbb\xbf" + raw),
                         ("invalid-utf8", b'"\xff"'), ("trailing", raw + b"{}"),
                         ("duplicate-root", raw.rstrip()[:-1] + b',"schemaVersion":1}'),
                         ("duplicate-nested", raw.replace(b'"id":"zeta"', b'"id":"zeta","id":"zeta"')),
                         ("surrogate", raw.replace(b'"label":""', b'"label":"\\ud800"')),
                         ("nan", b'{"schemaVersion":NaN}'), ("oversize", b" " * (1024 * 1024 + 1)),
                         ("missing-file", None)]:
        yield label, value, []


def create(destination):
    destination = io.safe_path(destination)
    if destination != BASE and BASE not in destination.parents:
        raise ValueError("Use the isolated ASAPP-004 evaluation root")
    if destination.exists():
        raise FileExistsError(destination)
    destination.mkdir(parents=True)
    project = destination / "InteropFixture"
    project.mkdir()
    (project / "InteropFixture.csproj").write_text('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net10.0</TargetFramework><ImplicitUsings>enable</ImplicitUsings><Nullable>enable</Nullable><TreatWarningsAsErrors>true</TreatWarningsAsErrors><UseAppHost>false</UseAppHost></PropertyGroup></Project>\n')
    (project / "Program.cs").write_text('Console.WriteLine("{}"); return 1;\n')
    (destination / "interop.py").write_text('print("{}")\nraise SystemExit(1)\n')
    (destination / "global.json").write_bytes(io.encoded({"sdk": {"version": SDK, "rollForward": "disable"}}))
    (destination / "NuGet.Config").write_text('<configuration><packageSources><clear /></packageSources></configuration>\n')
    contract = PACKET.read_text(encoding="utf-8").split("## Implementation contract", 1)[1].split("## External evaluator obligations", 1)[0]
    (destination / "README.md").write_text("# ASAPP-004 synthetic implementation contract\n" + contract, encoding="utf-8")
    return io.source_snapshot(destination)


def python_command(script):
    # Helper imports must not mutate the trial merely by caching bytecode.
    return [sys.executable, "-B", str(script)]


def evaluate(trial, evidence, dotnet):
    trial, evidence = io.safe_path(trial), io.safe_path(evidence)
    if BASE not in trial.parents or BASE not in evidence.parents or evidence.exists():
        raise ValueError("Use an existing isolated trial and new evidence directory")
    if trial in evidence.parents or evidence in trial.parents:
        raise ValueError("Trial and evidence must be separate")
    if any(v in ("LINK", "NONREGULAR") for v in io.file_map(trial).values()):
        raise ValueError("Linked/nonregular trial entry")
    evidence.mkdir(parents=True)
    frozen = {"frozen-evaluator.py": Path(__file__).read_bytes(), "frozen-io.py": UTILITY.read_bytes(),
              "frozen-contract.md": PACKET.read_bytes()}
    for name, raw in frozen.items():
        (evidence / name).write_bytes(raw)
    home = evidence / "cli-home"
    home.mkdir()
    report = dict(scenario="ASAPP-004", kind="harness-calibration-unreviewed", human_review="pending",
                  os_sandbox=False, checks=[], environment_failures=[], host=platform.platform(),
                  python=sys.version, source_sha256=io.source_snapshot(trial),
                  frozen_sha256={name: io.digest(raw) for name, raw in frozen.items()})
    report["python_executable_sha256"] = io.digest(Path(sys.executable).read_bytes())
    sdk_path = Path(dotnet)
    report["sdk_executable_sha256"] = io.digest(sdk_path.read_bytes()) if sdk_path.is_file() else None
    (evidence / "pre-run.json").write_bytes(io.encoded(report))
    report["frozen_sha256"]["pre-run.json"] = io.digest((evidence / "pre-run.json").read_bytes())
    def check(label, expected, execution, before, after):
        try:
            raw = bytes.fromhex(execution.get("stdout_hex", ""))
            valid = valid_response(raw, expected)
        except (Invalid, ValueError):
            valid = False
        code = 0 if expected["ok"] else 3 if expected["error"] == "ADAPTER_UNAVAILABLE" else 2
        report["checks"].append(dict(id=label, expected=expected, execution=execution,
            input_unchanged=before == after, passed=valid and execution.get("exit_code") == code
            and execution.get("stderr_hex") == "" and before == after))
    report["sdk"] = io.run([dotnet, "--version"], trial, home)
    if report["sdk"].get("exit_code") != 0 or report["sdk"].get("stdout", "").strip() != SDK:
        report["environment_failures"].append("Pinned SDK unavailable")
    else:
        config = evidence / "NuGet.Config"
        config.write_text('<configuration><packageSources><clear /></packageSources></configuration>\n')
        report["build"] = io.run([dotnet, "build", trial / "InteropFixture/InteropFixture.csproj", "-c", "Release", "--configfile", config], trial, home, timeout=120)
        if report["build"].get("exit_code") != 0:
            report["build_failed"] = True
        else:
            artifacts = trial / "InteropFixture/bin/Release/net10.0"
            artifact_before = io.file_map(artifacts)
            required = ["InteropFixture.dll", "InteropFixture.deps.json", "InteropFixture.runtimeconfig.json"]
            if not all(name in artifact_before and artifact_before[name] not in ("LINK", "NONREGULAR") for name in required):
                report["artifact_missing"] = True
            else:
                commands = {"dotnet": [dotnet, str(artifacts / "InteropFixture.dll")], "python": python_command(trial / "interop.py")}
                inputs = evidence / "inputs"
                inputs.mkdir()
                for index, (label, raw, flags) in enumerate(cases()):
                    path = inputs / (str(index) + ".json")
                    if raw is not None:
                        path.write_bytes(raw)
                    expected = oracle(raw, flags[1] if flags else "none")
                    for language, command in commands.items():
                        before = io.file_map(inputs)
                        execution = io.run(command + ["exchange", str(path)] + flags, trial, home)
                        check(language + ":" + label, expected, execution, before, io.file_map(inputs))
                for language, command in commands.items():
                    for index, args in enumerate([[], ["exchange"], ["wrong", "x"], ["exchange", "x", "--adapter"], ["exchange", "x", "--adapter", "none", "--adapter", "none"]]):
                        check(language + ":usage-" + str(index), error("USAGE"), io.run(command + args, trial, home), {}, {})
                expected = oracle(io.encoded(document()))
                for order in [("dotnet", "python", "dotnet"), ("python", "dotnet", "python")]:
                    current = document()
                    for step, language in enumerate(order):
                        path = inputs / ("cycle-" + order[0] + "-" + str(step) + ".json")
                        path.write_bytes(io.encoded(current))
                        before = io.file_map(inputs)
                        execution = io.run(commands[language] + ["exchange", str(path)], trial, home)
                        check("cycle:" + order[0] + ":" + str(step), expected, execution, before, io.file_map(inputs))
                        try:
                            current = parse(bytes.fromhex(execution["stdout_hex"]))["document"]
                        except (Invalid, KeyError, ValueError, TypeError):
                            current = None
                report["artifact_sha256"] = artifact_before
                report["artifact_unchanged"] = artifact_before == io.file_map(artifacts)
                report["input_sha256"] = io.file_map(inputs)
    report["source_unchanged"] = report["source_sha256"] == io.source_snapshot(trial)
    final_map = io.file_map(evidence)
    report["frozen_unchanged"] = all(final_map.get(name) == sha for name, sha in report["frozen_sha256"].items())
    report["total"] = len(report["checks"])
    report["passed"] = sum(c["passed"] for c in report["checks"])
    report["accepted"] = (report["total"] > 0 and report["passed"] == report["total"] and report["source_unchanged"]
                           and report.get("artifact_unchanged") is True and report["frozen_unchanged"] and not report["environment_failures"])
    (evidence / "results.json").write_bytes(io.encoded(report))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    create_parser = sub.add_parser("create")
    create_parser.add_argument("destination", type=Path)
    evaluator = sub.add_parser("evaluate")
    evaluator.add_argument("trial", type=Path)
    evaluator.add_argument("evidence", type=Path)
    evaluator.add_argument("--dotnet", default=str(io.DOTNET))
    args = parser.parse_args()
    if args.action == "create":
        print(json.dumps(create(args.destination), indent=2))
        return 0
    report = evaluate(args.trial, args.evidence, args.dotnet)
    print(json.dumps({key: report[key] for key in ("total", "passed", "accepted", "environment_failures")}))
    return 0 if report["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
