# Application engineering readiness (AS-APP)

Status: experimental composition implemented; all 30 .NET reuse pairs recorded;
EvidencePack, calculation and interoperability calibration in progress.
Reviewed: 2026-11-27.

## Scope and authority

This work continues the ChatGPT discussion **AgentSkills DotNet Expansion**
(`6b09c74f-b300-83ea-99fd-537e1f2d6351`) and its attached application
engineering readiness research. The latest consolidated proposal replaces the
initial 45-skill discovery inventory with seven foundational candidates and
five conditional additions or extensions. Research recommendations are not
release approval or evidence that a capability works.

AS-APP covers AgentSkills capability development. PMGA-APP covers application
discovery and eventual product development. PMGA-INTEROP is a proposed shared
contract workstream. Application implementations belong outside this repository;
only bounded synthetic fixtures should be used for engineering evaluation.

### Application workspace handoff

The [OpenApps portfolio scope review](openapps-portfolio-scope-review.md) records
the proposed standalone cuts and the EvidencePack feasibility gate. Formal owner
dispositions remain in the portfolio dossier.

The maintainer has designated a separate `OpenApps` parent directory, with one
folder/local repository location per application. Application research stays
with its application; these explicitly connected reports may inform relevant
AS-APP fixture requirements without making one application's architecture a
portfolio-wide requirement. Keep synthetic evaluation workspaces separate from
these research and future production repositories.

Inventory observed on 2026-11-27:

| Application | Research file in application folder |
|---|---|
| EvidencePack | `deep-research-report.md` present |
| CalcBench | `deep-research-report.md` present |
| FieldForms | `deep-research-report.md` present |
| ShiftBridge | `deep-research-report.md` present |
| ReviewGate | `deep-research-report.md` present |
| DataBridge | `deep-research-report.md` present |
| TraceLite | `deep-research-report.md` present |
| IssueTrack | `deep-research-report.md` present |
| ProcedureKit | `deep-research-report.md` present |
| ReportForge | `deep-research-report.md` present |
| SkillComposer | `deep-research-report.md` present |
| SolutionBuilder | `deep-research-report.md` present |

All 12 folders and research files exist; none contained a `.git` entry when
rechecked. File presence and report titles do not establish reviewed
requirements or implementation readiness. Before using a report, read its
relevant contents, record the exact input revision/hash and distinguish research
recommendations from approved decisions. Recheck availability when work reaches
an application rather than assuming this inventory remains current.

## Repository baseline

- Local HEAD: `45f314d2a3d3201dd5a0304a3a4f3a5f23a905a2`.
- Latest published version reported by README: `v0.2.2`.
- Local inventory: 167 `SKILL.md` files and 35 skillset manifests.
- Pre-existing working changes: modified `docs/roadmap-research-plan.md` and
  untracked `docs/claude-directory-integration-research.md`. These are outside
  this change. The working tree is not an immutable benchmark baseline.
- Existing `engineering-delivery` and `backend-api` manifests compose relevant
  workflows but neither declares a .NET implementation skill.
- `dotnet --list-sdks` could not run because the command was unavailable on PATH;
  no SDK directory was found in the two standard Windows Program Files locations.
  This does not establish that no SDK exists elsewhere.

An isolated, SHA-512-verified SDK `10.0.404` is now available for evaluation.
All six scenario generators/evaluators have been implemented and calibrated locally;
see the [calibration evidence and remaining work](evaluation/reports/ASAPP-001-harness-calibration.md).
System PATH is unchanged; the initial baseline observation above is historical.

Before live trials, use an isolated checkout at the recorded HEAD, explicitly
record any additional input patch and its hash, and keep evaluation outputs
outside the source checkout. Never reset the current working tree for a trial.

### Baseline validation observed

Ran `./scripts/release-check.ps1 -SkipPublishDryRun` before these documentation
additions. The command completed with exit code 0; its captured output reported:

- 167 skill files, 35 skillsets, 125 routing scenarios and docs consistency validated.
- All 35 skillset installation dry runs passed.
- Fresh-home installation smoke checks passed for `global-foundation` (13 skills),
  `game-dev` (23 skills) and `all` (167 skills).
- All seven installer scope/preservation regression tests passed.
- Whitespace, skillset listing, secret and local-path checks completed successfully.

The publish dry run was deliberately skipped. This is local Windows repository
validation, not .NET, cross-platform, live routing or release-readiness evidence.
After the documentation additions, `python scripts/validate-docs.py --repo-root .`
and `git diff --check` also passed. Raw baseline output was captured in temporary
local storage; retain a durable run log with future scored trial artifacts.

## Capability audit

The table is a static assessment of checked-in skill workflows and manifests,
not a benchmark result. Existing skill names link to the inspected source.

