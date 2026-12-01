# PMGate repository discoverability profile v1.0

Prepared 2026-12-01. Scope: the 13 currently public PMGate repositories. No private repository, release, source code, visibility, or account changes are authorized by this profile.

The four standalone applications receive outcome-focused descriptions and relevant topics tied to verified README capabilities. Established skill repositories retain their existing descriptions and topics. Add the PMGate topic where capacity permits without removing existing topics. Set the homepage to https://pmgate.ai/ only when currently blank; preserve other configured homepages for manual review.

The live website was reviewed on 2026-12-01; use its root as a temporary ecosystem destination, not guessed product URLs. The portfolio currently omits Flux, Dossier, Quantix, Narrate, AgentAgriculture and AgentSustain from its visible open-source catalog. Add those entries in a separately reviewed website change, then switch to verified product-specific URLs when available.

## Apply from local GitHub CLI

From an AgentSkills checkout with Python and authenticated GitHub CLI with repository administration rights:

```powershell
gh auth status
python scripts/pmgate-repository-metadata.py
python scripts/pmgate-repository-metadata.py --apply --repo Flux --repo Dossier --repo Quantix --repo Narrate
python scripts/pmgate-repository-metadata.py --apply
```

Preview is default. The utility changes only description, homepage and additive topics, checks repository identity, refuses private or archived targets, preserves established metadata, and verifies requested writes. No credentials are stored. Changes can fail if the CLI identity lacks administration rights. Topic capacity conflicts and noncanonical existing homepages are reported for review, not silently changed. Concurrent remote edits cannot be fully excluded; inspect the final report and rerun preview. The profile does not guarantee search rankings.

## Publishing standard additions

For new projects, write a concise use-case-first description, select relevant topics without unsupported claims, verify the homepage, and add ecosystem navigation. Document the actual supported installation path, release maturity and limitations. Keep GitHub Releases and downloadable artifacts tied to explicit approval and verified builds. Do not claim unavailable product pages, publish release artifacts automatically, or infer compatibility from metadata.

## Subsequent distribution work

1. Add missing project entries to the live PMGate catalog and verify links.
2. Develop custom social previews and consistent product identity.
3. Add contextually relevant cross-application links rather than unrelated promotion.
4. Prepare release artifacts, checksums, installation documentation and owner approval before publication.
5. Track GitHub discovery, site referral traffic and adoption with available first-party data.
