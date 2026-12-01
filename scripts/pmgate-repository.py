"""Explicit, non-overwriting PMGate public repository scaffold and local preflight."""
import argparse
import re
import sys
from pathlib import Path

ACCOUNT = "jeremylongworth-source"
SPONSOR = "https://github.com/sponsors/" + ACCOUNT
SOURCE = Path(__file__).resolve().parents[1] / "templates" / "pmgate-repository"
FILES = (
    "README.md", "CONTRIBUTING.md", "SECURITY.md", "CODE_OF_CONDUCT.md",
    "CHANGELOG.md", ".github/FUNDING.yml", ".github/ISSUE_TEMPLATE/bug_report.md",
    ".github/ISSUE_TEMPLATE/feature_request.md", ".github/pull_request_template.md",
    "docs/publishing-checklist.md",
)


def target(root, name):
    path = root / name
    for part in (path, *path.parents):
        if part == root:
            break
        if part.is_symlink():
            raise ValueError(f"Refusing symlink: {name}")
    return path


def scaffold(root, name, license_file=None, apply=False):
    if not name.strip() or any(c in name for c in "\r\n{}"):
        raise ValueError("Project name must be nonempty and single-line.")
    if not root.is_dir():
        raise ValueError("Target must be an existing directory.")
    entries = [(p, (SOURCE / p).read_text(encoding="utf-8").replace(
        "{{PROJECT_NAME}}", name)) for p in FILES]
    if license_file is not None:
        license_text = license_file.read_text(encoding="utf-8")
        if not license_text.strip():
            raise ValueError("Approved license file is empty.")
        entries.append(("LICENSE", license_text))
    paths = [(target(root, p), p, content) for p, content in entries]
    for path, relative, _ in paths:
        if path.exists() and not path.is_file():
            raise ValueError(f"Expected file at {relative}")
        for parent in path.parents:
            if parent == root:
                break
            if parent.exists() and not parent.is_dir():
                raise ValueError(f"Parent is not a directory: {relative}")
    for path, relative, content in paths:
        if path.exists():
            print(f"preserve: {relative}")
            continue
        print(f"{'create' if apply else 'would create'}: {relative}")
        if apply:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("x", encoding="utf-8", newline="\n") as f:
                f.write(content)
    if not target(root, "LICENSE").is_file() and license_file is None:
        print("HOLD: supply an explicitly approved license; no license inferred.")


def check(root):
    errors = []
    contents = {}
    for name in (*FILES, "LICENSE"):
        try:
            path = target(root, name)
            if not path.is_file():
                errors.append(f"Missing: {name}")
                continue
            text = path.read_text(encoding="utf-8-sig")
            contents[name] = text
            if not text.strip():
                errors.append(f"Empty: {name}")
            if re.search(r"\{\{(?:PMGATE_TODO|PROJECT_NAME)\b", text):
                errors.append(f"Unresolved scaffold marker: {name}")
        except (OSError, UnicodeError, ValueError) as exc:
            errors.append(f"{name}: {exc}")
    funding = contents.get(".github/FUNDING.yml", "")
    entries = re.findall(r"^github\s*:.*$", funding, re.M)
    if len(entries) != 1 or not re.fullmatch(r"github:[ \t]+" + ACCOUNT + r"[ \t]*", entries[0]):
        errors.append("Funding must contain exactly one canonical GitHub account entry.")
    readme = contents.get("README.md", "")
    if SPONSOR not in readme:
        errors.append("README missing central sponsorship URL.")
    for name in ("CONTRIBUTING.md", "SECURITY.md", "CODE_OF_CONDUCT.md", "CHANGELOG.md", "LICENSE"):
        if not re.search(r"\]\((?:\./)?" + re.escape(name) + r"\)", readme):
            errors.append(f"README missing local link: {name}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init", help="Preview by default; create only with --apply")
    init.add_argument("--repo-root", type=Path, required=True)
    init.add_argument("--project-name", required=True)
    init.add_argument("--license-file", type=Path, help="Explicitly approved license text")
    init.add_argument("--apply", action="store_true")
    validate = sub.add_parser("check", help="Read-only local publishing preflight")
    validate.add_argument("--repo-root", type=Path, required=True)
    args = parser.parse_args()
    root = args.repo_root.resolve()
    try:
        if args.command == "init":
            scaffold(root, args.project_name, args.license_file, args.apply)
            return 0
        errors = check(root)
        for error in errors:
            print(error, file=sys.stderr)
        if errors:
            return 1
        print("Local scaffold preflight passed. Human release approval and remote checks still required.")
        return 0
    except (OSError, UnicodeError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
