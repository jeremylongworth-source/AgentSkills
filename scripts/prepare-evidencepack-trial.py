"""Stage the exact APP-001 synthetic directory specimens for a facilitator."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile


ARCHIVE_SHA256 = "132b101487bbd95b8ceb4ac6d3c38d4be763613ab5672b0d858db708ec5249a6"
TAG_FILES = ("bag-info.txt", "bagit.txt", "manifest-sha256.txt", "tagmanifest-sha256.txt",
             "metadata/evidencepack.json", "metadata/requirements.json")
FILES = TAG_FILES + tuple(f"data/items/00000000-0000-0000-0000-{item:012}/content.bin"
                          for item in (1, 2))
SPECIMENS = {"A": "valid-with-missing", "B": "mutated-payload", "C": "rewritten-manifests"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def prepare(archive, output):
    raw = archive.read_bytes()
    if digest(raw) != ARCHIVE_SHA256:
        raise ValueError("Expected the exact APP-001 v0.2 gap-closure archive")
    staged = {}
    with zipfile.ZipFile(io.BytesIO(raw)) as package:
        pin = package.read("fixtures/external-pin.txt")
        for label, name in SPECIMENS.items():
            with zipfile.ZipFile(io.BytesIO(package.read(f"fixtures/{name}.zip"))) as specimen:
                expected = [f"evidencepack/{name}" for name in FILES]
                if sorted(specimen.namelist()) != sorted(expected):
                    raise ValueError(f"Unexpected specimen inventory for {label}")
                staged[label] = {name: specimen.read(f"evidencepack/{name}") for name in FILES}
    output.mkdir(parents=True, exist_ok=False)
    for label, files in staged.items():
        for name, content in files.items():
            path = output / label / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
    (output / "external-pin.txt").write_bytes(pin)
    print(json.dumps({"archive_sha256": ARCHIVE_SHA256,
                      "external_pin_sha256": digest(pin),
                      "specimens": {label: {name: digest(data) for name, data in files.items()}
                                    for label, files in staged.items()}}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path, help="New disposable facilitator directory")
    args = parser.parse_args()
    prepare(args.archive, args.output)
