# PMGate public repository compliance monitoring

The portfolio audit enumerates public repositories owned by the PMGate account via the GitHub API. It is read-only and excludes private repositories. It checks the 11 baseline file roles, README policy links, central sponsorship URL and website URL, and the canonical scalar funding entry. The report records the inspected commit and informational repository metadata. New public repositories are automatically included.

Existing specialized equivalents are explicitly mapped in the script for AgentSkills, AgentCannabis, AgentLogistics and ChefSkills. This preserves mature project-specific forms and release records without duplicating them. The original local scaffold preflight remains strict for new projects.

README policy links are accepted as repository-relative links or absolute GitHub `blob` links that identify the same repository and file. This avoids false negatives for projects that use canonical absolute links while still rejecting links to another repository or an unrelated path.

Run manually from an AgentSkills checkout using an authenticated GitHub CLI:

```text
python scripts/pmgate-portfolio-audit.py --output pmgate-portfolio-audit.json
```

Exit codes: 0 for baseline pass, 1 for configuration gaps, 2 for incomplete audit or API errors. An incomplete audit is never a pass. The separate GitHub Actions workflow is configured to run each Monday at 13:17 UTC and can also be launched manually. It publishes a JSON artifact for 30 days and signals gaps or errors through the workflow result. No repository changes, automatic remediation or release actions are performed. GitHub may disable scheduled workflows after inactivity; inspect workflow status periodically.

The audit is not a full YAML validator, legal or security review, CI health monitor, live Sponsor button test or authorization to release. Maintain manual review and record owner decisions under the repository publishing standard. Metadata fields are informational rather than pass/fail requirements. Do not include sensitive evidence in the report.
