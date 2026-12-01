# PMGate Repository Publishing Standard v1.0

Status: initial implementation, 2026-12-01. Scope: PMGate-owned public open-source repositories only. This is an opt-in ecosystem package, not a default AgentSkills installation.

## Lifecycle and controls

During Roadmap Build, classify the product as public open source, private/commercial, or explicitly approved mixed distribution. Record the decision and obtain owner approval of the actual license and copyright. During Skillset Build select applicable research, documentation, security, engineering and release skills. During Development Sprints use the scaffold for missing files, not to replace working project documentation. Publishing Prep requires the local preflight plus the release-owner checklist; Publishing and visibility changes require explicit owner approval. Launch Marketing Prep verifies accurate brand and product claims; Launch verifies live links and installation; Maintenance preserves the standard.

## Required deliverables

| Area | Baseline | Acceptance evidence |
| --- | --- | --- |
| Identity | Approved product name, repo slug, description, homepage and relevant topics | Remote metadata and owner review |
| License | Approved full license and any required notices | Owner decision, dependency/third-party review |
| README | Problem, audience, maturity, installation, example, docs, limitations, policy links, sponsorship | Tested instructions and accurate claims |
| Governance | Contribution, security and conduct policies; issue and PR templates | Real contacts, supported versions, review procedures |
| Sponsorship | [Central funding standard](pmgate-publishing-standard.md) and README sponsorship link | Local and remote checks, live Sponsor destination |
| Quality | Stack-specific CI, test and security evidence, public-safety review | Results for intended release commit |
| Release | Version, changelog, tag, distribution artifacts, rollback and support | Release-owner decision; post-release smoke |
| Launch | Approved communications, support route and maintenance ownership | Launch checklist and live verification |

Do not assume MIT merely because AgentSkills uses it. Preserve existing approved licenses and repository files. Do not invent security contacts, test commands, badges, maturity or compatibility claims. No public publication, visibility changes, license changes, package publishing, tagging or announcements are performed by the scaffold.

## Scaffold and validation

Run these commands from an AgentSkills checkout, substituting the target directory and approved product name. Python 3.9+ is sufficient; the tool has no third-party dependencies.

```text
python scripts/pmgate-repository.py init --repo-root ../MyProject --project-name "My Project"
python scripts/pmgate-repository.py init --repo-root ../MyProject --project-name "My Project" --apply
python scripts/pmgate-repository.py check --repo-root ../MyProject
```

The first command previews changes; the second creates missing files only. The target directory must already exist. When an owner has explicitly approved a complete license text, supply `--license-file PATH` during init; an existing LICENSE is never overwritten. Complete all scaffold markers and customize the actual project-specific content. The local check uses the canonical file names, links and scalar funding format; equivalent existing layouts may need documented owner-reviewed exceptions rather than destructive rewrites.

The preflight does not certify legal suitability, security, YAML schema correctness, links beyond literal checks, CI health, build/install behavior, remote metadata, or rendered GitHub features. A passing check is not permission to publish. Record evidence in the generated publishing checklist or an equivalent owner-approved record. Keep sensitive evidence outside public files.

## Release hold conditions

Hold public publication for unresolved ownership or licensing, material privacy/security risk, missing or incorrect funding, unverified required release evidence, unresolved scaffold placeholders, misleading claims, or missing release authorization. Record explicit owner-approved exceptions with scope, rationale and expiry where appropriate; do not treat an exception as a substitute for legal rights or safe publication.

## Rollout

Pilot the package against a single public PMGate repository in preview mode, reconcile existing equivalents without overwrites, and review findings with the owner. Then roll out to the remaining public repositories incrementally. Private and commercial projects stay outside this package unless a separate profile is approved.

## Portfolio monitoring

Use the [public repository compliance audit](pmgate-portfolio-audit.md) for ongoing baseline verification and documented equivalents for existing repositories.