| Candidate | Existing coverage | Remaining application-specific gap | Initial disposition |
|---|---|---|---|
| S01 `application-stack-decision` | [architecture-docs](../skills/architecture-docs/SKILL.md) documents boundaries and tradeoffs | Reversible stack selection using application constraints and evidence | Small new skill candidate |
| S02 `dotnet-application-development` | [unit-test-generation](../skills/unit-test-generation/SKILL.md) and engineering-delivery support implementation validation and review | SDK/project workflow and integration of application constraints | Defer scope until Microsoft reuse trials |
| S03 `cross-platform-desktop-development` | [accessibility-test-plan](../skills/accessibility-test-plan/SKILL.md) covers platform and manual accessibility checks | Desktop lifecycle, filesystem integration and platform-specific evidence | New skill candidate; no universal UI choice |
| S04 `local-first-data-design` | [database-schema-review](../skills/database-schema-review/SKILL.md) covers constraints, migrations and rollback risks | Application-owned SQLite state, atomic operations, tested backup/recovery | Extend or compose first; separate skill only for distinct workflow |
| S05 `secure-file-ingestion` | [supply-chain-review](../skills/supply-chain-review/SKILL.md) addresses dependency provenance | Untrusted paths, archives, links, resource limits and safe failure | New skill candidate |
| S06 `application-data-contracts` | [api-contract-design](../skills/api-contract-design/SKILL.md) covers validation, compatibility and examples | Portable file contracts and cross-language validation | Evaluate extension versus new skill |
| S07 `application-evidence-integrity` | Schema and contract skills support record shape and auditability | Byte identity, provenance limits and version-bound review invalidation | New skill candidate |
| S08 `mcp-application-integration` | backend-api supplies contract and service-boundary workflows | Application adapter authorization and failure isolation | Conditional on fixture need |
| S09 `application-release-packaging` | [release-launch-readiness](../skills/release-launch-readiness/SKILL.md) covers release gates and rollback | Installer/portable package behavior and platform validation | Prefer a focused extension if trials justify it |
| S10 `application-supply-chain-release` | supply-chain-review covers pins and source review | Application SBOM/attestation generation and verification | Conditional extension; do not duplicate provenance review |
| S11 `python-application-interop` | [integration-test-plan](../skills/integration-test-plan/SKILL.md) covers component and contract failure tests | Process boundaries, interpreter/dependency isolation and portable errors | Conditional on interop fixture |
| S12 `scientific-calculation-validation` | unit-test-generation supports deterministic known-answer tests | Units, precision, formula identity and reproducibility | Conditional on CalcBench fixture |

The seven foundational names remain candidates, not a required authoring count.
Prefer existing workflows where they solve the task. An experimental
`application-engineering` manifest now composes 12 existing skills; no new routing
template, installer behavior or external skill dependency is introduced.

## External .NET reuse review

