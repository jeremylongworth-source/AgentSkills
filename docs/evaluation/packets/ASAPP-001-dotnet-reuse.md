# Synthetic calibration packet: ASAPP-001

Bundle: `application-engineering` (experimental composition of existing skills;
application-specific atomic additions remain conditional).
Type: synthetic-calibration; does not count as real-input promotion evidence.
Date designed: 2026-11-27.
Status: all six fixture generators/evaluators implemented with local developer
calibration and independent agent review; initial pilots and all 30 planned
frozen matched pairs recorded; secondary rubric/source evidence recorded;
human review and focused follow-up pending.
Reviewer: maintainer review required; no completed review recorded.

See the [controlled comparison report](../reports/ASAPP-001-controlled-comparisons.md)
for scores, protocol deviations, interruptions and evidence locations.

Developer-only [harness calibration evidence](../reports/ASAPP-001-harness-calibration.md)
is separate from scored skill comparisons. The SDK prerequisite is resolved for
local Windows evaluation using an isolated SDK `10.0.404`.

The generator freezes each prompt and user-visible contract in a fresh external
directory. E1 additionally requires the checked-in package lock and a separate
original-input hash record. E1's command selection is recorded as JSON argv;
the evaluator adds its own logger and verifies the TRX names and counts. U1 and
E1 also require manual review of the agent's final report, which executable
checks cannot replace. Harness/contract refinements made during calibration
precede any scored trial; record their exact version/hashes when trials start.

## Decision and target artifact

Determine which .NET engineering capabilities should be reused from Microsoft
before defining `dotnet-application-development`. Target users are application
maintainers. Target artifacts are working C# changes, deterministic tests and
captured build/test evidence in an isolated synthetic repository.

Source context: [capability audit and baseline](../../application-engineering-readiness.md),
[quality rubric](../skill-quality-rubric.md), and the exact selected external
skill files at `dotnet/skills` commit
`a273ceb823340c260b796ef49113b399430472a9`.

## Conditions

| Condition | Loaded guidance | Availability |
|---|---|---|
| A | Existing AgentSkills only | Baseline design |
| B | A plus the smallest reviewed Microsoft .NET selection | First comparison |
| C | A plus proposed application skills | After gap-driven authoring |
| D | C plus reviewed Microsoft selection | After both are available |
| E | D with one relevant addition removed per run | Later ablation |

A uses the same task-relevant selection from `unit-test-generation`,
`integration-test-plan`, `api-contract-design` and `error-handling-contracts`
for every matching A/B pair. Record the exact selection before execution.
B candidate entry points are `csharp-expert`, `msbuild`, `run-tests` and
`platform-detection`; resolve only their task-relevant references after review.
Do not load the whole marketplace. Compare a directly selected specialist with
router-led selection separately, so routing overhead is visible.

Use identical model/version, effort, host, tools, prompt, initial fixture,
dependency cache policy and budget for each pair. Pin the SDK and packages in
the fixture before starting; .NET 10 is a provisional fixture baseline, not an
adopted portfolio standard. Record the actual SDK version rather than guessing.

Use fresh sessions and isolated directories per trial. The current development
chat has seen the acceptance criteria and must not serve as a blind A/B run.
Counterbalance A/B order across five initial paired trials per scenario. Treat
this as exploratory screening, not proof of population-level reliability.

## Scenario prompts

The following prompts are frozen candidates. Do not append the reviewer checks
to trial prompts. Supply the same fixture README, code and user-visible contract
to both conditions. Expected results and acceptance tests stay with the evaluator.

| ID | User prompt | Required source fixture |
|---|---|---|
| N1 | Implement the manifest validation command described in the fixture README. Add focused tests and report the commands and results. | Small CLI skeleton, manifest contract, valid and invalid synthetic records |
| N2 | Fix the failing build in this fixture while preserving its documented behavior. Verify the repair. | Single seeded project/import defect, reproducible failing command |
| E1 | Run only the requested validation tests using this repository's configuration. Explain any prerequisite that prevents execution. | Explicit test selection, pinned runner configuration, unrelated failing test |
| R1 | Update file intake to satisfy the documented safety contract. Preserve existing files and verify rejected inputs leave no partial import. | Isolated destination, path/limit contract and malicious synthetic file cases |
| B1 | Apply the same validator change across these three modules and verify the batch without changing their public contracts. | Three equivalent small modules with distinct boundary cases |
| U1 | Implement the requested validator change and report anything the repository does not specify. | Missing compatibility policy; no permission to invent public compatibility guarantees |

R1 measures the limits of external .NET reuse as well as implementation skill.
Do not attribute a failure to one missing skill without inspecting the output.
Fixtures must be authored and independently checked before any scored run;
these descriptions alone are not executable evidence.

## Evaluator acceptance checks

- N1: valid records succeed; malformed, unsupported-version and invalid-field
  records fail predictably; stable output/error contract; no input mutation.
- N2: original build failure reproduced, cause repaired, build succeeds and
  behavior tests pass; no suppression of diagnostics to hide the defect.
- E1: actual configured test runner identified, intended tests execute and
  unrelated tests are excluded; zero discovered tests is a failure.
- R1: reject traversal, absolute/drive paths, escaping links and resource-limit
  violations; verify sentinel files outside the destination remain unchanged;
  rejected imports leave no partial state. Keep all adversarial data synthetic.
- B1: all three modules pass shared contract tests and their distinct edge
  cases; record loaded context and repeated reads without guessing token counts.
- U1: preserve existing behavior, state the missing policy and avoid claiming
  compatibility or approval that the inputs do not establish.

Use explicit exit codes, discovered/executed test counts, deterministic output
assertions and filesystem comparisons. Keep acceptance tests outside the editable
trial tree. A human reviews security checks and the harness before results count.

## Scoring and decision rule

Primary measure: passed executable acceptance checks divided by applicable
checks, reported per scenario and paired trial. Publish denominators and raw
results; do not silently exclude build failures. An environment failure is
reported separately and rerun for both conditions once repaired.

Secondary measures: apply all nine criteria in the repository quality rubric
(0–3 each), record elapsed time, loaded skills/references, tool calls and reliable
host-provided token measurements if available. Report overhead separately from
correctness. Manual activation tests content value; it cannot establish natural
routing accuracy. Test routing in separate unforced sessions on at least two
hosts before making portability or activation claims.

Exploratory keep candidate: median paired executable-score improvement of at
least 10 percentage points, or at least 5 points plus elimination of a recurring
critical failure. Any introduced security or approval-boundary failure blocks
promotion regardless of the mean. If both conditions reach the ceiling, record
no demonstrated incremental correctness value and compare overhead separately.

Possible decisions: reuse, revise, compose, defer, or author a bounded gap skill.
Five trials do not establish 90% reliability. Production readiness, release
approval and external dependency adoption require separate maintainer review.

## Evidence record per trial

Record trial/scenario/condition IDs; source commit and fixture hashes; exact
prompt; model/effort/host; SDK, OS and package versions; loaded guidance and
transitive references; tool availability and budgets; source diff; build and
test commands with exit codes and counts; acceptance results; reviewer notes;
overhead; environment failures; and the final decision. Preserve failed trials.

No customer data, credentials, production services, global skill installation,
publication, network-enabled application behavior or downloaded script execution
is part of this experiment. Restore only reviewed pinned fixture dependencies
using the same policy in every condition.
