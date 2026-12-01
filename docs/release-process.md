# Release Process

1. Update or add skills.
2. Run `scripts/release-check.ps1` for the standard release gate.
3. Confirm scenario checks from `tests/scenarios/` are covered by validation.
4. Review `docs/release-owner-checklist.md` before tagging or publishing.
   - For PMGate public open-source repositories, complete the mandatory [PMGate GitHub Sponsors publishing standard](pmgate-publishing-standard.md) during Publishing Prep; also complete the [PMGate repository publishing standard](pmgate-repository-publishing-standard.md).
5. Update bundle manifests if skills are added or renamed.
6. Run `scripts/list-skillsets.ps1 -Markdown` when README or docs tables need to reflect bundle changes.
7. Update `agents/` routing templates if globally relevant.
8. Check vendor neutrality for new bundles and docs:
   - portable skill behavior stays in `SKILL.md`, references, and scripts
   - host-specific commands stay in setup guides, templates, or adapter scripts
   - new bundle manifests avoid host-specific fields unless required
9. If running checks manually, run a public-safety scan before publishing:
   - no API keys, tokens, passwords, private keys, or local auth files
   - no personal machine paths or temporary test directories
   - no generated caches, logs, local databases, or build output
10. Confirm every skillset dry-run install passes in the release check.
11. Confirm the fresh Codex home install smoke test passes in the release check.
12. Confirm the README, release notes, and repository structure match the actual files.
13. For a normal release, confirm the stable release plan has passed:
   - Windows, macOS, and Linux GitHub Actions release gates are green
   - local release gate passes with `gh skill publish --dry-run`
   - published-tag install smoke is planned after publish
   - release notes distinguish stable distribution from alpha bundle maturity
14. Tag the release with a semver tag such as `v0.1.0`.
15. If an additional descriptive tag is useful, keep it pointing at the same commit.
16. Publish the GitHub release from the intended primary tag.
17. Confirm the GitHub release state matches the launch decision:
   - normal release for stable public releases
   - prerelease only when the release should be explicitly marked as early or unstable
18. Verify the published tag, release page, and default branch all point at the intended commit.
19. Run a published-tag install smoke test against at least one representative skill.
