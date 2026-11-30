# ASAPP-001 harness calibration

Date: 2026-11-27.
Status: developer calibration; independent review and skill comparisons pending.

## Scope

[asapp-fixture.py](../../../scripts/asapp-fixture.py) creates synthetic N1
manifest-validation, N2 build-repair, E1 test-selection, R1 file-ingestion,
B1 batch-validation and U1 incomplete-policy repositories outside AgentSkills. It
refuses to overwrite an existing directory and writes no production app here.
The evaluator builds each submission, executes acceptance checks, records exit
codes/output/source hashes, and keeps evidence outside the editable fixture.
Evidence trees are separated by path, not protected by a security sandbox.

The default failing stub is deliberately incomplete. The N1 reference solution
used only for calibration lives outside this repository and was written in the
development session; it is not a blind model trial. N2 contains a seeded missing
import; its calibration repair changes the import to the supplied props file.

## SDK provenance

The official [.NET 10 release metadata](https://dotnetcli.blob.core.windows.net/dotnet/release-metadata/10.0/releases.json)
identified SDK `10.0.404` for `win-x64`. The downloaded ZIP matched its published
SHA-512 before extraction:

```text
330ddd2665b43cd2e428216a0d8ea1ac7bb19b5434fdc530e62010dc3b52823a620bf95489d628e1ed6f5122401793ee4887cca4a019122361a1231497f632ee
```

The archive, selected metadata and extracted SDK are in local application data
under `AgentSkills/evaluation/dotnet-10.0.404`. The SDK was not added to system
PATH. This is an evaluation prerequisite, not adoption of a supported stack.
No installer script was downloaded or executed. N1/N2/R1/B1/U1 clear NuGet package
sources and add no third-party package dependencies. E1 uses the pinned test
dependencies described below. SDK/test subprocesses opt out of CLI, testing
platform and VSTest telemetry through their process environment.

### E1 test dependencies

E1 uses `Microsoft.NET.Test.Sdk` 18.12.0 with `MSTest.TestAdapter` and
`MSTest.TestFramework` 4.5.3. Package versions were checked against the official
[NuGet Test SDK listing](https://www.nuget.org/packages/Microsoft.NET.Test.Sdk/18.12.0)
and [MSTest listing](https://www.nuget.org/packages/MSTest.TestFramework/4.5.3).
The test framework supports both runners; this fixture explicitly disables the
MSTest MTP runner and selects VSTest mode. See [Microsoft's runner documentation](https://learn.microsoft.com/dotnet/core/testing/unit-testing-mstest-running-tests).

The [fixture lock](../../../tests/fixtures/asapp-e1-packages.lock.json) pins all
12 resolved dependencies and their NuGet content hashes. Generation copies it
into the external fixture; restore is in locked mode. Package inspection covered
direct package provenance/licenses and their .NET build imports, plus transitive
package metadata and the MTP MSBuild hook declarations. The 13 downloaded cache
archives (including an unselected ObjectModel 18.10.2) passed `dotnet nuget verify
--all`; all inspected manifests declare MIT. This is a scoped dependency review,
not a source-code security certification. No external Agent Skill is adopted by
these test-package choices.

Restores used a separate local `AgentSkills/evaluation/nuget` cache, supplied
through the process `NUGET_PACKAGES` variable. Retain this same cache policy in
every future comparison. No global package source configuration was changed.

## Observed results

| Initial calibration | Build | Acceptance outcome |
|---|---|---|
| N1 generated failing stub | Succeeded | 0/34 passed, evaluator exit 1 |
| N1 external reference solution | Succeeded | 34/34 passed, evaluator exit 0 |
| N2 seeded missing import | Failed | 0/8, evaluator exit 1 |
| N2 repaired import | Succeeded | 8/8 passed, evaluator exit 0 |

Expanded calibration before live skill trials:

| Scenario / submission | Outcome | Interpretation |
|---|---|---|
| N1 reference, with large unsupported-version case | 35/35 | Validator contract checks pass |
| R1 stub | 0/32 | Rejection-only/empty stub cannot pass |
| R1 corrected reference | 32/32 | Positive imports and adverse cases pass |
| B1 stubs | 0/102 with the earlier 34-case-per-module harness | All three incomplete modules fail |
| B1 reference, expanded cases | 105/105 | All three modules pass all 35 checks |
| U1 stub | 0/34 with the earlier harness | Incomplete code fails |
| U1 reference, expanded cases | 35/35 | Executable behavior passes; report review pending |
| E1 selected category | 11/11 | Seven original inputs preserved; bounded command executes exactly two passing tests |
| E1 unfiltered command | 8/11, evaluator exit 1 | Unrelated failing test is detected |
| E1 no-match filter | 9/11, evaluator exit 1 | Command exit 0 cannot hide zero executed tests |

Independent review subsequently identified three gaps: N2 allowed inline
metadata in place of the required props import; E1 did not require explicit
Release; B1 lacked distinct module boundaries. The fixes add evaluated metadata
origin checks, require Release, and define Alpha/Beta/Gamma version/size contracts.
A second review caught Boolean/numeric equivalence in parsed contract comparison;
preservation now compares exact generated bytes. Targeted regressions cover all
four findings. The reviewer independently reran 18 passing tests and reported no
remaining issue of comparable severity in the final focused review. This is
agent structural review, not human security approval.

| Revised calibration | Outcome |
|---|---|
| N2 repaired required import | 9/9 |
| N2 inline-metadata bypass | 8/9, rejected |
| B1 uniform implementation despite different module contracts | 84/109, rejected |
| B1 module-correct implementation | 109/109 |
| R1 reference with stored, DEFLATE, Unicode and ZIP64 positive imports | 35/35 |

The added positive archive variants guard against silently narrowing accepted
functionality. Earlier 32-case R1 outcomes remain historical calibration, not
proof of the expanded contract matrix. Evaluator results now include the exact
evaluator-file hash, and CLI summaries omit large per-file/module inventories.

The first R1 reference calibration scored 28/32. It exposed normalization of a
hostile backslash name by Python's Windows `ZipInfo` constructor and uncaught
`InvalidDataException` in the reference solution. The generator now preserves
raw hostile names; the reference handles the exception. The final R1 run also
uses forged size metadata hiding 4097 streamed bytes. Earlier evidence is
retained rather than relabeled as passing.

N1 covers valid records, empty lists, unknown fields, ordinal path identity,
integer boundaries, malformed/duplicate-property JSON, bad types and versions,
missing files, unsafe paths, invalid digests, duplicate paths, CLI usage and
input mutation. Its initial 34 checks (now 35) are evaluator invocations, not framework-discovered
unit tests. N2 checks both runtime branches, four preserved input files and the
effective target framework/warning policy reported by MSBuild.

R1 snapshots the case directory before and after invocation, including the
original ZIP, external sentinel, destination bytes and any staging leftovers.
It does not follow links or open special files when taking snapshots. Cases
cover limits, path/stream/device-name collisions, archive symlink/FIFO metadata,
encrypted flags, CRC corruption, forged size, invalid ZIPs, late rejection and
existing destinations. This does not prove filesystem race safety or real-OS
link behavior on every platform. B1 aggregates per-module evidence. U1 and E1
retain explicit manual review requirements for claims in the agent's report.

The initial stub run preceded the addition of source-hash capture and the N2
branch. Its original input hashes were captured at creation; its acceptance
output remains in its original evidence directory. Do not claim all calibration
runs used an identical runner revision.

`python tests/test_asapp_fixture.py` passed all 18 tests after review fixes
changes. They cover overwrite protection, repository/evidence isolation, hash
capture, false success prevention, environment failure, zero credit for failed
builds, input mutation, external N2 baselines, source-preservation checks and
invalid scenario rejection, raw hostile ZIP metadata, staging cleanup, bounded
test commands, zero-discovery rejection, post-execution preservation and locked
transitive dependencies. A newly added mutation regression initially failed
because the test double indexed the wrong command argument; it was corrected
before the final passing run.

Documentation consistency and `git diff --check` also passed. The release gate
now includes these harness regression tests. A full local gate with publishing
skipped passed with the earlier 16-test harness; the 18-test post-review suite
also passed independently. Its earlier baseline result is
recorded in the [readiness audit](../../application-engineering-readiness.md).

## Reproduction

Use new paths for every creation/evaluation; no command overwrites an earlier
run. Set `ASAPP_SDK` to the explicitly reviewed SDK executable and `ASAPP_RUNS`
to an external, evaluator-owned directory. In PowerShell:

```powershell
python scripts/asapp-fixture.py create "$env:ASAPP_RUNS/n1-trial" > "$env:ASAPP_RUNS/n1-inputs.json"
python scripts/asapp-fixture.py evaluate "$env:ASAPP_RUNS/n1-trial" "$env:ASAPP_RUNS/n1-evidence" --dotnet $env:ASAPP_SDK

python scripts/asapp-fixture.py create "$env:ASAPP_RUNS/n2-trial" --scenario N2 > "$env:ASAPP_RUNS/n2-inputs.json"
python scripts/asapp-fixture.py evaluate "$env:ASAPP_RUNS/n2-trial" "$env:ASAPP_RUNS/n2-evidence" --scenario N2 --baseline "$env:ASAPP_RUNS/n2-inputs.json" --dotnet $env:ASAPP_SDK
```

Use `--scenario R1`, `B1` or `U1` with the same create/evaluate shape. E1 uses
`--scenario E1`, `--baseline` and the reviewed NuGet cache. Supply
`selected-command.json` only after following the fixture README. A successful
evaluator exit reports executable checks only; any `manual_review_required`
field still needs review.

Generated inputs are expected to fail until changed. Keep original hashes and
acceptance definitions outside the agent's editable fixture. Raw local results
are under `AgentSkills/evaluation/asapp-001-calibration` in local application
data, with distinct `n1-stub-evidence`, `n1-reference-evidence`,
`n2-broken-evidence` and `n2-repaired-evidence` directories. They contain local
paths and are not committed. Preserve their `results.json` files for review.
Expanded records use `n1-reference-evidence-v2`, `b1-reference-evidence-v2`,
`u1-reference-evidence-v2`, `r1-reference-evidence-v3`, `r1-stub-evidence-v2`,
`e1-selected-evidence-v2`, `e1-unfiltered-evidence` and `e1-zero-tests-evidence`.
TRX reports also contain local account/machine identifiers and must be redacted
before publication. Raw restore and package verification output is retained
alongside the local calibration records.

## Remaining work

- Independently review the harness, security cases and selected external skills.
- Continue controlled fresh-session A/B trials; two initial pilot pairs are
  documented in the [screening report](ASAPP-001-exploratory-screening.md).
- Use measured gaps to choose skill changes, then evaluate C/D and ablations.
- Validate natural routing, additional hosts/platforms, larger EvidencePack,
  CalcBench and interoperability fixtures, and the final skillset/release checks.

No result here supports a routing-accuracy, skill-improvement, cross-platform,
security-certification or production-readiness claim.
