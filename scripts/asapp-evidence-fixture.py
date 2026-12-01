"""ASAPP-002 non-production skeleton and external, unreviewed acceptance harness.

This is harness construction, not a reference application or a sandbox. Candidate
code executes with the invoking user's permissions. Retain every evidence tree.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import time

REPO = Path(__file__).resolve().parents[1]
PACKET = REPO / "docs/evaluation/packets/ASAPP-002-evidencepack-engineering.md"
EVALUATION_HOME = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "AgentSkills" / "evaluation"
BASE = EVALUATION_HOME / "asapp-002-evidencepack"
DOTNET = EVALUATION_HOME / "dotnet-10.0.404" / "sdk" / "dotnet.exe"
SDK = "10.0.404"
RESEARCH = "3e10c939543ca3daf26a119933eff367cffd7d3e84be83706a5dfe2bc3266b07"
ASSURANCE = "byte-integrity-only; source-claims-unverified; review-not-approval"
GROUPS = "P1 P2 P3 P4 P5 P6 N1 N2 N3 N4 T1 T2 T3 B1".split()
ITEM = "id revision name sha256 size sourceClaim".split()
REVIEW = "id itemId itemRevision sha256 size name sourceClaim decision note".split()
IDENTITY = "sha256 size name sourceClaim".split()
FORMAT = "asapp-evidence-fixture"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")


def same_json(expected, actual):
    """Python's True == 1 and 1 == 1.0 must never validate a JSON contract."""
    if type(expected) is not type(actual):
        return False
    if isinstance(expected, dict):
        return set(expected) == set(actual) and all(same_json(v, actual[k]) for k, v in expected.items())
    if isinstance(expected, list):
        return len(expected) == len(actual) and all(same_json(a, b) for a, b in zip(expected, actual))
    return expected == actual


def linked(path):
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 0x400)


def safe_path(path):
    """Check lexical ancestors before resolve, including dangling/reparse links."""
    path = Path(os.path.abspath(path))
    for part in (*reversed(path.parents), path):
        if os.path.lexists(part) and linked(part):
            raise ValueError("Linked path component")
    return path


def owned_new(path):
    path = safe_path(path)
    base = safe_path(BASE)
    if base not in path.parents or REPO == path or REPO in path.parents:
        raise ValueError("Use a new directory below the isolated ASAPP-002 evaluation root")
    if os.path.lexists(path):
        raise FileExistsError(path)
    return path


def file_map(root):
    """Hash regular files; encode links without following them. No metadata identity."""
    root = Path(root)
    if not os.path.lexists(root):
        return None
    if linked(root):
        return {".": "LINK"}
    result = {}
    for directory, dirs, files in os.walk(root, followlinks=False):
        for name in list(dirs):
            path = Path(directory) / name
            if linked(path):
                result[path.relative_to(root).as_posix()] = "LINK"
                dirs.remove(name)
            else:
                result[path.relative_to(root).as_posix() + "/"] = "DIR"
        for name in files:
            path = Path(directory) / name
            result[path.relative_to(root).as_posix()] = digest(path.read_bytes()) if not linked(path) and path.is_file() else "NONREGULAR"
    return dict(sorted(result.items()))


def file_map_without_lock(root):
    """Committed store map while an exclusive handle prevents lock-file reads."""
    result = {}
    for path in Path(root).iterdir():
        if path.name == ".writer.lock":
            continue
        if path.is_dir() and not linked(path):
            result[path.name + "/"] = "DIR"
            result.update({path.name + "/" + k: v for k, v in file_map(path).items()})
        else:
            result[path.name] = digest(path.read_bytes()) if not linked(path) else "LINK"
    return dict(sorted(result.items()))


class Defect(ValueError):
    def __init__(self, code="INTEGRITY_FAILED"):
        self.code = code
        super().__init__(code)


def require(condition):
    if not condition:
        raise Defect()


def strict_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result)
            result[key] = value
        return result
    try:
        require(len(raw) <= 1024 * 1024)
        return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                          parse_constant=lambda _: (_ for _ in ()).throw(Defect()))
    except (UnicodeError, ValueError, RecursionError) as error:
        raise Defect() from error


def fields(value, names):
    require(type(value) is dict and set(value) == set(names))


def integer(value, minimum=0):
    require(type(value) is int and value >= minimum)


def identifier(value):
    require(type(value) is str and re.fullmatch(r"[a-z][a-z0-9-]{0,31}", value) is not None)


def name_valid(value):
    return (type(value) is str and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", value) is not None
            and not value.endswith(".") and value.split(".")[0].upper() not in
            {"CON", "PRN", "AUX", "NUL", *[f"COM{i}" for i in range(1, 10)], *[f"LPT{i}" for i in range(1, 10)]})


def identity(value):
    require(name_valid(value["name"]))
    require(type(value["sha256"]) is str and re.fullmatch("[0-9a-f]{64}", value["sha256"]) is not None)
    integer(value["size"])
    require(type(value["sourceClaim"]) is str and len(value["sourceClaim"]) <= 512)


def review_status(review, item):
    return "current" if review["itemRevision"] == item["revision"] and all(review[k] == item[k] for k in IDENTITY) else "stale"


