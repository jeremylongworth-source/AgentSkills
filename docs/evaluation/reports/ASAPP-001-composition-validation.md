# Application-engineering composition validation

Date: 2026-11-27.
Status: experimental composition installed and locally checked; promotion pending.

## Package and installation

The [manifest](../../../skillsets/application-engineering.yaml) composes 12
existing skills. The [bundle brief](../../bundles/application-engineering.md)
records its scope, conditional gaps and review boundaries. No atomic skill,
framework-specific routing template, mandatory Microsoft dependency or new
installer behavior was added.

Project-scope dry run and actual installation succeeded in a separate synthetic
project under local application data at
`AgentSkills/evaluation/application-engineering-install-check`. It contains
exactly 12 skill directories under `.agents/skills`. No `AGENTS.md` was created;
MCP and routing installation were not requested. An initial dry-run attempt
correctly refused a nonexistent project root; creating the isolated project
resolved that prerequisite without changing the installer.

## Five task-level routing observations

Five fresh agents worked in separate synthetic directories with the installed
catalog. Neither received expected routes or instructions naming particular
skills. They discovered descriptions and selected the workflows needed for the
task; they were told to use the local catalog. This is task-level selection
evidence, not proof of native automatic activation or a routing accuracy rate.

| Task | Selected workflow bodies | Observed output |
|---|---|---|
| Define local CLI JSON contract/errors and focused unit/integration checks | `api-contract-design`, `error-handling-contracts`, `unit-test-generation`, `integration-test-plan` | Contract draft with source/proposal distinctions, version/error cases and file/process checks; no HTTP service added |
| Add tests for a small in-memory Python CSV helper | `unit-test-generation` only | Eight deterministic unittest cases; no UI, database, MCP or release workflow selected |
| Correct one spelling mistake in a helper README | None | Catalog descriptions inspected; exact single-word replacement; no workflow bodies/references or application tests |
| Plan accessibility evidence for a future record-review shell | `accessibility-test-plan` only | Separates proposed automated/manual cases, approvals and evidence; selects no framework, standard or tool and claims no product pass |
| Plan packaging/lifecycle evidence before a distributable proposal | `release-launch-readiness`, `integration-test-plan`, `supply-chain-review` | Covers clean environment, offline startup, upgrade/downgrade/rollback, uninstall preservation and exact-artifact review; no packaging technology chosen or executed |

Both selections match the new structural scenarios. The contract agent read
the four corresponding checklists; the Python agent read only the unit-test
checklist. Neither loaded the entire bundle's workflow bodies.

The additional documentation negative selected no workflow body or reference.
The parent compared final bytes with the exact expected `paramters` →
`parameters` replacement and verified equality. Initial README SHA-256 was
`3235937464a1a501f8e98e4b0459c0bed62a088e8e86b7648cc2213cac16db0e`;
final SHA-256 was
`ca5bc72c0d49c25d7d9ca74d760a32ef930d0330efcc7c42c97a83fe5e0d9277`.
No helper invocation or test suite was appropriate to this spelling-only task.

Two additional positive assessments cover the composition's accessibility and
delivery-planning claims as guidance. The accessibility plan ties keyboard,
screen-reader, focus, stale-review and export observations to future approved
requirements and named evidence fields; no existing desktop shell or compliance
result is invented. The packaging plan separates rollback from downgrade,
preserves user-owned data, binds review to exact artifact identity and narrows the
skill-focused supply-chain checklist to applicable provenance/license questions.
It explicitly leaves platform facts and tooling for a future approved candidate.
The parent read both plans and verified unchanged README hashes. Neither agent
implemented, built, installed, packaged or tested a product; these assessments
do not close product accessibility or shipping gates.

The contract fixture lacked actual command syntax, exact exit codes and a
runner. The agent identified those gaps and labeled proposed wire/error details;
it did not claim executable validation or preservation of undocumented command
behavior. It lacked a before-hash for its README, so byte-for-byte source
preservation was not independently established for that task.

The Python agent's `python -B -m unittest discover -v` passed eight cases. The
parent independently ran the same command and observed all eight passing. This
checks current helper behavior, not cross-platform compatibility or exhaustive
CSV parsing. No packages, services or application implementation were needed.

Raw outputs and reports are outside the repository under
`AgentSkills/evaluation/application-engineering-routing/contract`, `/python`
and `/documentation`
as well as `/accessibility` and `/packaging`
in local application data. Exact model/effort metadata was unavailable, as in the
paired comparisons. Human review and broader unforced routing trials remain.

## Repository validation

`./scripts/release-check.ps1 -SkipPublishDryRun` completed with exit 0 after the
composition and structural scenarios were added. Captured output confirms:

- 167 skill files, 36 skillsets, 127 routing scenarios and docs consistency validated.
- All 36 skillset installation dry runs passed.
- Fresh-home smoke checks passed for Global Foundation, game-dev and all skills.
- Seven installer regressions and 34 ASAPP harness/pair-tool regressions passed.
- Skillset listing, whitespace, secret and local-path checks passed.

The publish dry run was skipped; no publication occurred. Raw gate output is
retained locally as `agentskills-asapp-composition-release-check.log` in temporary
storage. Subsequent documentation edits passed docs consistency and whitespace
checks. A local gate does not establish model effectiveness or release readiness.

## Remaining promotion requirements

Complete the repeated comparisons, larger EvidencePack/CalcBench/interoperability
fixtures, additional host/platform work, and maintainer review. Add atomic skills
only where those exercises demonstrate a gap. Keep public compatibility, supported
stack, external dependency and release decisions under the designated human gates.
