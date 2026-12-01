"""Run the local OpenApps suites and replay the archived file handoff."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import BadZipFile, ZipFile

COMMAND_TIMEOUT = 300


def run_app(app, *arguments, expected=0, returns_json=True):
    result = subprocess.run(
        [sys.executable, "-B", app.name, *map(str, arguments)],
        cwd=app.parent, capture_output=True, timeout=COMMAND_TIMEOUT,
    )
    if result.returncode != expected:
        diagnostics = (result.stderr or result.stdout).decode("utf-8", errors="replace").strip()
        raise ValueError(f"{app.name} {arguments[0]} exited {result.returncode}, expected {expected}: {diagnostics}")
    if not returns_json:
        return None
    try:
        return json.loads(result.stdout)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError(f"{app.name} {arguments[0]} returned invalid JSON") from error


def verify_exchange(root):
    databridge = root / "DataBridge" / "databridge.py"
    calcbench = root / "CalcBench" / "calcbench.py"
    archive_path = databridge.with_name("PMGateAI_APP006_DataBridge_GapClosure_v0_2.zip")
    with TemporaryDirectory(prefix="openapps-handoff-") as directory, ZipFile(archive_path) as archive:
        scratch = Path(directory)
        source, profile = scratch / "source.csv", scratch / "profile.json"
        source.write_bytes(archive.read("fixtures/source.csv"))
        profile.write_bytes(archive.read("examples/profile.json"))
        job = scratch / "job"
        manifest = run_app(databridge, "map", source, profile, job, expected=1)
        if (manifest["accepted_rows"], manifest["quarantined_rows"]) != (3, 7):
            raise ValueError("Unexpected mapping counts")
        handoff = scratch / "handoff"
        subprocess.run(
            [sys.executable, "-B", str(databridge), "export-calcbench",
             str(job), "1", str(handoff), "--allow-quarantine"], check=True, timeout=COMMAND_TIMEOUT,
        )
        request = handoff / "request.json"
        lineage = json.loads((handoff / "lineage.json").read_bytes())
        if lineage["request_sha256"] != hashlib.sha256(request.read_bytes()).hexdigest():
            raise ValueError("Handoff request digest does not match lineage")
        result = run_app(calcbench, "calculate", request)
        if result != json.loads(archive.read("examples/calcbench-result.json")):
            raise ValueError("CalcBench result differs from the archived record")
        print("DataBridge to CalcBench matched the archived record (165 items).")
        verify_report_and_bag(root / "ReportForge/reportforge.py", root / "EvidencePack/evidencepack.py",
                              calcbench, handoff, result, 165)


def verify_report_and_bag(narrate, dossier, calcbench, handoff, result, expected_items):
    calculation = handoff / "calculation.json"
    calculation.write_text(json.dumps(result), encoding="utf-8")
    definition = handoff / "definition.json"
    definition.write_text(json.dumps({
        "version": "0.2.0", "execution_allowed": False, "report_id": "inventory-handoff",
        "title": "Inventory handoff", "as_of": "2026-11-28T00:00:00Z", "commentary": [],
        "sources": [{
            "id": "quantix", "path": calculation.name,
            "payload_sha256": hashlib.sha256(calculation.read_bytes()).hexdigest(),
            "record_id": result["record_sha256"], "native_status": result["calculation"]["status"],
            "source_created_at": None, "producer": {}, "native_contract": {},
            "gaps": [], "review_requirements": [], "provenance_refs": [],
            "claims": [{"label": "Operating reorder point",
                        "pointer": "/calculation/results/operating/display_decimal", "unit": "items"}],
        }],
    }), encoding="utf-8")
    report = handoff / "report.html"
    subprocess.run([sys.executable, "-B", str(narrate), "build", str(definition), str(report)],
                   check=True, timeout=COMMAND_TIMEOUT)
    replay = run_app(narrate, "verify", definition, report)
    if replay["status"] != "matched" or f"<dd>{expected_items} items".encode("ascii") not in report.read_bytes():
        raise ValueError("Narrate report differs from the expected reorder point")

    files = [handoff / "request.json", handoff / "lineage.json", calculation, definition, report]
    items = [{"id": str(uuid4()), "role": "original", "source": str(file),
              "original_filename": file.name, "source_note": "Captured handoff artifact",
              "parents": []} for file in files]
    spec = handoff / "package.json"
    spec.write_text(json.dumps({
        "version": "0.2.0", "package_id": str(uuid4()), "export_id": str(uuid4()),
        "created_at": "2026-11-28T00:00:00Z", "items": items,
        "requirements": {"version": "0.2.0", "template_id": "handoff", "template_version": "1",
                         "requirements": [
                             {"id": f"include-{item['id']}", "label": f"Include {item['original_filename']}",
                              "importance": "required", "status": "present", "evidence_ids": [item["id"]]}
                             for item in items
                         ]},
    }), encoding="utf-8")
    bag = handoff / "bag"
    verifier = os.environ.get("EVIDENCEPACK_BAGIT_SCRIPT")
    if not verifier:
        raise ValueError("Set EVIDENCEPACK_BAGIT_SCRIPT for handoff verification")
    verifier = Path(verifier).resolve(strict=True)
    created = run_app(dossier, "create", spec, bag, "--bagit-script", verifier)
    published = handoff / "published-bag"
    pin_args = ("--bagit-script", verifier, "--expected-tag-sha256", created["tagmanifest_sha256"])
    publication = run_app(dossier, "publish", bag, published, *pin_args)
    if publication["published"] is not True:
        raise ValueError("Dossier did not publish the handoff bag")
    verified = run_app(dossier, "verify", published, *pin_args)
    if verified["pin"] != "match" or verified["requirements"]["status"] != "complete":
        raise ValueError("Dossier did not verify the pinned handoff bag")
    originals = {file.name: file for file in files}
    metadata = json.loads((published / "metadata" / "evidencepack.json").read_bytes())
    recipient = handoff / "recipient"
    recipient.mkdir()
    for item in metadata["items"]:
        name = item["original_filename"]
        original = originals.pop(name)
        payload = (published / item["path"]).read_bytes()
        if payload != original.read_bytes():
            raise ValueError(f"Packaged payload differs: {name}")
        with (recipient / name).open("xb") as output:
            output.write(payload)
    if originals:
        raise ValueError("Dossier bag is missing handoff files")

    request = recipient / "request.json"
    lineage = json.loads((recipient / "lineage.json").read_bytes())
    if lineage["request_sha256"] != hashlib.sha256(request.read_bytes()).hexdigest():
        raise ValueError("Restored request digest differs from Flux lineage")
    restored = run_app(calcbench, "verify", recipient / calculation.name)
    if restored["status"] != "matched" or run_app(calcbench, "calculate", request) != result:
        raise ValueError("Restored Quantix record differs from the handoff calculation")
    if run_app(narrate, "verify", recipient / definition.name, recipient / report.name) != replay:
        raise ValueError("Restored Narrate report differs from the original replay")
    print("Dossier published and verified all five payloads, and the restored Quantix and Narrate files replayed.")


def verify_review_kit(kit):
    products = {"Dossier": "evidencepack", "Quantix": "calcbench",
                "Flux": "databridge", "Narrate": "reportforge"}
    manifest = (kit / "SHA256SUMS.txt").read_text(encoding="ascii").splitlines()
    checksums = {}
    for line in manifest:
        digest, separator, name = line.partition("  ")
        if not separator or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest.lower()):
            raise ValueError("Invalid SHA-256 manifest line")
        checksums[name] = digest.lower()
    expected_files = {f"PMGate-{brand}-Windows-review.zip" for brand in products}
    if len(manifest) != len(products) or checksums.keys() != expected_files:
        raise ValueError("Review checksum manifest must list each of the four packages once")
    bagit_script = os.environ.get("EVIDENCEPACK_BAGIT_SCRIPT")
    if not bagit_script:
        raise ValueError("Set EVIDENCEPACK_BAGIT_SCRIPT to a local BagIt verifier")
    bagit = Path(bagit_script).resolve(strict=True)

    with TemporaryDirectory(prefix="openapps-review-check-") as directory:
        root = Path(directory)
        for brand, engine in products.items():
            name = f"PMGate-{brand}-Windows-review.zip"
            archive = kit / name
            with archive.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            if digest != checksums[name].lower():
                raise ValueError(f"Review ZIP checksum mismatch: {name}")
            with ZipFile(archive) as bundle:
                for entry in bundle.infolist():
                    target = (root / entry.filename).resolve()
                    if not target.is_relative_to(root / brand):
                        raise ValueError(f"Unexpected entry in {name}: {entry.filename}")
                bundle.extractall(root)
            if not (root / brand / f"{engine}.py").is_file():
                raise ValueError(f"Packaged engine missing: {engine}.py")

        quantix = root / "Quantix/calcbench.py"
        conversion = run_app(quantix, "calculate", root / "Quantix/examples/unit-conversion.json")
        if conversion["calculation"]["results"]["converted"] != {
            "display_decimal": "2000", "exact": {"n": "2000", "d": "1"}, "unit": "g",
        }:
            raise ValueError("Quantix sample did not return exactly 2000 g")

        flux = root / "Flux/databridge.py"
        job, handoff = root / "job", root / "handoff"
        source = root / "Flux/examples/stock.csv"
        mapped = run_app(flux, "map", source,
                         root / "Flux/examples/profile.json", job, expected=1)
        if (mapped["accepted_rows"], mapped["quarantined_rows"]) != (1, 1):
            raise ValueError("Flux sample must accept one record and quarantine one")
        run_app(flux, "export-calcbench", job, 1, handoff, "--allow-quarantine", returns_json=False)
        request = handoff / "request.json"
        lineage = json.loads((handoff / "lineage.json").read_bytes())
        for key, path in (
            ("request_sha256", request),
            ("job_manifest_sha256", job / "job-manifest.json"),
            ("source_sha256", source),
        ):
            if lineage[key] != hashlib.sha256(path.read_bytes()).hexdigest():
                raise ValueError(f"Flux handoff lineage mismatch: {key}")
        if lineage["source_location"]["record"] != 1 or lineage["profile_sha256"] != mapped["profile_sha256"]:
            raise ValueError("Flux handoff lineage refers to a different record or profile")
        result = run_app(quantix, "calculate", request)
        if result["calculation"]["results"]["operating"] != {
            "display_decimal": "17", "exact": {"n": "17", "d": "1"}, "unit": "item",
        }:
            raise ValueError("Flux handoff did not produce a 17-item reorder point")
        calculation = handoff / "calculation.json"
        calculation.write_text(json.dumps(result), encoding="utf-8")
        replay = run_app(quantix, "verify", calculation)
        if replay["status"] != "matched" or replay["record_sha256"] != result["record_sha256"]:
            raise ValueError("Quantix handoff calculation did not match on replay")

        narrate = root / "Narrate/reportforge.py"
        definition = root / "Narrate/examples/review/definition.json"
        if not definition.is_file():
            definition = root / "Narrate/examples/definition.json"
        report = root / "report.html"
        run_app(narrate, "build", definition, report, returns_json=False)
        if run_app(narrate, "verify", definition, report)["status"] != "matched":
            raise ValueError("Narrate sample report did not match on replay")
        html = report.read_bytes()
        if b"17 items" not in html or b"<dd>Unknown" not in html:
            raise ValueError("Narrate sample report lacks the expected values")

        dossier = root / "Dossier/evidencepack.py"
        bag = root / "bag"
        run_app(dossier, "create", root / "Dossier/examples/spec.json", bag, "--bagit-script", bagit)
        pin = hashlib.sha256((bag / "tagmanifest-sha256.txt").read_bytes()).hexdigest()
        verification_args = ("--bagit-script", bagit, "--expected-tag-sha256", pin)
        published = root / "published-bag"
        publication = run_app(dossier, "publish", bag, published, *verification_args)
        if publication["published"] is not True:
            raise ValueError("Dossier did not publish the sample bag")
        verified = run_app(dossier, "verify", published, *verification_args)
        if (verified["bagit"], verified["profile"], verified["pin"], verified["requirements"]["status"]) != (
            "passed", "checks_passed", "match", "complete",
        ):
            raise ValueError("Dossier published sample bag verification failed")
        original = root / "Dossier/examples/input.csv"
        payload = published / "data/items/00000000-0000-0000-0000-000000000001/content.bin"
        if payload.read_bytes() != original.read_bytes():
            raise ValueError("Dossier published payload differs from the packaged CSV")
        verify_report_and_bag(narrate, dossier, quantix, handoff, result, 17)
    print("All four ZIP checksums and packaged CLI examples passed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--openapps-root", type=Path, help="Explicit application workspace; required unless --review-kit is used")
    parser.add_argument("--smoke", action="store_true", help="Run without research archives")
    parser.add_argument("--review-kit", type=Path, help="Verify a packaged Windows review kit")
    args = parser.parse_args()
    try:
        if args.review_kit is not None:
            if args.smoke:
                raise ValueError("Choose either --review-kit or --smoke")
            verify_review_kit(args.review_kit.resolve())
            return 0
        if args.openapps_root is None:
            parser.error("--openapps-root is required unless --review-kit is used")
        root = args.openapps_root.resolve(strict=True)
        if not root.is_dir():
            raise ValueError("OpenApps root must be a directory")
        if args.smoke and os.name != "nt":
            raise ValueError("The four-app smoke run requires Windows for EvidencePack")
        for app in ("EvidencePack", "CalcBench", "DataBridge", "ReportForge"):
            print(f"Verifying {app}", flush=True)
            discovery = ["discover", "-s", "tests"] if app in ("EvidencePack", "CalcBench") else []
            env = os.environ.copy()
            env.pop("DATABRIDGE_SMOKE_CALCBENCH", None)
            env.pop("CALCBENCH_SMOKE_ONLY", None)
            if args.smoke:
                if app == "EvidencePack":
                    discovery.extend(["-p", "test_smoke.py"])
                elif app in ("DataBridge", "ReportForge"):
                    discovery = ["test_smoke"]
                if app == "DataBridge":
                    env["DATABRIDGE_SMOKE_CALCBENCH"] = str(root / "CalcBench" / "calcbench.py")
                if app == "CalcBench":
                    env["CALCBENCH_SMOKE_ONLY"] = "1"
            subprocess.run(
                [sys.executable, "-B", "-m", "unittest", *discovery, "-v"],
                cwd=root / app, env=env, check=True, timeout=COMMAND_TIMEOUT,
            )
        if not args.smoke:
            verify_exchange(root)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError, BadZipFile) as error:
        print(f"OpenApps verification failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