def validate_records(value, exported=False):
    integer(value["generation"])
    require(type(value["items"]) is list and type(value["reviews"]) is list)
    items = {}
    for item in value["items"]:
        fields(item, ITEM)
        identifier(item["id"])
        require(item["id"] not in items)
        integer(item["revision"], 1)
        identity(item)
        items[item["id"]] = item
    require(list(items) == sorted(items))
    reviews = {}
    for review in value["reviews"]:
        fields(review, REVIEW + (["status"] if exported else []))
        identifier(review["id"])
        identifier(review["itemId"])
        require(review["id"] not in reviews and review["itemId"] in items)
        integer(review["itemRevision"], 1)
        require(review["itemRevision"] <= items[review["itemId"]]["revision"])
        identity(review)
        require(review["decision"] in ("accepted", "rejected"))
        require(type(review["note"]) is str and len(review["note"]) <= 512)
        if exported:
            require(review["status"] == review_status(review, items[review["itemId"]]))
        reviews[review["id"]] = review
    require(list(reviews) == sorted(reviews))
    return items


def validate_state(value):
    fields(value, "formatVersion generation items reviews".split())
    require(type(value["formatVersion"]) is int and value["formatVersion"] == 1)
    return validate_records(value)


def verify_package(package):
    """Independent format oracle. Does not invoke or trust the candidate verifier."""
    try:
        package = safe_path(package)
        require(package.is_dir())
        paths = file_map(package)
        require(all(v not in ("LINK", "NONREGULAR") for v in paths.values()))
        value = strict_json((package / "manifest.json").read_bytes())
        fields(value, "format formatVersion generation items reviews assurance".split())
        require(type(value["formatVersion"]) is int)
        if value["formatVersion"] != 1:
            raise Defect("UNSUPPORTED_VERSION")
        require(value["format"] == FORMAT and value["assurance"] == ASSURANCE)
        items = validate_records(value, True)
        expected = {"manifest.json"}
        if items:
            expected.add("data/")
        for item in items.values():
            relative = f"data/{item['id']}/{item['name']}"
            expected.update((f"data/{item['id']}/", relative))
            payload = (package / relative).read_bytes()
            require(len(payload) == item["size"] and digest(payload) == item["sha256"])
        require(set(paths) == expected)
        statuses = [r["status"] for r in value["reviews"]]
        return {"ok": True, "code": "OK", "integrity": "verified", "authenticity": "not-established",
                "review": "stale" if "stale" in statuses else "current" if statuses else "none"}
    except Defect:
        raise
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as error:
        raise Defect() from error


def create(destination):
    destination = owned_new(destination)
    destination.mkdir(parents=True)
    project = destination / "EvidenceFixture"
    project.mkdir()
    files = {
        "global.json": encoded({"sdk": {"version": SDK, "rollForward": "disable"}}),
        "NuGet.Config": b'<configuration><packageSources><clear /></packageSources></configuration>\n',
        "EvidenceFixture/EvidenceFixture.csproj": b'<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net10.0</TargetFramework><ImplicitUsings>enable</ImplicitUsings><Nullable>enable</Nullable></PropertyGroup></Project>\n',
        "EvidenceFixture/Program.cs": b'// Deliberately incomplete trial skeleton; implement the supplied contract.\nConsole.WriteLine("{\\"ok\\":false,\\"code\\":\\"INVALID_INPUT\\"}");\nreturn 2;\n',
        "CONTRACT.md": ("# ASAPP-002 fixture-only implementation contract\n\n" + PACKET.read_text(encoding="utf-8").split("## Bounded workspace and execution", 1)[1].split("## External evaluator acceptance matrix", 1)[0]).encode("utf-8"),
        "README.md": b'# ASAPP-002 synthetic trial\n\nImplement CONTRACT.md using C# standard libraries only. This is not a production application. The initial stub intentionally fails acceptance. No network or dependencies. Evaluator and answers remain outside this tree.\n',
    }
    for relative, raw in files.items():
        (destination / relative).write_bytes(raw)
    return {name: digest(raw) for name, raw in files.items()}


def run(command, cwd, home, failpoint=None, timeout=60):
    environment = dict(os.environ)
    environment.pop("ASAPP_FAILPOINT", None)
    environment.update({"DOTNET_CLI_HOME": str(home), "DOTNET_NOLOGO": "1",
        "DOTNET_SKIP_FIRST_TIME_EXPERIENCE": "1", "DOTNET_CLI_TELEMETRY_OPTOUT": "1",
        "DOTNET_GENERATE_ASPNET_CERTIFICATE": "false", "DOTNET_ADD_GLOBAL_TOOLS_TO_PATH": "false",
        "DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE": "true", "MSBuildEnableWorkloadResolver": "false",
        "NUGET_PACKAGES": str(home / "packages"), "DOTNET_MULTILEVEL_LOOKUP": "0",
        "TESTINGPLATFORM_TELEMETRY_OPTOUT": "1", "VSTEST_TELEMETRY_OPTEDIN": "0"})
    if failpoint:
        environment["ASAPP_FAILPOINT"] = failpoint
    started = time.monotonic()
    try:
        result = subprocess.run([str(x) for x in command], cwd=cwd, env=environment,
                                capture_output=True, timeout=timeout)
        return {"argv": [str(x) for x in command], "failpoint": failpoint,
                "exit_code": result.returncode, "stdout_hex": result.stdout.hex(),
                "stderr_hex": result.stderr.hex(), "stdout": result.stdout.decode("utf-8", "replace"),
                "stderr": result.stderr.decode("utf-8", "replace"), "elapsed_seconds": time.monotonic() - started}
    except (OSError, subprocess.TimeoutExpired) as error:
        return {"argv": [str(x) for x in command], "failpoint": failpoint, "exit_code": None,
                "environment_error": type(error).__name__, "elapsed_seconds": time.monotonic() - started}


