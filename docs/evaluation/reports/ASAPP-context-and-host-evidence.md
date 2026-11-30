# AS-APP context and host evidence

Date: 2026-11-27. Status: measured local evidence; human review pending.

## Context measurement

Applied the installed skill-token-overhead-review workflow and checklist. The
experimental application-engineering manifest composes existing skills without
a router or host-specific loading directives. The
[task-level observations](ASAPP-001-composition-validation.md) selected four
workflows for contract planning, one for a small Python helper and none for a
spelling-only README edit. Two additional plans selected one accessibility
workflow and three delivery-related workflows. Their reports
name the workflow bodies and corresponding checklists actually read; neither
selected all twelve bodies. All five discovered the local catalog descriptions.

[File measurements](ASAPP-context-measurements.json) record raw UTF-8 bytes,
whitespace-delimited words and SHA-256 for current source files. SKILL.md totals
include frontmatter. Reference totals count all reference files for the selected
skills, which here correspond to their reported checklists.

| Selection | Workflow files | SKILL.md bytes | Words | Reference bytes |
|---|---:|---:|---:|---:|
| Entire composition | 12 | 19,388 | 2,665 | 7,861 |
| Contract task subset | 4 | 5,977 | 838 | 1,967 |
| Python helper subset | 1 | 1,391 | 209 | 388 |
| Documentation typo subset | 0 | 0 | 0 | 0 |
| Accessibility plan subset | 1 | 1,458 | 197 | 547 |
| Packaging plan subset | 3 | 4,885 | 650 | 2,044 |

These are file-size measurements, not measured prompt tokens, transcript sizes,
host context occupancy or monetary savings. Catalog discovery, task prompts,
command output, model reasoning and tool overhead are additional and were not
tokenized. Exact runtime model/effort and reliable token telemetry were unavailable.
No claim of exact token savings or general routing accuracy follows.

Observed value is limited but concrete: the contract task distinguished missing
CLI policy from proposals; the Python task produced eight passing tests without
loading database, UI or release workflows. The .NET content comparisons currently
show no correctness gain from extra Microsoft guidance, so they do not justify
loading that guidance for every application task. They do not show that selected
external guidance lacks value on other tasks.

Recommendation: keep the existing composition experimental, discover metadata
first and load only task-relevant workflows/checklists. Defer new atomic skills
and a routing template until repeated tasks demonstrate distinct procedural
value. No safety, approval or validation instructions were removed. Keep native
skill invocation/LSP/MCP behavior in host-specific integration notes rather than
assuming every host supports the upstream Microsoft router.

## Host and platform evidence

| Surface | Evidence | Limit |
|---|---|---|
| Windows 11 AMD64, build 26200 | Local command output: Windows-11-10.0.26200-SP0; isolated .NET SDK 10.0.404 and Python 3.14.3 | One host, not an OS compatibility matrix |
| Codex evaluation agents | Fresh isolated sessions, explicit guidance content, counterbalanced A/B dispatch, frozen evaluator and reports | Forced guidance, not native automatic activation; exact model/effort unavailable |
| Project-local installation | Actual twelve-skill installation under `.agents/skills`, no generated AGENTS.md or MCP configuration | Synthetic project only; not production onboarding |
| Installer repository checks | All 36 skillset dry runs, fresh-home smoke checks, seven scope/preservation tests passed | Installation behavior, not skill effectiveness |
| Standalone .NET/Python core | ASAPP-004 reference passed 124 checks; four deliberate defects rejected on prior 122-check corpus; source review found no runtime/adapter launch path | Source inspection is not process-monitoring proof; no optional adapter installed |
| EvidencePack recovery/locking | Fresh-process recovery/failpoint and exclusive Windows lock assertions exercised | Process interruption only; no power-loss or concurrent privileged actor guarantee |
| Symlinks | Windows error 1314 retained; supplemental Ubuntu 24.04 WSL2 run passed all 20 link assertions and 334 total checks | Original Windows acceptance stays false; full Linux matrix not assessed |
| WSL/Linux | Same EvidencePack managed artifact exercised on WSL2, Python 3.12.3 and checksum-verified Linux SDK 10.0.404 | Local virtualized environment; no broad platform/activation claim |
| macOS, desktop UI/accessibility, packaging | Not exercised | No support/readiness claim |
| ChatGPT/Claude native activation, Microsoft plugin/LSP/MCP | Not exercised or enabled | Text reuse and installation do not prove native integration |

Supported-stack adoption, public compatibility, external dependencies and release
remain maintainer decisions. This evidence supports a local experimental workflow;
it does not authorize production application creation or publication.

## Current repository checks

The latest `./scripts/release-check.ps1 -SkipPublishDryRun` completed with exit 0:
167 skills, 36 skillsets, 127 routing scenarios, documentation, all skillset dry
runs, fresh-home smoke checks, seven installer regressions and 71 ASAPP tests
(70 passed, one symlink-capability skip). Secret, local-path and whitespace
checks passed. A separate `gh skill publish --dry-run` also exited 0; local help
defines that option as validation without publishing. No release was created.
Later report edits passed documentation consistency and whitespace checks.

Logs were copied from temporary storage to the separate evaluator's
`validation-20261127` directory with a command/exit-code record. Their SHA-256
values are respectively
`94bae234a8c2a2bc3ba6ec2769f1f5b6db478feab9c1c99f7fd37d9dd84ee6ad` and
`e76a2157b0f240df8c74f6753877041a6f1f1709c11b730dd21ed92c5fe77906`.
