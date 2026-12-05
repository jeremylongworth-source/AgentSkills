![AgentSkills by PMGate: reusable workflows for AI agents](assets/agentskills-banner.jpg)

# AgentSkills

Give your AI agent a repeatable way to do a job. AgentSkills is an open-source
library of reusable instructions for planning work, reviewing changes, testing
software, writing documentation, and more. Each skill describes when to use it,
what to produce, and when to stop for review.

[Get started](https://github.com/jeremylongworth-source/AgentSkills/wiki/Getting-Started)
· [Browse the wiki](https://github.com/jeremylongworth-source/AgentSkills/wiki)
· [Published release v0.2.2](https://github.com/jeremylongworth-source/AgentSkills/releases/tag/v0.2.2)
· [Sponsor AgentSkills](#sponsor-agentskills)

## Start with the smallest fit

| What you need | Start here |
| --- | --- |
| One repeatable job, such as tightening a PR description | [Install one skill](#try-one-skill) |
| A workflow spanning planning, review, regression, and release | [Engineering delivery skillset](skillsets/engineering-delivery.yaml) |
| Guidance for an unfamiliar repository | [Project onboarding skill](skills/agentskills-project-onboarding/SKILL.md) |
| Setup for your agent host | [Setup guides](docs/setup/README.md) · [Compatibility matrix](docs/compatibility.md) |
| Compare the whole collection | [Choose a skillset](https://github.com/jeremylongworth-source/AgentSkills/wiki/Choose-a-Skillset) · [Skillset catalog](https://github.com/jeremylongworth-source/AgentSkills/wiki/Skillset-Catalog) |

## Try one skill

In the project where you want to test it, use a current GitHub CLI with
`gh skill` support. Review the [exact v0.2.2 skill](https://github.com/jeremylongworth-source/AgentSkills/blob/v0.2.2/skills/concise-technical-writing/SKILL.md)
before installing it for Codex:

```powershell
gh skill install jeremylongworth-source/AgentSkills concise-technical-writing --agent codex --scope project --pin v0.2.2
```

Start a fresh Codex session in that project and ask: “Use concise technical
writing to tighten this PR description.” Check that the agent identifies the
skill and produces the revised description. An install by itself does not
prove the host used the skill. For other hosts, use the
[compatibility matrix](docs/compatibility.md).

## Compose a larger workflow

A **skill** handles one job. A **skillset** groups skills for a broader workflow.
**Routing templates** help the host choose when to use them. **MCP presets**
describe optional tool connections; review and configure those separately.

For a first bundle, compare the [published manifests](https://github.com/jeremylongworth-source/AgentSkills/tree/v0.2.2/skillsets)
and follow the [bundle walkthrough](https://github.com/jeremylongworth-source/AgentSkills/wiki/Getting-Started).
The default branch has newer Codex installer options, including project-scope
installation; follow the [current Codex adapter guide](docs/setup/codex.md) if
you need those development features. Use `all` only for deliberate catalog testing.

## Release and validation

| Source | Scope |
| --- | --- |
| [v0.2.2](https://github.com/jeremylongworth-source/AgentSkills/releases/tag/v0.2.2) | Published distribution: 166 skill files, 33 skillsets, and 123 routing scenarios. |
| [main](https://github.com/jeremylongworth-source/AgentSkills/tree/main) | Development catalog: 168 skill files, 36 skillsets, and 128 routing scenarios. Newer bundles and setup options are not part of v0.2.2. |

These are repository and scenario counts. They do not measure how reliably
a skill improves results in your environment. See the [evaluation guide](docs/evaluation/README.md)
and [release process](docs/release-process.md) for how the checks work.

<details>
<summary>Default-branch skillset manifest index</summary>

<!-- manifest-index:start -->
- [`agentops-evaluation`](skillsets/agentops-evaluation.yaml)
- [`ai-transformation-governance`](skillsets/ai-transformation-governance.yaml)
- [`all`](skillsets/all.yaml)
- [`analytics-finance`](skillsets/analytics-finance.yaml)
- [`application-engineering`](skillsets/application-engineering.yaml)
- [`backend-api`](skillsets/backend-api.yaml)
- [`business-analysis`](skillsets/business-analysis.yaml)
- [`creator-ai-production`](skillsets/creator-ai-production.yaml)
- [`creator-analytics-reporting`](skillsets/creator-analytics-reporting.yaml)
- [`creator-brand-deals`](skillsets/creator-brand-deals.yaml)
- [`creator-business-ops`](skillsets/creator-business-ops.yaml)
- [`creator-community`](skillsets/creator-community.yaml)
- [`creator-content-engine`](skillsets/creator-content-engine.yaml)
- [`creator-monetization`](skillsets/creator-monetization.yaml)
- [`creator-reputation-risk`](skillsets/creator-reputation-risk.yaml)
- [`creator-youtube-local-production`](skillsets/creator-youtube-local-production.yaml)
- [`data-analytics-bi`](skillsets/data-analytics-bi.yaml)
- [`devops-cloud-release`](skillsets/devops-cloud-release.yaml)
- [`engineering-delivery`](skillsets/engineering-delivery.yaml)
- [`executive-command-center`](skillsets/executive-command-center.yaml)
- [`founder-fundraising-ir`](skillsets/founder-fundraising-ir.yaml)
- [`frontend-product`](skillsets/frontend-product.yaml)
- [`game-dev`](skillsets/game-dev.yaml)
- [`global-foundation`](skillsets/global-foundation.yaml)
- [`html5-game-publishing`](skillsets/html5-game-publishing.yaml)
- [`llm-skill-authoring`](skillsets/llm-skill-authoring.yaml)
- [`operating-cadence`](skillsets/operating-cadence.yaml)
- [`owner-operator-os`](skillsets/owner-operator-os.yaml)
- [`product-research`](skillsets/product-research.yaml)
- [`quality-testing`](skillsets/quality-testing.yaml)
- [`research-validation`](skillsets/research-validation.yaml)
- [`revenue-growth`](skillsets/revenue-growth.yaml)
- [`sales-marketing`](skillsets/sales-marketing.yaml)
- [`skill-security-audit`](skillsets/skill-security-audit.yaml)
- [`support-success`](skillsets/support-success.yaml)
- [`technical-documentation`](skillsets/technical-documentation.yaml)
<!-- manifest-index:end -->

</details>

## Documentation and safety

- **Use:** [Host setup](docs/setup/README.md), [examples](docs/examples/README.md),
  [Context7 documentation](https://context7.com/jeremylongworth-source/agentskills),
  and [troubleshooting](docs/troubleshooting.md). Context7 retrieves guidance;
  it does not install skills.
- **Build:** [Authoring skills](docs/authoring-guide.md),
  [authoring bundles](docs/bundle-authoring-guide.md), and [bundle briefs](docs/bundles/README.md).
- **Review:** Preview instructions and scripts before use. Keep credentials
  out of skill files and use separate approval for publishing, live system
  changes, and other high-impact actions.
- **Maintain:** [Contributing](CONTRIBUTING.md), [changelog](CHANGELOG.md),
  [security policy](SECURITY.md), [code of conduct](CODE_OF_CONDUCT.md),
  and [MIT license](LICENSE).

## Sponsor AgentSkills

If your team relies on AgentSkills to make agent workflows easier to repeat
and review, sponsorship helps sustain the work behind the library: maintaining
host setup guides, testing routing changes, and keeping examples and release
notes current.

[**Sponsor AgentSkills on GitHub**](https://github.com/sponsors/jeremylongworth-source)
· [Explore the PMGate ecosystem](https://pmgate.ai/)
