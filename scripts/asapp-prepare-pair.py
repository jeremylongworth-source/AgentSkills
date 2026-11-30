"""Prepare an external, pinned A/B fixture pair without running an agent."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import types


REPO = Path(__file__).resolve().parents[1]
BASELINE = "45f314d2a3d3201dd5a0304a3a4f3a5f23a905a2"
EXTERNAL = "a273ceb823340c260b796ef49113b399430472a9"
EVALUATOR_SHA256 = "1517dfc823956c828ae2b1b7db6f323571ecc2c49fe3c6a3028388550b4f22be"
evaluator_path = REPO / "scripts/asapp-fixture.py"
evaluator_source = evaluator_path.read_bytes()
if hashlib.sha256(evaluator_source).hexdigest() != EVALUATOR_SHA256:
    raise ValueError("Frozen evaluator changed; review a new pin before preparing trials")
fixture = types.ModuleType("asapp_fixture")
fixture.__file__ = str(evaluator_path)
exec(compile(evaluator_source, str(evaluator_path), "exec"), fixture.__dict__)

BASE_SKILLS = {
    "N1": ("unit-test-generation", "api-contract-design"),
    "N2": ("unit-test-generation",),
    "E1": ("unit-test-generation",),
    "R1": ("unit-test-generation", "integration-test-plan"),
    "B1": ("unit-test-generation", "api-contract-design"),
    "U1": ("unit-test-generation", "api-contract-design", "error-handling-contracts"),
}
EXTERNAL_SKILLS = {
    "N1": ("plugins/dotnet/skills/csharp-expert",),
    "N2": ("plugins/dotnet/skills/msbuild",),
    "E1": ("plugins/dotnet-test/skills/run-tests", "plugins/dotnet-test/skills/platform-detection"),
    "R1": ("plugins/dotnet/skills/csharp-expert",),
    "B1": ("plugins/dotnet/skills/csharp-expert",),
    "U1": ("plugins/dotnet/skills/csharp-expert",),
}


def git(root: Path, *arguments: str) -> bytes:
    return subprocess.run(["git", "-C", str(root), *arguments],
                          check=True, capture_output=True).stdout


def skill_files(root: Path, revision: str, prefix: str) -> dict[str, bytes]:
    """Read only inert text from committed blobs, never checkout hooks/scripts."""
    files = {}
    listing = git(root, "ls-tree", "-r", revision, "--", prefix).decode("utf-8")
    for line in listing.splitlines():
        header, name = line.split("\t", 1)
        mode, kind, _ = header.split()
        relative = Path(name).relative_to(prefix)
        if mode != "100644" or kind != "blob" or relative.suffix not in {".md", ".yaml", ".yml"}:
            raise ValueError(f"Unreviewed guidance file type: {name}")
        if ".." in relative.parts or relative.is_absolute():
            raise ValueError("Guidance path escapes its skill")
        files[relative.as_posix()] = git(root, "show", f"{revision}:{name}")
    if "SKILL.md" not in files:
        raise ValueError(f"Missing committed entry point: {prefix}")
    return files


def prepare(destination: Path, scenario: str, external_repo: Path, replica: int) -> dict:
    if scenario not in BASE_SKILLS or replica < 1:
        raise ValueError("Unknown scenario or invalid replica")
    destination = destination.resolve()
    if fixture.inside(destination, REPO):
        raise ValueError("Trial pairs must be outside AgentSkills")
    # Resolve all guidance before creating a directory. The external repository
    # is a read-only source cache, not a plugin installation or executable input.
    base = {name: skill_files(REPO, BASELINE, f"skills/{name}") for name in BASE_SKILLS[scenario]}
    extra = {Path(prefix).name: skill_files(external_repo, EXTERNAL, prefix)
             for prefix in EXTERNAL_SKILLS[scenario]}
    destination.mkdir(parents=True, exist_ok=False)
    manifest = {
        "scenario": scenario, "replica": replica, "kind": "comparison-unreviewed",
        "baseline_revision": BASELINE, "external_revision": EXTERNAL,
        "evaluator_sha256": fixture.digest(REPO / "scripts/asapp-fixture.py"),
        "preparer_sha256": fixture.digest(Path(__file__).resolve()),
        "dispatch_order": ["a", "b"] if replica % 2 else ["b", "a"],
        "budget": {"tool_calls": 30, "seconds": 600},
        "native_routing_test": False, "model": "inherited-host-default-not-exposed",
        "effort": "inherited-host-default-not-exposed", "conditions": {},
    }
    for condition in ("a", "b"):
        trial = destination / condition
        inputs = fixture.create_fixture(trial, scenario)
        fixture.write_json(destination / f"{condition}-inputs.json", inputs)
        guidance = {**base, **(extra if condition == "b" else {})}
        hashes = {}
        for name, files in guidance.items():
            for relative, contents in files.items():
                target = trial / "guidance" / name / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(contents)
                hashes[target.relative_to(trial).as_posix()] = fixture.digest(target)
        manifest["conditions"][condition] = {"fixture_inputs": inputs, "guidance_sha256": hashes}
    a_inputs = manifest["conditions"]["a"]["fixture_inputs"]
    b_inputs = manifest["conditions"]["b"]["fixture_inputs"]
    if a_inputs != b_inputs:
        raise RuntimeError("Unmatched fixture inputs; pair must not run")
    fixture.write_json(destination / "pair-manifest.json", manifest)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", choices=BASE_SKILLS)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--external-repo", type=Path, required=True)
    parser.add_argument("--replica", type=int, required=True)
    args = parser.parse_args()
    manifest = prepare(args.destination, args.scenario, args.external_repo, args.replica)
    print(json.dumps({"scenario": args.scenario, "replica": args.replica,
                      "dispatch_order": manifest["dispatch_order"],
                      "evaluator_sha256": manifest["evaluator_sha256"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
