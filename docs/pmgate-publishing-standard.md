# PMGate Publishing Standard: GitHub Sponsors

Status: Approved ecosystem practice (2026-12-01).

For the complete repository launch package, see the [PMGate repository publishing standard](pmgate-repository-publishing-standard.md).

## Scope

This is a PMGate-specific requirement for all new and existing PMGate public open-source GitHub repositories, including repositories being prepared for their first public release. Apply during **Publishing Prep**, before Publishing, and recheck for subsequent public releases. It does not require private or proprietary repositories to become public, and does not impose sponsorship on downstream users of AgentSkills. Commercial or private repositories are outside this requirement unless separately approved.

## Mandatory funding configuration

Create or update `.github/FUNDING.yml` on the intended release/default branch:

```yaml
github: jeremylongworth-source
```

The canonical destination is https://github.com/sponsors/jeremylongworth-source.

Preserve other approved funding entries where applicable; do not create a competing destination or overwrite unrelated settings. Ensure the GitHub repository sponsorship feature is enabled as needed, without changing repository visibility or unrelated settings.

## Publishing Prep acceptance gate

- [ ] Funding file exists in the intended release/default branch and names `jeremylongworth-source`.
- [ ] The configuration is committed and verified by reading the remote file.
- [ ] The repository's Sponsor button is enabled and, when the repository is public, leads to the canonical destination.
- [ ] Record the repository, verification evidence and any outstanding blocker in the release checklist.

Missing or incorrect funding configuration is a no-go for public open-source publishing until corrected or an explicit release-owner exception is recorded. If the repository is not yet public, verify the configuration and applicable settings during Publishing Prep and verify the rendered button immediately after publication; do not report an unverified button as passing.

## Automated configuration check

Run from a checkout with PowerShell:

```powershell
./scripts/validate-github-funding.ps1 -RepoRoot . -ExpectedAccount jeremylongworth-source
```

The reusable validator checks the canonical top-level scalar entry and exits unsuccessfully if the file or entry is missing or incorrect. The canonical AgentSkills release gate invokes it automatically when the origin matches the PMGate-owned AgentSkills repository; downstream repositories are not automatically bound to the PMGate account. Other PMGate repositories can adopt the same validator in their own CI or run it explicitly during Publishing Prep. The check does not validate the full YAML schema, the remote file, repository settings, or the rendered Sponsor button; those remain separate release-owner checks.

## Maintenance

Retain the funding file across releases and repository renames. Recheck the link after visibility or funding changes. Changes to the canonical sponsorship destination require owner approval.
