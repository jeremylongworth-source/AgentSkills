"""Read-only audit of public PMGate repository publishing baselines.

Requires authenticated GitHub CLI. No repository writes, release actions, or
private repository enumeration. Reports file/URL presence, not release approval.
"""
import argparse
import base64
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

OWNER = "jeremylongworth-source"
SPONSOR = "https://github.com/sponsors/" + OWNER
WEBSITE = "https://pmgate.ai"
BASE = {
    "readme": "README.md", "license": "LICENSE", "contributing": "CONTRIBUTING.md",
    "security": "SECURITY.md", "conduct": "CODE_OF_CONDUCT.md",
    "changelog": "CHANGELOG.md", "funding": ".github/FUNDING.yml",
    "pull_request": ".github/pull_request_template.md",
    "bug": ".github/ISSUE_TEMPLATE/bug_report.md",
    "feature": ".github/ISSUE_TEMPLATE/feature_request.md",
    "publishing": "docs/publishing-checklist.md",
}
# Reviewed equivalents for existing specialized repositories; do not rename them.
EQUIVALENTS = {
    "AgentSkills": {"feature": ".github/ISSUE_TEMPLATE/skill_proposal.md",
                    "publishing": "docs/release-owner-checklist.md"},
    "AgentCannabis": {"bug": ".github/ISSUE_TEMPLATE/evaluation-gap.yml",
                      "feature": ".github/ISSUE_TEMPLATE/skill-request.yml"},
    "AgentLogistics": {"bug": ".github/ISSUE_TEMPLATE/bug-report.md",
                       "feature": ".github/ISSUE_TEMPLATE/skill-request.md"},
    "ChefSkills": {"bug": ".github/ISSUE_TEMPLATE/routing_bug.yml",
                   "feature": ".github/ISSUE_TEMPLATE/skill_proposal.yml"},
}

def api(endpoint, paginate=False):
    args = ["gh", "api", endpoint]
    if paginate:
        args += ["--paginate", "--slurp"]
    result = subprocess.run(args, capture_output=True, text=True,
                            encoding="utf-8", check=True)
    return json.loads(result.stdout)

def required(name):
    return {**BASE, **EQUIVALENTS.get(name, {})}

def readme_links_to(readme, path):
    """Accept relative links and canonical GitHub links to this repository's file."""
    pattern = (
        r"\]\((?:\./)?"
        + re.escape(path)
        + r"(?:[?#][^)]*)?\)"
        + r"|\]\(https://github\.com/"
        + re.escape(OWNER)
        + r"/"
        + r"[^/()]+/blob/[^/()]+/"
        + re.escape(path)
        + r"(?:[?#][^)]*)?\)"
    )
    return re.search(pattern, readme, re.IGNORECASE) is not None

def assess(name, paths, readme, funding):
    gaps = [f"missing {role}: {path}" for role, path in required(name).items()
            if path not in paths]
    for role in ("license", "contributing", "security", "conduct", "changelog"):
        path = BASE[role]
        if not readme_links_to(readme, path):
            gaps.append(f"README missing policy link: {path}")
    if not re.search(r"https://github\.com/sponsors/jeremylongworth-source(?=[)\s\"<>]|$)", readme):
        gaps.append("README missing canonical sponsor URL")
    if not re.search(r"https://pmgate\.ai(?:/[^)\s\"<>]*)?(?=[)\s\"<>]|$)", readme):
        gaps.append("README missing PMGate website URL")
    entries = re.findall(r"^github\s*:.*$", funding, re.M)
    if len(entries) != 1 or not re.fullmatch(r"github:[ \t]+" + OWNER + r"[ \t]*", entries[0]):
        gaps.append("missing or incorrect canonical funding entry")
    return gaps

def blob(repo, sha, paths, path):
    if path not in paths:
        return ""
    data = api(f"repos/{repo}/git/blobs/{paths[path]}")
    if data.get("encoding") != "base64":
        raise ValueError(f"unsupported blob encoding: {path}")
    return base64.b64decode(data["content"]).decode("utf-8-sig")

def audit(item):
    name = item["name"]
    repo = OWNER + "/" + name
    branch = item["default_branch"]
    commit = api(f"repos/{repo}/commits/{quote(branch, safe='')}")
    tree = api(f"repos/{repo}/git/trees/{commit['commit']['tree']['sha']}?recursive=1")
    if tree.get("truncated"):
        raise ValueError("repository tree truncated; incomplete audit")
    paths = {x["path"]: x["sha"] for x in tree["tree"] if x["type"] == "blob"}
    readme = blob(repo, commit["sha"], paths, BASE["readme"])
    funding = blob(repo, commit["sha"], paths, BASE["funding"])
    gaps = assess(name, paths, readme, funding)
    return {"name": name, "branch": branch, "commit": commit["sha"],
            "status": "gap" if gaps else "pass", "gaps": gaps,
            "metadata": {"description_present": bool(item.get("description")),
                         "homepage_present": bool(item.get("homepage")),
                         "topic_count": len(item.get("topics") or [])},
            "manual_checks": ["rendered Sponsor button", "private reporting",
                              "license and rights review", "runtime and release approval"]}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write JSON report to this file")
    args = parser.parse_args()
    rows = []
    try:
        pages = api(f"users/{OWNER}/repos?type=owner&per_page=100", paginate=True)
        items = [r for page in pages for r in page
                 if r.get("private") is False and r.get("owner", {}).get("login", "").lower() == OWNER.lower()]
        if not items:
            raise ValueError("no public repositories returned")
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError, TypeError) as exc:
        print(f"Portfolio enumeration failed: {type(exc).__name__}", file=sys.stderr)
        return 2
    for item in sorted(items, key=lambda r: r["name"].lower()):
        try:
            rows.append(audit(item))
        except (OSError, subprocess.CalledProcessError, ValueError, KeyError, TypeError) as exc:
            rows.append({"name": item["name"], "status": "error",
                         "gaps": [f"Audit unavailable: {type(exc).__name__}"]})
    report = {"owner": OWNER, "scope": "public repositories; baseline only", "repositories": rows}
    output = json.dumps(report, indent=2)
    print(output)
    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")
    return 2 if any(r["status"] == "error" for r in rows) else int(any(r["status"] == "gap" for r in rows))

if __name__ == "__main__":
    raise SystemExit(main())
