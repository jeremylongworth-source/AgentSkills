# OpenApps public development overview

The AgentSkills application-engineering workstream explores reusable engineering
workflows for standalone software. It is an experimental composition, not a
production readiness certification or a commitment to future products. Detailed
internal development handoffs and product planning are maintained separately.

## Public applications

| Application | Scope | Source |
|---|---|---|
| PMGate Flux | CSV/TSV mapping, row validation, quarantine and lineage | [Flux](https://github.com/jeremylongworth-source/Flux) |
| PMGate Quantix | Reproducible calculations and replayable records | [Quantix](https://github.com/jeremylongworth-source/Quantix) |
| PMGate Narrate | Evidence-linked HTML reports and replay verification | [Narrate](https://github.com/jeremylongworth-source/Narrate) |
| PMGate Dossier | Local BagIt evidence packaging and integrity review | [Dossier](https://github.com/jeremylongworth-source/Dossier) |

Consult each application's README for the supported setup and test commands.
The public source repositories are not themselves a statement that a packaged
release exists or that a product is approved for regulated or operational use.

## Engineering approach

- Preserve independent application usability and explicit input/output contracts.
- Separate deterministic calculation, evidence integrity, data lineage and report
  replay from claims about source truth, operational authority or completeness.
- Use synthetic, bounded fixtures and verify safe failure and recovery.
- Review platform support, accessibility, dependencies, licensing, installation
  and release artifacts before publication.
- Keep owner approval and real-world evaluation separate from automated checks.

## Evidence and local utilities

See [application engineering readiness](application-engineering-readiness.md),
[feasibility evidence](openapps-portfolio-scope-review.md), and the
[experimental composition](bundles/application-engineering.md).

The Windows review-kit builder requires an explicitly selected application
workspace and a new output directory. Use PowerShell 7, the documented app
prerequisites, and reviewed public source checkouts if building from public
repositories. Run `Get-Help` or inspect the script parameters before use.
The handoff verifier accepts an explicit workspace for archive-backed checks,
or an explicit review-kit directory. Archive-backed checks depend on separately
maintained research fixtures and cannot be reproduced from AgentSkills alone.
See [builder](../scripts/build-openapps-review.ps1) and
[verifier](../scripts/verify-openapps-handoff.py).

This document does not authorize a new build, release, distribution, or use of
private research material. Record exact source commits and test evidence for
any future release candidate.
