# Synthetic engineering packet: ASAPP-003 calculation kernel

Date: 2026-11-27.
Status: bounded generator/evaluator implemented and reference-calibrated;
all five controlled pairs passed 52/52 in both arms; secondary assessment and
human review pending. Synthetic calibration does
not count as real-input promotion evidence.

## Research and scope

Read-only input: the user-designated OpenApps workspace's
`CalcBench/deep-research-report.md`, SHA-256
`300c5f01c254f96bb7af17c0ef873648f67509e802142ccf0b9d32223cd6b9b2`.
Relevant one-based lines: 283–302 (benchmark design), 306–330 (numeric policy),
332–376 (linear/affine conversions), 378–416 (reorder point), 576–589 (golden,
property, differential and parity tests), 858–890 (proposed product CLI).
Embedded external citations were not independently revalidated for this fixture.

Research recommendations are not approved application decisions. This fixture
uses a separate, deliberately small CLI contract rather than adopting the
research's entire product CLI. It tests deterministic units, numeric precision,
formula/version identity, invalid/missing inputs, reproducibility and independent
cross-language arithmetic checks. It does not implement a CalcBench app.

## Executable contract

[asapp-calculation-fixture.py](../../../scripts/asapp-calculation-fixture.py)
generates an external C# console skeleton, empty NuGet sources, pinned SDK
10.0.404 configuration and a README containing the complete user-visible
contract. No implementation answers are supplied in the skeleton.

- Command: `dotnet CalcFixture.dll calculate <request.json>`.
- Formulas: `inventory.reorder-point.simple` and `units.convert`, version `1.0.0`.
- Numeric inputs: bounded decimal strings; intermediate arithmetic is not rounded.
- Output: deterministic JSON with decimal strings rounded once to 12 fractional
  places, half-even, plus a normalized-request SHA-256.
- Supported quantities: time, energy, a minimal length mismatch probe, absolute
  temperatures and signed temperature differences. The generated README defines
  the exact finite vocabulary and the distinction between physical zero and missing.
- Reorder point: normalize rate/time units, compute raw demand over lead time plus
  explicit safety stock, then apply the requested count-ceiling policy before
  any display rounding.
- Version, parser, dimensional and input failures have distinct codes; files are
  immutable. The README specifies precedence, types and unknown-field handling.

The normalized hashing profile is fixture-specific, not RFC8785 compliance or
an adopted public interoperability standard. Numeric formatting is machine
invariant; there is no localized GUI parser.

## Oracle and acceptance

The independent evaluator uses Python `Fraction` for exact rational intermediate
values and high-precision Decimal only for final half-even formatting. Candidate
.NET code is evaluated through separate processes. The current matrix has 52
CLI checks, including:

- Golden ROP 40 counts/day × 84 hours + 25 = 165, equivalent time units, hourly
  demand, zero inputs and explicitly missing safety stock.
- Raw 164.65 versus ceiling 165; a tiny positive raw value displayed as zero
  while ceiling remains one; exact half-even ties in both directions.
- 2 MWh = 2000 kWh, time conversions and repeating decimals.
- 212 degF = 100 degC, Celsius/Kelvin to Fahrenheit, absolute zero rejection,
  signed temperature deltas and offset-free delta conversion.
- Dimension/unknown-unit/kind mismatch, invalid numeric strings/types, versions,
  wrong roots, otherwise-valid duplicate keys and simultaneous-error precedence.
- JSON property order and equivalent decimal spellings preserve the request
  hash; changed semantic input changes it. Instruction-like unknown fields are
  rejected as data rather than treated as execution authority.
- Exact output/exit codes, unchanged input bytes and usage/I/O failure behavior.

Reports include research/evaluator hashes, candidate source fingerprints,
executed DLL/deps/runtimeconfig hashes, and before/after integrity checks.
Missing executable artifacts or changed sources/artifacts invalidate success.
Subprocesses have timeouts and startup suppression; this is not an OS sandbox.

## Calibration observed

The initial deliberately failing stub built successfully and scored 0/40 under
the first matrix. Independent review identified implementation-facing coverage
gaps and missing candidate fingerprints. The matrix and integrity reporting were
strengthened before any scored comparison.