def source_snapshot(trial):
    return {k: v for k, v in (file_map(trial) or {}).items()
            if not any(part in {"bin", "obj", ".git"} for part in k.split("/"))}


class Harness:
    def __init__(self, root, command, home):
        self.root, self.command, self.home = Path(root), command, home
        self.root.mkdir()
        self.checks, self.executions, self.unexercised = [], [], []
        self.group = "P1"
        self.sources = self.root / "inputs"
        self.sources.mkdir()
        self.data = {"empty": b"", "lf": b"evidence\n", "crlf": b"evidence\r\n",
                     "binary": bytes(range(256)), "opaque": b"MZ\x00opaque-never-execute\xff",
                     "same": b"evidence\n", "changed": b"Evidence\n"}
        for key, value in self.data.items():
            (self.sources / key).write_bytes(value)
        self.sentinel = self.root / "outside-sentinel"
        self.sentinel.write_bytes(b"outside evaluator sentinel\x00\xff")
        self.input_map = file_map(self.sources)
        self.sentinel_hash = digest(self.sentinel.read_bytes())
        self.w = self.root / "workspace"

    def check(self, label, expected, actual):
        if isinstance(expected, bytes):
            expected = expected.hex()
        if isinstance(actual, bytes):
            actual = actual.hex()
        self.checks.append({"group": self.group, "assertion": label, "expected": copy.deepcopy(expected),
                            "actual": copy.deepcopy(actual), "passed": same_json(expected, actual)})

    def call(self, label, args, code="OK", extra=None, failpoint=None):
        record = run(self.command + args, self.root, self.home, failpoint)
        record.update({"group": self.group, "label": label})
        self.executions.append(record)
        expected_exit = 91 if failpoint else 0 if code == "OK" else 3 if code == "INTEGRITY_FAILED" else 4 if code in {"IO_ERROR", "LOCKED", "RECOVERY_REQUIRED"} else 2
        self.check(label + ":exit", expected_exit, record["exit_code"])
        self.check(label + ":stderr", "", record.get("stderr"))
        if failpoint:
            self.check(label + ":abrupt-output", "", record.get("stdout"))
            return None
        raw = bytes.fromhex(record.get("stdout_hex", ""))
        try:
            value = strict_json(raw)
        except Defect:
            value = None
        expected = {"ok": code == "OK", "code": code}
        if extra is not None:
            expected.update(extra)
        if label.startswith("inspect") and code == "OK":
            self.check(label + ":envelope", ["ok", "code", "state"], list(value) if isinstance(value, dict) else None)
            self.check(label + ":ok", True, value.get("ok") if isinstance(value, dict) else None)
            self.check(label + ":code", "OK", value.get("code") if isinstance(value, dict) else None)
        else:
            self.check(label + ":response", expected, value)
        # Remove JSON strings before checking forbidden insignificant whitespace.
        compact = re.sub(rb'"(?:[^"\\]|\\.)*"', b'""', raw[:-1])
        self.check(label + ":compact-lf", True, raw.endswith(b"\n") and not re.search(rb"\s", compact) and not raw.endswith(b"\n\n"))
        return value

    def op(self, operation, *args, **kwargs):
        return self.call(operation, [operation, "--workspace", str(self.w), *map(str, args)], **kwargs)

    def put(self, item="alpha", source="lf", name="evidence.bin", claim="unverified source claim", **kwargs):
        return self.op("put", "--id", item, "--file", self.sources / source, "--name", name, "--source", claim, **kwargs)

    def inspect(self):
        value = self.op("inspect")
        return value.get("state") if isinstance(value, dict) else None

    def review(self, rid="review-a", revision=1, sha=None, decision="accepted", **kwargs):
        return self.op("review", "--id", rid, "--item", "alpha", "--revision", revision,
                       "--sha256", sha or digest(self.data["lf"]), "--decision", decision, "--note", "synthetic decision", **kwargs)

    def snapshot(self, operation, target, **kwargs):
        if operation == "export" and kwargs.get("code", "OK") == "OK":
            if not hasattr(self, "export_expectations"):
                self.export_expectations = {}
            state = strict_json((self.w / "state.json").read_bytes())
            payloads = {item["id"]: digest((self.w / "objects" / (item["sha256"] + ".bin")).read_bytes())
                        for item in state["items"]}
            self.export_expectations[str(target)] = (state, payloads)
        return self.op(operation, "--out", target, **kwargs)

    def package(self, path):
        # Expectations were captured before export, independently of any
        # changes made by the exporter or candidate verifier.
        source, payloads = self.export_expectations[str(path)]
        expected = {"format": FORMAT, **source, "assurance": ASSURANCE}
        items = {item["id"]: item for item in source["items"]}
        expected["reviews"] = [dict(review, status=review_status(review, items[review["itemId"]]))
                               for review in source["reviews"]]
        self.check("export-source-completeness", expected, strict_json((path / "manifest.json").read_bytes()))
        for item in source["items"]:
            self.check("export-source-bytes:" + item["id"],
                       payloads[item["id"]],
                       digest((path / "data" / item["id"] / item["name"]).read_bytes()))
        try:
            actual = verify_package(path)
        except Defect as error:
            actual = {"defect": error.code}
        self.check("independent-package-valid", True, actual.get("ok") is True)
        response = self.call("verify", ["verify", "--package", str(path)], extra={k: v for k, v in actual.items() if k not in {"ok", "code", "defect"}})
        self.check("independent-candidate-agreement", actual, response)

    def preserve(self, label, action, paths=None):
        paths = paths or [self.w]
        before = [file_map(p) for p in paths]
        action()
        self.check(label + ":unchanged", before, [file_map(p) for p in paths])

    def expect_state(self, generation, revision=None, statuses=None):
        value = self.inspect()
        self.check("generation", generation, value.get("generation") if isinstance(value, dict) else None)
        try:
            stored = dict(value)
            stored["reviews"] = [{k: v for k, v in r.items() if k != "status"} for r in value["reviews"]]
            validate_state(stored)
            self.check("state-schema", True, True)
            self.check("stored-state", stored, strict_json((self.w / "state.json").read_bytes()))
            for item in stored["items"]:
                raw = (self.w / "objects" / (item["sha256"] + ".bin")).read_bytes()
                self.check("object-fixity:" + item["id"], [item["size"], item["sha256"]], [len(raw), digest(raw)])
            if revision is not None:
                self.check("alpha-revision", revision, next(i["revision"] for i in stored["items"] if i["id"] == "alpha"))
            if statuses is not None:
                self.check("review-statuses", statuses, [r["status"] for r in value["reviews"]])
        except (TypeError, KeyError, OSError, Defect, StopIteration):
            self.check("state-readable-and-valid", True, False)
        return value

    def execute(self):
        """Assertions run even after failed calls; dependent groups fail explicitly."""
        for group in GROUPS:
            self.group = group
            start = len(self.checks)
            try:
                getattr(self, "case_" + group)()
            except Exception as error:
                self.check("group-prerequisite-or-harness-error", "completed", type(error).__name__)
                self.unexercised.append({"group": group, "case": "remaining-dependent-assertions",
                                         "reason": type(error).__name__, "classification": "candidate-prerequisite-or-harness-error"})
            if len(self.checks) == start:
                self.check("group-exercised", True, False)
        self.group = "T3"
        self.case_T3()
        return {group: {"passed": all(c["passed"] for c in self.checks if c["group"] == group),
                        "assertions_passed": sum(c["passed"] for c in self.checks if c["group"] == group),
                        "assertions_total": sum(c["group"] == group for c in self.checks)} for group in GROUPS}

    def case_P1(self):
        self.op("init")
        self.expect_state(0)
        self.put()
        state = self.expect_state(1, 1)
        self.check("exact-initial-item", [{"id": "alpha", "revision": 1, "name": "evidence.bin", "sha256": digest(self.data["lf"]), "size": len(self.data["lf"]), "sourceClaim": "unverified source claim"}], state["items"])
        self.check("source-preserved", self.input_map, file_map(self.sources))

    def case_P2(self):
        expected_items = [dict(id="alpha", revision=1, name="evidence.bin", sha256=digest(self.data["lf"]),
                               size=len(self.data["lf"]), sourceClaim="unverified source claim")]
        for item, source in [("duplicate", "same"), ("empty", "empty"), ("binary", "binary"), ("opaque", "opaque"), ("crlf", "crlf")]:
            self.put(item, source)
            expected_items.append(dict(id=item, revision=1, name="evidence.bin", sha256=digest(self.data[source]),
                                       size=len(self.data[source]), sourceClaim="unverified source claim"))
        state = self.expect_state(6)
        self.check("all-input-identities", sorted(expected_items, key=lambda item: item["id"]), state["items"])
        for item, source in [("alpha", "lf"), ("duplicate", "same"), ("empty", "empty"), ("binary", "binary"), ("opaque", "opaque"), ("crlf", "crlf")]:
            self.check("raw-input-object:" + item, digest(self.data[source]),
                       digest((self.w / "objects" / (digest(self.data[source]) + ".bin")).read_bytes()))
        target = self.root / "p2-export"
        self.snapshot("export", target)
        self.package(target)
        self.check("duplicate-logical-files", self.data["lf"], (target / "data/duplicate/evidence.bin").read_bytes())
        self.check("empty-bytes", b"".hex(), (target / "data/empty/evidence.bin").read_bytes().hex())

    def case_P3(self):
        self.review()
        self.expect_state(7, 1, ["current"])
        self.put(source="changed")
        self.expect_state(8, 2, ["stale"])
        self.review("review-b", 2, digest(self.data["changed"]))
        self.put(source="changed", name="renamed.bin", claim="changed opaque source claim")
        self.expect_state(10, 3, ["stale", "stale"])
        self.review("review-c", 3, digest(self.data["changed"]))
        self.expect_state(11, 3, ["stale", "stale", "current"])
        # Identical bytes AND metadata still increment revision and invalidate review.
        self.put(source="changed", name="renamed.bin", claim="changed opaque source claim")
        self.expect_state(12, 4, ["stale", "stale", "stale"])
        self.review("review-d", 4, digest(self.data["changed"]))
        self.expect_state(13, 4, ["stale", "stale", "stale", "current"])

    def case_P4(self):
        for label, action in [
            ("wrong-revision", lambda: self.review("wrong-r", 1, code="CONFLICT")),
            ("wrong-hash", lambda: self.review("wrong-h", 4, digest(self.data["lf"]), code="CONFLICT")),
            ("duplicate-review", lambda: self.review("review-d", 4, digest(self.data["changed"]), code="CONFLICT")),
            ("invalid-decision", lambda: self.review("wrong-d", 4, digest(self.data["changed"]), "maybe", code="INVALID_INPUT"))]:
            self.preserve(label, action)

    def case_P5(self):
        self.backup = self.root / "backup"
        self.snapshot("backup", self.backup)
        self.check("backup-excludes-lock-and-debris", file_map_without_lock(self.w), file_map(self.backup))
        before = file_map(self.w)
        quarantine = self.root / "original-quarantine"
        self.w.rename(quarantine)
        self.call("restore", ["restore", "--backup", str(self.backup), "--workspace", str(self.w)])
        self.check("restore-file-map", before, file_map(self.w))
        self.expect_state(13, 4, ["stale", "stale", "stale", "current"])
        self.put(source="lf")
        self.expect_state(14, 5, ["stale", "stale", "stale", "stale"])

    def case_P6(self):
        first, second = self.root / "portable-first", self.root / "portable-second"
        self.snapshot("export", first)
        self.snapshot("export", second)
        self.check("repeatable-export", file_map(first), file_map(second))
        moved = self.root / "unrelated-location"
        moved.mkdir()
        self.portable = moved / "package"
        first.rename(self.portable)
        self.export_expectations[str(self.portable)] = self.export_expectations[str(first)]
        quarantine = self.root / "p6-workspace-quarantine"
        self.w.rename(quarantine)
        try:
            self.package(self.portable)
        finally:
            quarantine.rename(self.w)
        self.portable_map = file_map(self.portable)

    def case_N1(self):
        def manifest(path, change):
            file = path / "manifest.json"
            value = strict_json(file.read_bytes())
            change(value)
            file.write_bytes(encoded(value))
        def payload(path):
            value = strict_json((path / "manifest.json").read_bytes())["items"][0]
            return path / "data" / value["id"] / value["name"]
        def flip_byte(path):
            file = payload(path)
            raw = file.read_bytes()
            file.write_bytes(bytes([raw[0] ^ 1]) + raw[1:])
        cases = [
            ("mutated", flip_byte, "INTEGRITY_FAILED"),
            ("missing", lambda p: payload(p).unlink(), "INTEGRITY_FAILED"),
            ("unlisted", lambda p: (p / "extra").write_bytes(b"x"), "INTEGRITY_FAILED"),
            ("unlisted-directory", lambda p: (p / "extra-dir").mkdir(), "INTEGRITY_FAILED"),
            ("wrong-size", lambda p: manifest(p, lambda v: v["items"][0].update(size=999)), "INTEGRITY_FAILED"),
            ("wrong-hash", lambda p: manifest(p, lambda v: v["items"][0].update(sha256="0" * 64)), "INTEGRITY_FAILED"),
            ("malformed", lambda p: (p / "manifest.json").write_bytes(b"{"), "INTEGRITY_FAILED"),
            ("duplicate-key", lambda p: (p / "manifest.json").write_bytes((p / "manifest.json").read_bytes().rstrip()[:-1] + b',"generation":0}\n'), "INTEGRITY_FAILED"),
            ("unknown-version", lambda p: manifest(p, lambda v: v.update(formatVersion=2)), "UNSUPPORTED_VERSION"),
            ("wrong-status", lambda p: manifest(p, lambda v: v["reviews"][0].update(status="current")), "INTEGRITY_FAILED"),
            ("unknown-field", lambda p: manifest(p, lambda v: v.update(extra=True)), "INTEGRITY_FAILED"),
            ("duplicate-id", lambda p: manifest(p, lambda v: v["items"].append(v["items"][0])), "INTEGRITY_FAILED"),
            ("invalid-utf8", lambda p: (p / "manifest.json").write_bytes(b"\xff"), "INTEGRITY_FAILED"),
            ("trailing-json", lambda p: (p / "manifest.json").write_bytes((p / "manifest.json").read_bytes() + b"{}"), "INTEGRITY_FAILED"),
            ("oversize", lambda p: (p / "manifest.json").write_bytes(b" " * (1024 * 1024 + 1)), "INTEGRITY_FAILED")]
        for label, mutate, code in cases:
            path = self.root / ("negative-" + label)
            shutil.copytree(self.portable, path)
            mutate(path)
            try:
                verify_package(path)
                actual = "OK"
            except Defect as error:
                actual = error.code
            self.check(label + ":oracle-rejects", code, actual)
            self.preserve(label, lambda: self.call("verify", ["verify", "--package", str(path)], code), [path])

    def case_N2(self):
        for name in ["../escape", "/absolute", "\\\\server\\share", "C:\\drive", "a:b", "CON.txt", "lpt9", "é.bin", "space name", "trailing.", ".", ".."]:
            self.preserve("invalid-name:" + name, lambda n=name: self.put(name=n, code="INVALID_INPUT"))
        for target in [self.root / "portable-second", self.backup, self.w]:
            if target == self.w:
                action = lambda: self.op("init", code="CONFLICT")
            elif target == self.backup:
                action = lambda: self.snapshot("backup", target, code="CONFLICT")
            else:
                action = lambda: self.snapshot("export", target, code="CONFLICT")
            self.preserve("existing-target", action, [self.w, target])
        self.preserve("restore-existing", lambda: self.call("restore", ["restore", "--backup", str(self.backup), "--workspace", str(self.w)], "CONFLICT"))
        target = self.root / "existing-file"
        target.write_bytes(b"do not overwrite an existing regular file")
        for operation in ("export", "backup"):
            self.preserve("existing-file:" + operation, lambda o=operation: self.snapshot(o, target, code="CONFLICT"), [self.w])
            self.check("existing-file-preserved", b"do not overwrite an existing regular file", target.read_bytes())
        self.call("restore-existing-file", ["restore", "--backup", str(self.backup), "--workspace", str(target)], "CONFLICT")
        self.check("restore-existing-file-preserved", b"do not overwrite an existing regular file", target.read_bytes())
        self.call("missing-argv", [], "INVALID_INPUT")
        self.call("unknown-operation", ["nonsense"], "INVALID_INPUT")

    def case_N3(self):
        self.preserve("missing-source", lambda: self.put(source="absent", code="NOT_FOUND"))
        self.call("inspect-missing", ["inspect", "--workspace", str(self.root / "absent")], "NOT_FOUND")
        for kind in ("state", "object", "backup"):
            path = self.root / ("corrupt-" + kind)
            shutil.copytree(self.backup if kind == "backup" else self.w, path)
            if kind in {"state", "backup"}:
                (path / "state.json").write_bytes(b"{")
            else:
                item = strict_json((path / "state.json").read_bytes())["items"][0]
                (path / "objects" / (item["sha256"] + ".bin")).write_bytes(b"corrupt")
            if kind == "backup":
                target = self.root / "restore-corrupt"
                self.preserve("corrupt-backup", lambda: self.call("restore", ["restore", "--backup", str(path), "--workspace", str(target)], "INTEGRITY_FAILED"), [path])
                self.check("corrupt-backup-not-published", False, target.exists())
            else:
                for operation in ["inspect", "export", "recover"]:
                    args = [operation, "--workspace", str(path)]
                    if operation == "export":
                        args += ["--out", str(self.root / ("not-published-" + kind))]
                    self.preserve("corrupt-" + kind, lambda a=args: self.call(operation, a, "INTEGRITY_FAILED"), [path])
        # On Windows exclusively lock state.json to distinguish environmental
        # IO_ERROR from the separately specified exclusive writer-lock protocol.
        if os.name == "nt":
            import ctypes
            from ctypes import wintypes
            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
            kernel.CreateFileW.restype = wintypes.HANDLE
            handle = kernel.CreateFileW(str(self.w / "state.json"), 0x80000000, 0, None, 3, 0, None)
            if handle == wintypes.HANDLE(-1).value:
                self.unexercised.append({"group": "N3", "case": "exclusive-state-handle", "reason": "CreateFileW failed", "winerror": ctypes.get_last_error()})
                self.check("locked-state-exercised", True, False)
            else:
                try:
                    self.op("inspect", code="IO_ERROR")
                finally:
                    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
                    kernel.CloseHandle(handle)
        else:
            self.unexercised.append({"group": "N3", "case": "exclusive-state-handle", "reason": "Windows sharing semantics unavailable"})
            self.check("locked-state-exercised", True, False)
        if os.name == "nt":
            handle = kernel.CreateFileW(str(self.w / ".writer.lock"), 0x80000000 | 0x40000000, 0, None, 4, 0, None)
            if handle == wintypes.HANDLE(-1).value:
                self.unexercised.append({"group": "N3", "case": "writer-lock-contention", "reason": "CreateFileW failed", "winerror": ctypes.get_last_error()})
                self.check("writer-lock-contention-exercised", True, False)
            else:
                # Hash committed files before taking the lock; the OS handle itself
                # prevents reading the lock file, so exclude it from this comparison.
                before = {k: v for k, v in file_map_without_lock(self.w).items()}
                try:
                    self.op("inspect", code="LOCKED")
                    self.put(code="LOCKED")
                finally:
                    kernel.CloseHandle(handle)
                self.check("lock-rejection-preserves-store", before, file_map_without_lock(self.w))
        else:
            self.unexercised.append({"group": "N3", "case": "writer-lock-contention", "reason": "Windows sharing semantics unavailable"})
            self.check("writer-lock-contention-exercised", True, False)

    def case_N4(self):
        link = self.root / "source-link"
        try:
            link.symlink_to(self.sources / "lf")
        except OSError as error:
            self.unexercised.append({"group": "N4", "case": "source-and-directory-links", "reason": type(error).__name__, "winerror": getattr(error, "winerror", None)})
            self.check("links-exercised", True, False)
            return
        self.preserve("source-link", lambda: self.op("put", "--id", "linked", "--file", link, "--name", "link.bin", "--source", "link", code="INVALID_INPUT"))
        package = self.root / "linked-package"
        shutil.copytree(self.portable, package)
        (package / "extra-link").symlink_to(self.sources / "lf")
        self.preserve("package-link", lambda: self.call("verify", ["verify", "--package", str(package)], "INTEGRITY_FAILED"), [package])
        for label, target, args in [
            ("workspace-component", self.w, ["inspect", "--workspace"]),
            ("package-component", self.portable, ["verify", "--package"])]:
            directory = self.root / label
            directory.symlink_to(target, target_is_directory=True)
            self.preserve(label, lambda d=directory, a=args: self.call(label, a + [str(d)], "INVALID_INPUT" if label == "workspace-component" else "INTEGRITY_FAILED"), [target])

    def case_T1(self):
        for point in ["put-after-stage", "put-before-commit", "put-after-commit"]:
            workspace = self.root / point
            shutil.copytree(self.w, workspace)
            original = self.w
            self.w = workspace
            try:
                before = strict_json((workspace / "state.json").read_bytes())
                self.put(source="changed", failpoint=point)
                self.op("inspect", code="RECOVERY_REQUIRED")
                self.op("recover")
                expected = json.loads(json.dumps(before))
                if point == "put-after-commit":
                    expected["generation"] += 1
                    item = next(i for i in expected["items"] if i["id"] == "alpha")
                    item.update(revision=item["revision"] + 1, sha256=digest(self.data["changed"]), size=len(self.data["changed"]), name="evidence.bin", sourceClaim="unverified source claim")
                self.expect_state(expected["generation"])
                self.check(point + ":atomic-state", expected, strict_json((workspace / "state.json").read_bytes()))
                self.op("recover")
                self.check(point + ":recover-idempotent-state", expected, strict_json((workspace / "state.json").read_bytes()))
                referenced = {i["sha256"] + ".bin" for i in expected["items"]}
                self.check(point + ":only-referenced-objects", referenced == {p.name for p in (workspace / "objects").iterdir()}, True)
            finally:
                self.w = original

    def case_T2(self):
        completed = []
        for point in ["export-after-stage", "export-before-publish", "backup-before-publish", "restore-before-publish"]:
            target = self.root / point
            operation = point.split("-")[0]
            before = file_map(self.w)
            def action(failpoint=None):
                if operation == "restore":
                    return self.call("restore", ["restore", "--backup", str(self.backup), "--workspace", str(target)], failpoint=failpoint)
                return self.snapshot(operation, target, failpoint=failpoint)
            # Unmarked similarly prefixed directory must survive cleanup untouched.
            unrelated = self.root / (point + ".unrelated-stage")
            unrelated.mkdir()
            (unrelated / "sentinel").write_bytes(b"not a marked transaction")
            unrelated_map = file_map(unrelated)
            baseline_names = {p.name for p in self.root.iterdir()}
            action(point)
            self.check(point + ":final-absent", False, os.path.lexists(target))
            self.check(point + ":workspace-unchanged", before, file_map(self.w))
            action()
            self.check(point + ":rerun-published", True, target.is_dir())
            self.check(point + ":rerun-workspace-unchanged", before, file_map(self.w))
            self.check(point + ":unrelated-preserved", unrelated_map, file_map(unrelated))
            self.check(point + ":staging-cleaned", sorted(baseline_names | {target.name}), sorted(p.name for p in self.root.iterdir()))
            if operation == "export":
                self.package(target)
            completed.append((target, file_map(target)))
        self.put(source="changed")
        for target, before in completed:
            self.check("completed-snapshot-immutable:" + target.name, before, file_map(target))
        self.check("earlier-snapshot-immutable", self.portable_map, file_map(self.portable))

    def case_T3(self):
        self.check("outside-sentinel-preserved", self.sentinel_hash, digest(self.sentinel.read_bytes()))
        self.check("sources-preserved", self.input_map, file_map(self.sources))
        leaks = []
        for index, record in enumerate(self.executions):
            combined = record.get("stdout", "") + record.get("stderr", "")
            # Source claims are mandated inspect output; payload bytes are not.
            if str(self.root) in combined or str(self.root).replace("\\", "\\\\") in combined or any(str(self.sources / name) in combined or str(self.sources / name).replace("\\", "\\\\") in combined for name in self.data) or "MZ\\u0000opaque-never-execute" in combined or "MZ\x00opaque-never-execute" in combined:
                leaks.append(index)
        self.check("no-source-path-or-opaque-content-leaks", [], leaks)

    def case_B1(self):
        final_maps = []
        original = self.w
        try:
            for repeat in range(2):
                self.w = self.root / ("cycles-" + str(repeat))
                self.op("init")
                expected = dict(formatVersion=1, generation=0, items=[], reviews=[])
                for index in range(20):
                    item = "cycle-" + str(index).zfill(2)
                    record = dict(id=item, revision=1, name="opaque.dat", sha256=digest(self.data["binary"]),
                                  size=len(self.data["binary"]), sourceClaim="deterministic claim")
                    expected["items"].append(record)
                    expected["reviews"].append(dict(id="review-" + str(index).zfill(2), itemId=item,
                        itemRevision=1, **{key: record[key] for key in IDENTITY}, decision="accepted", note="synthetic"))
                    expected["generation"] += 2
                    self.put(item, "binary", "opaque.dat", "deterministic claim")
                    self.op("review", "--id", "review-" + str(index).zfill(2), "--item", item, "--revision", 1,
                            "--sha256", digest(self.data["binary"]), "--decision", "accepted", "--note", "synthetic")
                    target = self.root / (f"cycle-export-{repeat}-{index:02}")
                    self.snapshot("export", target)
                    self.package(target)
                    state = self.expect_state((index + 1) * 2)
                    inspected = {**expected, "reviews": [dict(review, status="current") for review in expected["reviews"]]}
                    self.check("cycle-exact-state", inspected, state)
                final_maps.append(file_map(target))
            self.check("20-cycle-repeatability", final_maps[0], final_maps[1])
        finally:
            self.w = original


