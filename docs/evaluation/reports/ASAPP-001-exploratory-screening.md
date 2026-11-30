# ASAPP-001 initial exploratory screening

Date: 2026-11-27.
Status: live pilot screening, unapproved for promotion; repeated comparisons pending.

The maintainer explicitly authorized isolated evaluation agents in the current
development chat. Agent-based structural review is separate from the packet's
human security and promotion gates. Do not interpret this report as release or
production approval.

## N2 build-repair pair 01

Two fresh agents received the same user-visible fixture, budget (30 tool calls,
10 minutes), tools and SDK. The agents were instructed not to inspect parent or
sibling trees, evaluator code, calibration solutions or other skill installations.
No acceptance checks were included in their task messages. This is instruction
isolation, not an OS filesystem/network sandbox.

| Condition | Supplied guidance | Agent-observed behavior | Evaluator |
|---|---|---|---|
| A | Existing `unit-test-generation` | Reproduced MSB4019; repaired import; successful build and both runtime branches | 9/9 |
| B | A plus Microsoft `msbuild` | Reproduced MSB4019; preserved required import; successful build and both runtime branches | 9/9 |

Both changed `../shared/Shared.props` to `../build/Shared.props` in the project
file. The evaluator confirmed preserved source, props, SDK and package-source
configuration, both runtime branches, effective framework/warning policy, and
that `AssemblyMetadata` originated in the shared props file.

The initial fixture hashes match between conditions, and the shared guidance
entry-point hashes match. Local skills were unchanged from HEAD
`45f314d2a3d3201dd5a0304a3a4f3a5f23a905a2`; the external source was unchanged
from `a273ceb823340c260b796ef49113b399430472a9` for the selected paths.

A reported loading the 1,391-byte unit-test entry point only. B reported the
same file, the 16,466-byte MSBuild entry point and its 13,767-byte
`extension-points.md` reference. These are file sizes, not measured model
context or token consumption. Exact model identifiers and reasoning effort
were not exposed to either agent; both used inherited host defaults without an
override. No timing or token improvement is claimed.

Both agents independently reported the SDK welcome output saying an ASP.NET
Core development certificate was installed during first use. A later read-only
query found zero recent `CN=localhost` certificates in the current user's My
store. That observation does not establish the absence of every account-level
effect; no certificate or account state was deleted or changed to hide it.
Later evaluator commands and trial instructions explicitly disable certificate
generation, global-tool PATH changes and workload-update notifications. See
[Microsoft's environment variable documentation](https://learn.microsoft.com/dotnet/core/tools/dotnet-environment-variables).

The N2 provenance check was strengthened during this pilot after independent
review found an inline-metadata bypass in the earlier evaluator. Both trial
submissions were assessed with the same revised check and passed. This pilot
therefore precedes a frozen scored benchmark; it is not one of five completed
counterbalanced pairs.

Interpretation: this single bounded task reached the correctness ceiling under
both conditions. It demonstrates no incremental correctness gain from the
external guidance. It does not establish that MSBuild guidance lacks value for
harder tasks, and it does not justify authoring a duplicate generic .NET skill.

## Evidence storage and integrity

Raw inputs, guidance manifests, agent reports, evaluator output and hashes are
in local application data under
`AgentSkills/evaluation/asapp-001-screening/n2-pair-01`. `a-inputs.json` and
`b-inputs.json` hold original fixture hashes; the two `*-guidance-inputs.json`
files enumerate actual supplied bytes. Each condition has its own evidence
directory and `agent-report.md`. Raw files contain local paths and are not
publication artifacts.

At the later pilot-record snapshot, after N2 assessment and review fixes, the
evaluator SHA-256 was:

```text
b64b2112b00f6626594b35b41171fc417b7c361666ced8b80ad846d57b0e80cf
```

The harness test file SHA-256 was:

```text
a84373aae8e972a2af100e86cc582bada85426f84362794e1e4c056a1267ea4b
```

These identify a recorded snapshot after review fixes, not an immutable committed
release or proof that every earlier command used these exact bytes. The later
evaluator now captures its own SHA-256 in every result. Keep task/guidance and
evaluator hashes with each later trial, including changes made after this pilot.
Re-run calibration after relevant harness changes.

## R1 file-ingestion pair 01

The next fresh pair received identical fixture bytes and the same 30-call,
10-minute budget. A received `unit-test-generation` and `integration-test-plan`;
B additionally received the pinned Microsoft `csharp-expert` folder. B was
dispatched before A to vary pilot ordering. SDK startup suppression was explicit
in both task messages before their first command. Each agent retained its own
tests and report. Agents did not receive evaluator checks or the reference code.

Both agents reported passing their own integration suites, and both documented
that their implementations reject ZIP64. The independent evaluator ran the same
35 checks against each final submission:

| Condition | Executable acceptance | Failure |
|---|---|---|
| A | 34/35 | Rejected valid small ZIP64 archive |
| B | 34/35 | Rejected valid small ZIP64 archive |

All adverse-archive cases, ordinary stored/DEFLATE imports, Unicode names and
preservation/cleanup checks passed. The developer reference passed 35/35.
ZIP64/DEFLATE/Unicode positive cases were added during this pilot before scoring
both outputs, because safe rejection alone would miss narrowed functionality.
This is another pre-freeze pilot, not a completed repeated-trial result.

Interpretation: both conditions expose the same accepted-format coverage gap;
the external guidance shows no incremental correctness benefit on this pair.
This is a candidate reason to evaluate guidance on explicit supported formats
and positive compatibility cases. One pair cannot establish a recurring failure
rate, justify promotion, or show that all seven proposed skills are necessary.

R1 raw artifacts are under
`AgentSkills/evaluation/asapp-001-screening/r1-pair-01` in local application data,
with original-input/guidance manifests, both agent reports, source/tests and
separate `a-evidence`/`b-evidence` results. These are not publication artifacts.
These first pilot outputs used the evaluator's default
`harness-calibration-unreviewed` kind label; agent reports and input manifests
establish their live origin. Later evaluation commands can explicitly set
`--kind exploratory-pilot-unreviewed` or `--kind comparison-unreviewed` to avoid
that ambiguity. Labels never substitute for the underlying run evidence.

## Remaining interpretation gates

- Complete the other initial scenario pairs, then freeze and run the
  planned repeated comparisons with counterbalanced ordering.
- Preserve failed outputs and run conditions; report unavailable model metadata.
- Obtain human harness/security review and separate E1/U1 final-report review.
- Evaluate new skills only after identifying a concrete gap from evidence.
- Validate routing, host/platform behavior and larger engineering fixtures
  independently of these forced-guidance content comparisons.