Read-only source inspection used the official [dotnet/skills repository](https://github.com/dotnet/skills)
at commit `a273ceb823340c260b796ef49113b399430472a9`.
The repository license is MIT, attributed to the .NET Foundation and contributors.
The source was cloned into temporary storage for inspection; no plugin was
installed and no downloaded script was executed.

Inspected entry points:

- `plugins/dotnet/skills/csharp-expert/SKILL.md`: specialist routing plus a C# fallback.
- `plugins/dotnet/skills/msbuild/SKILL.md`: build diagnosis and isolated build verification.
- `plugins/dotnet-test/skills/run-tests/SKILL.md`: repository-compatible test execution.
- `plugins/dotnet-test/skills/platform-detection/SKILL.md`: test platform selection evidence.

These make generic C# and test-command duplication a material risk. They do not
prove coverage of secure ingestion, local-first recovery or evidence integrity.
The router assumes host capabilities such as skill invocation and optional LSP;
host adaptation must be recorded rather than silently treated as portable.

This is a scoped content review, not supply-chain clearance for the entire
repository. Before enabling a selected external skill, inspect its complete
transitive references, scripts, host assumptions and install configuration at
the pinned commit. Do not enable bundled MCP servers, LSP downloads or unrelated
plugins as a side effect. Re-review changed content before updating the pin.

## Development sequence and evidence gates

1. Capture baseline validation output and resolve relevant failures.
2. Prepare the [ASAPP-001 reuse experiment](evaluation/packets/ASAPP-001-dotnet-reuse.md),
   including isolated inputs and an independently reviewed acceptance harness.
3. Compare existing AgentSkills with the smallest reviewed Microsoft selection.
4. Author only gaps demonstrated by the comparison; keep technology details in
   dated references with explicit recheck conditions.
5. Compose one proposed `application-engineering` skillset and test routing,
   including unrelated Python and documentation requests as negative cases.
6. Evaluate EvidencePack, then CalcBench and interop as bounded synthetic fixtures.
7. Preserve separate maintainer gates for dependency adoption, supported stacks,
   public compatibility policy, publication and production application readiness.

No production app, portfolio-wide UI standard, external dependency mechanism,
or release is authorized by a successful structural validation run.

## Completion evidence tracker

Updated 2026-11-28. The [EvidencePack comparisons](evaluation/reports/ASAPP-002-comparisons.json)
contain two of five pairs. In pair two, B passed 2,765/2,766 and A passed
2,763/2,766. The difference comes from two assertions on the same locked-state
error. Windows link creation remained unavailable in both arms.

The [interop comparisons](evaluation/reports/ASAPP-004-comparisons.json) contain
three of five pairs. Pairs one and three tied at 124/124. In pair two, A passed
124/124 and B passed 62/124. All 62 failed responses matched the expected JSON,
exit code and empty stderr, but ended with CRLF where the contract requires LF.

The [accepted-format follow-up](evaluation/reports/ASAPP-005-comparisons.json)
contains two of five pairs. Both guidance selections scored 34/35 in each pair.
The [calculation rubric](evaluation/reports/ASAPP-003-rubric.json) records all
90 secondary scores across ten outputs. Human review remains pending.

| Goal requirement | Current evidence | Remaining work |
|---|---|---|
| Repository baseline | Exact HEAD, inventory and baseline release checks captured | Revalidate final implementation |
| Local .NET prerequisite | Isolated checksum-verified SDK 10.0.404 | Keep first-run effects disabled and cache policy fixed |
| Synthetic comparison harness | Six scenarios calibrated; independent agent review and 34 harness/pair-tool regression tests | Human harness/security review; preserve frozen inputs for scored trials |
| Microsoft reuse experiment | [30/30 planned matched pairs](evaluation/reports/ASAPP-001-controlled-comparisons.md); all paired differences zero; 60 outputs/540 secondary rubric scores recorded | Human review and focused composition follow-up; historical executable hashes unavailable |
| Gap-driven skill authoring | No generic C# correctness gain observed; R1 ZIP64 false rejection occurred in four of five pairs in both conditions | Focused accepted-format follow-up before deciding on additions |
| application-engineering composition | Experimental 12-skill manifest and brief; dry-run and isolated project install passed | Live routing/effectiveness evidence and maintainer promotion review |
| Natural routing and negative cases | [Five task-level catalog selections](evaluation/reports/ASAPP-001-composition-validation.md): contract, Python/documentation negatives, accessibility and packaging workflow plans; source/claim boundaries reviewed | Broader/native discovery and additional-host activation evidence; product UI/packaging tests remain separate |
| EvidencePack engineering fixture | [Calibration](evaluation/reports/ASAPP-002-harness-calibration.md) plus [first controlled pair](evaluation/reports/ASAPP-002-comparisons.json): both 2,763/2,766; identical locked-state error misclassification and Windows links unavailable; disclosed staging, no integrity drift | Four pairs and human review; overall acceptance false; product accessibility/packaging remain separate |
| CalcBench engineering fixture | [Bounded calculation kernel](evaluation/packets/ASAPP-003-calculation-kernel.md): all five A/B pairs 52/52 in both arms; eight oracle tests and [two executed upstream parity cases](evaluation/reports/ASAPP-003-upstream-parity.md) | Secondary assessment and human review; OEE/yield policy explicitly unresolved; UI/platform gates separate |
| Interoperability fixture | [Calibration](evaluation/reports/ASAPP-004-harness-calibration.md) and [first controlled pair](evaluation/reports/ASAPP-004-comparisons.json): both 124/124; bytecode-suppressed helper imports; source/runtime-independence review recorded for calibration | Four pairs, controlled-source independence review, secondary assessment and human review |
| Supported hosts/platforms | [Explicit local host matrix and static context measurements](evaluation/reports/ASAPP-context-and-host-evidence.md) | Additional host/platform and native activation evidence; no broad compatibility claim |
| Maintainer review package | Research and calibration evidence in progress | Consolidated results, risks, adoption/release decisions and approval gates |

The corrected local release check completed with the publish dry run skipped.
It verified 167 skills, 36 skillsets, 127 routing scenarios, install dry runs,
fresh-home smoke checks, seven installer tests, 71 ASAPP tests and eight
exit-propagation tests. One Windows symlink-capability test was skipped.
An earlier run incorrectly continued after a documentation validator failure.
The missing link was repaired, and the PowerShell wrappers now stop on nonzero exits.

The active development goal is broader than the six comparison scenarios. Their
successful calibration or a single working trial does not complete this tracker.