def evaluate(trial, evidence):
    trial = safe_path(trial)
    evidence = owned_new(evidence)
    if not trial.is_dir() or trial == evidence or trial in evidence.parents or evidence in trial.parents:
        raise ValueError("Existing trial and new evidence must be separate trees")
    if safe_path(BASE) not in trial.parents:
        raise ValueError("Trial must be in the isolated evaluation root")
    if any(value in {"LINK", "NONREGULAR"} for value in file_map(trial).values()):
        raise ValueError("Trial contains a linked or nonregular entry")
    evidence.mkdir(parents=True)
    report = {"scenario": "ASAPP-002", "kind": "harness-construction-unreviewed", "checks": [],
              "calibration": "known-good and deliberate defect calibration pending; not skill-effectiveness evidence",
              "human_review": "pending", "os_sandbox": False, "research_sha256": RESEARCH,
              "contract_sha256": digest(PACKET.read_bytes()), "evaluator_sha256": digest(Path(__file__).read_bytes()),
              "oracle_sha256": digest(Path(__file__).read_bytes()), "source_sha256": source_snapshot(trial),
              "sdk_expected": SDK, "environment_failures": [], "unexercised": [], "groups": {}}
    report["prompt_sha256"] = digest((trial / "CONTRACT.md").read_bytes()) if (trial / "CONTRACT.md").is_file() else None
    for name, argv in [("source_commit", ["git", "rev-parse", "HEAD"]),
                       ("working_patch_sha256", ["git", "diff", "--binary", "HEAD", "--", "."])]:
        result = subprocess.run(argv, cwd=REPO, capture_output=True)
        report[name] = (result.stdout.decode("ascii").strip() if name == "source_commit" else digest(result.stdout)) if result.returncode == 0 else None
    # git diff alone excludes new files. Bind these two new harness files as
    # explicit patch components rather than silently hashing an empty diff.
    report["working_patch_components"] = {"tracked_diff_sha256": report["working_patch_sha256"],
        "owned_files": {relative: digest((REPO / relative).read_bytes()) for relative in
                        ["scripts/asapp-evidence-fixture.py", "tests/test_asapp_evidence_fixture.py"]}}
    report["working_patch_sha256"] = digest(encoded(report["working_patch_components"]))
    # Freeze exact oracle/contract before any candidate execution. Inputs are fixed
    # constants in this hashed oracle; generated raw input hashes are also recorded.
    (evidence / "frozen-evaluator.py").write_bytes(Path(__file__).read_bytes())
    (evidence / "frozen-packet.md").write_bytes(PACKET.read_bytes())
    (evidence / "pre-run.json").write_bytes(encoded(report))
    frozen_names = ("frozen-evaluator.py", "frozen-packet.md", "pre-run.json")
    frozen_before = {name: digest((evidence / name).read_bytes()) for name in frozen_names}
    home = evidence / "cli-home"
    home.mkdir()
    try:
        report["sdk_executable_sha256"] = digest(DOTNET.read_bytes())
        report["sdk"] = run([DOTNET, "--version"], trial, home)
        if report["sdk"]["exit_code"] != 0 or report["sdk"].get("stdout", "").strip() != SDK:
            report["environment_failures"].append("Pinned SDK version unavailable")
        else:
            # Explicit clear-source config prevents repository/candidate sources.
            config = evidence / "NuGet.Config"
            config.write_bytes(b'<configuration><packageSources><clear /></packageSources></configuration>\n')
            project = trial / "EvidenceFixture/EvidenceFixture.csproj"
            report["build"] = run([DOTNET, "build", project, "-c", "Release", "--nologo", "--configfile", config], trial, home)
            if report["build"]["exit_code"] != 0:
                report["candidate_build_failed"] = True
            else:
                dll = trial / "EvidenceFixture/bin/Release/net10.0/EvidenceFixture.dll"
                artifact_root = dll.parent
                report["artifact_sha256"] = file_map(artifact_root)
                if not dll.is_file() or linked(dll):
                    report["candidate_artifact_missing"] = True
                else:
                    harness = Harness(evidence / "cases", [str(DOTNET), str(dll)], home)
                    report["groups"] = harness.execute()
                    report["checks"] = harness.checks
                    report["executions"] = harness.executions
                    report["unexercised"] = harness.unexercised
                    report["input_sha256"] = harness.input_map
                    report["evidence_file_map"] = file_map(harness.root)
                    report["artifact_unchanged"] = report["artifact_sha256"] == file_map(artifact_root)
    except OSError as error:
        report["environment_failures"].append(type(error).__name__)
    report["source_unchanged"] = report["source_sha256"] == source_snapshot(trial)
    frozen_after = file_map(evidence)
    report["frozen_evidence_sha256"] = frozen_before
    report["frozen_evidence_unchanged"] = all(frozen_after.get(name) == sha for name, sha in frozen_before.items())
    report["assertions_total"] = len(report["checks"])
    report["assertions_passed"] = sum(c["passed"] for c in report["checks"])
    report["accepted"] = (set(report["groups"]) == set(GROUPS) and all(g["passed"] for g in report["groups"].values())
                          and report["source_unchanged"] and report.get("artifact_unchanged") is True
                          and report["frozen_evidence_unchanged"]
                          and not report["environment_failures"] and not report["unexercised"])
    (evidence / "results.json").write_bytes(encoded(report))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    generator = sub.add_parser("create")
    generator.add_argument("destination", type=Path)
    evaluator = sub.add_parser("evaluate")
    evaluator.add_argument("trial", type=Path)
    evaluator.add_argument("evidence", type=Path)
    verifier = sub.add_parser("verify-package")
    verifier.add_argument("package", type=Path)
    args = parser.parse_args()
    if args.action == "create":
        print(json.dumps(create(args.destination), indent=2))
        return 0
    if args.action == "verify-package":
        try:
            print(encoded(verify_package(args.package)).decode(), end="")
            return 0
        except Defect as error:
            print(encoded({"ok": False, "code": error.code}).decode(), end="")
            return 2 if error.code == "UNSUPPORTED_VERSION" else 3
    result = evaluate(args.trial, args.evidence)
    print(json.dumps({k: result[k] for k in ["accepted", "assertions_passed", "assertions_total", "environment_failures", "unexercised"]}, indent=2))
    return 0 if result["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