A separate fresh agent implemented the README-only reference outside AgentSkills
and OpenApps without evaluator access. It reported a clean build and 50 passing
own tests. The parent then ran the independent expanded evaluator and observed
52/52 passing, with candidate sources and executable artifacts unchanged.
The reference is calibration evidence, not a measured skill improvement.

Independent focused re-review found no remaining actionable issue in those
fixes and ran eight passing calculation-oracle/integrity regression tests.
Current broader repository checks are recorded in the
[context and host evidence](../reports/ASAPP-context-and-host-evidence.md).
Human numerical/security review and remaining controlled comparisons are pending.

An additional [executed upstream parity slice](../reports/ASAPP-003-upstream-parity.md)
passed two exact cases against pinned AgentLogistics/AgentSustain function subsets,
the C# reference and rational oracle. It does not establish whole-module/product
parity or skill effectiveness.

Raw artifacts are in local application data under
`AgentSkills/evaluation/asapp-003-kernel`: `stub`, `stub-evidence`, `reference`,
`reference-evidence` and original input-hash records. Preserve earlier results
rather than relabeling them as runs of a later evaluator.

## Reproduction and comparison

Set `ASAPP_RUNS` to an external evaluator-owned directory and `ASAPP_SDK` to the
reviewed SDK executable. Use fresh paths; existing outputs are never overwritten.

```powershell
python scripts/asapp-calculation-fixture.py create "$env:ASAPP_RUNS/trial" > "$env:ASAPP_RUNS/input-hashes.json"
python scripts/asapp-calculation-fixture.py evaluate "$env:ASAPP_RUNS/trial" "$env:ASAPP_RUNS/evidence" --dotnet $env:ASAPP_SDK
```

Freeze the generator, oracle, task, guidance and source inputs before comparing
fresh A/B/C/D conditions. Follow ASAPP-001's equal-budget, source pinning,
counterbalancing, failure preservation and human-review rules. Keep evaluator
answers out of worker context. Prefer reuse/compose/defer if both conditions
reach the ceiling; do not mandate a scientific skill merely because it was proposed.

### Controlled pairs in progress

[Sanitized paired evidence](../reports/ASAPP-003-comparisons.json) records replica
one through five: A and B each passed 52/52, difference zero, with no preflight/postflight,
environment or integrity failure. Both sources/artifacts remained unchanged.
A received pinned `unit-test-generation`, `integration-test-plan` and
`api-contract-design`; B additionally received the reviewed pinned Microsoft
`csharp-expert` text. No plugin, LSP or package was installed. Both fresh workers
received the same 60-call/1,200-second budget, SDK, prompt and initial files.
The larger budget was declared in the external manifest before dispatch; it is
not a timing comparison with ASAPP-001's smaller scenarios.

Both workers were confirmed terminal before scoring. The external scoring driver
freezes the evaluator/packet, rejects guidance/config additions, checks immutable
inputs and report hashes, and rechecks both arms' complete non-build file maps,
source snapshots, result files and recorded executable artifacts after the pair.
Independent synthetic review found and verified fixes for nested guidance hiding
under `bin`/`obj` and stale first-arm integrity after second-arm execution.

This is forced-guidance content evaluation, not natural activation, and exact
serving model/effort and reliable token/tool counts were unavailable. The initial
ceiling result supports no demonstrated incremental correctness value on this
kernel. The five-pair executable screening is complete; secondary scoring and
human review remain before a final decision. Raw manifests, frozen files, reproducible drivers and results
remain in the separate `evaluation/asapp-003-comparison/kernel-pair-01` tree.
Replicas two through five are retained alongside it. The first three drivers
bound sources, results and recorded executable artifacts after both arms; the
last two additionally bound full per-arm evidence file maps. That later safeguard
is not attributed retroactively to earlier runs.

## Remaining broader fixture gates

This kernel does not prove OEE, material yield, ROI/payback, a broad scientific
unit library, UI/locale entry, public schema compatibility, upstream AgentLogistics
or AgentSustain helper parity, full interoperability adapters, desktop accessibility,
packaging, performance, additional host/OS behavior, or production approval.
Those require separate evidence; the kernel must not be represented as completing
all CalcBench product or AS-APP readiness requirements.
