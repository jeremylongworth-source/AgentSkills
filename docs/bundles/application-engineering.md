# Application Engineering Bundle Brief

Status: experimental composition; executable comparisons and maintainer review
are in progress. This is not a production-readiness or platform-support claim.

## Problem

Standalone application work repeatedly combines architecture, portable contracts,
local data review, implementation verification, accessibility and release review.
Installing separate backend, quality and engineering bundles adds unrelated
service/deployment guidance. A focused composition reuses existing atomic skills
while application-specific gaps are measured.

## Target User

Maintainers building small independently usable desktop, CLI or web applications
with deterministic cores and optional agent integrations.

## Included Skills

- `issue-to-plan`: scope the task and acceptance criteria.
- `architecture-docs`: record boundaries and evidence-backed stack decisions.
- `api-contract-design`: define integration contracts without inventing HTTP services.
- `database-schema-review`: review persistence, constraints and migration risks.
- `error-handling-contracts`: keep CLI/file/process errors predictable.
- `unit-test-generation`: implement deterministic behavior checks.
- `integration-test-plan`: verify file, process, storage and contract boundaries.
- `accessibility-test-plan`: distinguish automated checks from manual platform evidence.
- `supply-chain-review`: inspect dependencies, pins and update risks.
- `pr-review`: review implementation and missing validation.
- `regression-check`: target compatibility and changed-behavior risks.
- `release-launch-readiness`: prepare distribution and approval gates.

The [first comparison round](../evaluation/reports/ASAPP-001-controlled-comparisons.md)
supports reuse of existing contract/test guidance. It does not prove this complete
composition or any proposed new atomic skill improves outcomes. No Microsoft
skill is a mandatory dependency or installed by this manifest.

## Context Files

Use the repository's own requirements, architecture decisions, public data
contracts, test commands and release policy as authoritative inputs. Read only
the files needed for the task; do not require new context files or a fixed UI,
database, programming language, cloud service or MCP server.

## MCP Preset Intent

`docs-research` is an optional source of current framework documentation. Core
application behavior and local validation must remain usable without MCP.
Installation of the manifest does not itself connect a service.

## Safety Rules

- Make scoped local changes and verify actual behavior before claiming success.
- Define accepted formats and limits explicitly. Positive compatibility cases
  matter as well as rejection cases; do not silently narrow a supplied contract.
- Keep synthetic fixtures separate from production apps and user data.
- A matching hash establishes byte identity, not source authenticity or approval.
- Preserve explicit approval for consequential dependency/stack adoption,
  public compatibility policy, publication and production changes.
- Do not infer cross-platform support from a successful local build.
- Follow repository migration, review and release gates; do not invent them.

## Pilot Metrics

- Operational: successful task completion and actionable failure evidence.
- Quality: executable acceptance, compatibility, preservation and security checks.
- Adoption: intended routing and avoidance of unrelated workflow activation.
- Economic: measured context/tool overhead when reliable host data is available.

No speed, token-saving or reliability benefit is established by installation or
structural validation. New persistence, ingestion, evidence-integrity and
calculation guidance remains conditional on larger fixture results.

## Acceptance Criteria

- Manifest references existing validated skills and installs in project scope.
- Contract/test tasks select only the relevant skills; simple Python test work
  does not activate desktop, database, MCP or release workflows.
- Local commands, executed tests and unavailable checks are reported accurately.
- Supported host/platform claims match observed evidence.
- Larger EvidencePack, CalcBench and interoperability fixtures, repeated
  comparisons and human review remain required before promotion.

## Install Notes

Prefer project scope and the smallest useful skill selection. Follow the
[host setup guides](../setup/README.md). There is no new routing template:
existing skill descriptions handle discovery, with live routing validation
still pending. Do not install the entire external .NET marketplace implicitly.
