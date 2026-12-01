"""Preview or apply reviewed PMGate repository discovery metadata with local gh authentication."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

PROFILE = Path(__file__).resolve().parents[1] / "templates" / "pmgate-repository-metadata.json"


def gh(*args):
    return subprocess.run(["gh", *args], check=True, text=True, capture_output=True,
                          encoding="utf-8").stdout


def read(repo):
    return json.loads(gh("api", "repos/" + repo))


def plan(current, profile, homepage):
    flags, notes = [], []
    if current.get("private") or current.get("archived"):
        raise ValueError("Repository is private or archived; refusing changes.")
    before = current.get("description") or ""
    desired = profile.get("description")
    if desired and before != desired:
        if before != profile.get("expected_description"):
            raise ValueError("Description changed since review; inspect before applying.")
        flags.extend(["--description", desired])
    current_home = current.get("homepage") or ""
    if not current_home:
        flags.extend(["--homepage", homepage])
    elif current_home.rstrip("/") != homepage.rstrip("/"):
        notes.append("Existing noncanonical homepage preserved; review manually.")
    existing = set(current.get("topics") or [])
    additions = [topic for topic in profile["add_topics"] if topic not in existing]
    if len(existing) + len(additions) > 20:
        notes.append("Topic capacity reached; no existing topics removed. Review additions manually.")
    elif additions:
        flags.extend(["--add-topic", ",".join(additions)])
    return flags, notes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Apply; default is read-only preview")
    parser.add_argument("--repo", action="append", help="Limit to named profile repositories")
    args = parser.parse_args()
    profile = json.loads(PROFILE.read_text(encoding="utf-8"))
    names = args.repo or list(profile["repositories"])
    if any(n not in profile["repositories"] for n in names):
        parser.error("Unknown repository in profile.")
    failures = 0
    for name in dict.fromkeys(names):
        repo = profile["owner"] + "/" + name
        try:
            before = read(repo)
            if before.get("full_name", "").lower() != repo.lower():
                raise ValueError("Unexpected repository identity.")
            flags, notes = plan(before, profile["repositories"][name], profile["homepage"])
            print(json.dumps({"repo": repo, "mode": "apply" if args.apply else "preview",
                              "flags": flags, "notes": notes}, ensure_ascii=True))
            if args.apply and flags:
                # Refuse if metadata changed between plan and execution.
                fresh = read(repo)
                keys = ("description", "homepage", "topics", "private", "archived", "full_name")
                if any(before.get(k) != fresh.get(k) for k in keys):
                    raise ValueError("Repository metadata changed during planning.")
                gh("repo", "edit", repo, *flags)
                after = read(repo)
                options = dict(zip(flags[::2], flags[1::2]))
                for flag, value in options.items():
                    if flag == "--description" and after.get("description") != value:
                        raise ValueError("Description verification failed.")
                    if flag == "--homepage" and (after.get("homepage") or "").rstrip("/") != value.rstrip("/"):
                        raise ValueError("Homepage verification failed.")
                    if flag == "--add-topic" and not set(value.split(",")).issubset(after.get("topics") or []):
                        raise ValueError("Topic verification failed.")
                if not set(before.get("topics") or []).issubset(after.get("topics") or []):
                    raise ValueError("Existing topics were not preserved.")
                print("Verified: " + repo)
        except (OSError, ValueError, subprocess.CalledProcessError) as exc:
            failures += 1
            print(f"{repo}: {type(exc).__name__}: {exc}", file=sys.stderr)
    return int(failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
