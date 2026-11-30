"""Evaluate completed paired submissions without launching agents or overwriting evidence."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import types


REPO = Path(__file__).resolve().parents[1]
fixture = None
fixture_source_sha256 = None


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_verified_fixture(expected: str):
    global fixture, fixture_source_sha256
    path = REPO / "scripts/asapp-fixture.py"
    source = path.read_bytes()
    if hashlib.sha256(source).hexdigest() != expected:
        raise ValueError("Evaluator differs from prepared pair; no evaluator code executed")
    if fixture is None or fixture_source_sha256 != expected:
        fixture = types.ModuleType("asapp_fixture")
        fixture.__file__ = str(path)
        exec(compile(source, str(path), "exec"), fixture.__dict__)
        fixture_source_sha256 = expected
    return fixture


def linked(path: Path) -> bool:
    return path.is_symlink() or (hasattr(path, "is_junction") and path.is_junction())


def entry_exists(path: Path) -> bool:
    try:
        path.lstat()
        return True
    except FileNotFoundError:
        return False


def preflight(root: Path, manifest: dict) -> list[str]:
    failures = []
    if manifest.get("evaluator_sha256") != digest(REPO / "scripts/asapp-fixture.py"):
        failures.append("evaluator differs from prepared pair")
        return failures
    load_verified_fixture(manifest["evaluator_sha256"])
    for condition in ("a", "b"):
        trial = root / condition
        if linked(trial) or not trial.is_dir() or linked(trial / "guidance"):
            failures.append(f"{condition}: trial or guidance root is linked or missing")
            continue
        if linked(trial / "agent-report.md") or not (trial / "agent-report.md").is_file():
            failures.append(f"{condition}: missing agent report")
        expected = manifest["conditions"][condition]
        try:
            if linked(root / f"{condition}-inputs.json"):
                raise ValueError("Linked baseline")
            original = json.loads((root / f"{condition}-inputs.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            original = None
        if original != expected["fixture_inputs"]:
            failures.append(f"{condition}: evaluator baseline record changed")
        inventory = fixture.tree_snapshot(trial / "guidance")
        actual = {"guidance/" + relative: item["sha256"]
                  for relative, item in inventory.items() if item["type"] == "file"}
        if any(item["type"] not in {"file", "directory"} for item in inventory.values()):
            failures.append(f"{condition}: guidance contains links or special files")
        if actual != expected["guidance_sha256"]:
            failures.append(f"{condition}: supplied guidance changed")
    return failures


def score(root: Path, dotnet: str) -> dict:
    if linked(root):
        raise ValueError("Linked pair root is not allowed")
    root = root.resolve()
    if root == REPO or REPO in root.parents:
        raise ValueError("Trial pairs must be outside AgentSkills")
    if linked(root / "pair-manifest.json"):
        raise ValueError("Linked pair manifest is not allowed")
    manifest_hash = digest(root / "pair-manifest.json")
    manifest = json.loads((root / "pair-manifest.json").read_text(encoding="utf-8"))
    summary_path = root / "pair-summary.json"
    if entry_exists(summary_path) or any(entry_exists(root / f"{c}-evidence") for c in ("a", "b")):
        raise FileExistsError("Pair already has evidence; preserve it rather than rerun in place")
    failures = preflight(root, manifest)
    if failures:
        raise ValueError("Unscored protocol failure: " + "; ".join(failures))
    report_hashes = {condition: digest(root / condition / "agent-report.md") for condition in ("a", "b")}
    summary = {"scenario": manifest["scenario"], "replica": manifest["replica"],
               "kind": "comparison-unreviewed", "human_review": "pending",
               "scorer_sha256": fixture.digest(Path(__file__).resolve()),
               "evaluator_sha256": manifest["evaluator_sha256"], "conditions": {}}
    for condition in manifest["dispatch_order"]:
        result = fixture.evaluate(root / condition, root / f"{condition}-evidence", dotnet,
                                  manifest["scenario"], root / f"{condition}-inputs.json",
                                  run_kind="comparison-unreviewed")
        environment_failure = result.get("environment_failure")
        passed, total = result.get("passed"), result.get("total")
        summary["conditions"][condition] = {
            "passed": passed, "total": total,
            "percent": 100 * passed / total if total and not environment_failure else None,
            "environment_failure": environment_failure,
            "manual_review_required": result.get("manual_review_required"),
            "agent_report_sha256": report_hashes[condition],
        }
    a, b = (summary["conditions"][c]["percent"] for c in ("a", "b"))
    summary["post_evaluation_protocol_failures"] = preflight(root, manifest)
    if (linked(root / "pair-manifest.json") or not (root / "pair-manifest.json").is_file()
            or digest(root / "pair-manifest.json") != manifest_hash):
        summary["post_evaluation_protocol_failures"].append("pair manifest changed during evaluation")
    for condition, expected in report_hashes.items():
        path = root / condition / "agent-report.md"
        if linked(path) or not path.is_file() or digest(path) != expected:
            summary["post_evaluation_protocol_failures"].append(f"{condition}: agent report changed during evaluation")
    summary["protocol_checks_passed"] = not summary["post_evaluation_protocol_failures"]
    summary["paired_improvement_points"] = (b - a if a is not None and b is not None
                                            and summary["protocol_checks_passed"] else None)
    with summary_path.open("x", encoding="utf-8") as output:
        output.write(json.dumps(summary, indent=2) + "\n")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pair", type=Path)
    parser.add_argument("--dotnet", default="dotnet")
    args = parser.parse_args()
    summary = score(args.pair, args.dotnet)
    print(json.dumps(summary, indent=2))
    # A submission's failing acceptance check is a result, not an evaluator error.
    return 1 if summary["post_evaluation_protocol_failures"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
