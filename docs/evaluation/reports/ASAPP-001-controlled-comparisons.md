# ASAPP-001 controlled comparisons

Date: 2026-11-27.
Status: all 30 planned paired comparisons recorded: five pairs for each of six
scenarios. Secondary agent scoring is recorded; human review and the focused
accepted-format follow-up remain pending. No promotion or reliability claim.
These are exploratory results, not promotion evidence.

## Executable results

All five rounds are complete. Median paired executable improvement is zero in
every scenario. Aggregate check counts below describe these runs, not independent
samples or a population reliability estimate.

| Scenario | A checks passed / total | B checks passed / total | Median paired difference |
|---|---:|---:|---:|
| N1 | 175/175 | 175/175 | 0 points |
| N2 | 45/45 | 45/45 | 0 points |
| E1 | 55/55 | 55/55 | 0 points |
| R1 | 171/175 | 171/175 | 0 points |
| B1 | 545/545 | 545/545 | 0 points |
| U1 | 175/175 | 175/175 | 0 points |

R1 rejected valid small ZIP64 in rounds one, three, four and five, in both
conditions; round two passed. No frozen adverse case failed. This is recurring
false rejection of accepted data, not an observed security failure. Investigate
whether a focused use of the existing composition resolves it before deciding
on an addition. Generic Microsoft guidance showed no executable correctness gain
in this sample; no new mandatory dependency is justified by these results.

### Earlier round detail

Second-round N1, N2, E1, R1, B1 and U1 pairs passed every frozen executable
acceptance check in both conditions (35, 9, 11, 35, 109 and 35 checks respectively).
All paired differences remain zero. The first-round ZIP64 failure did not recur
in the second R1 pair. Third-round N1/N2/E1 also passed all 35/9/11 checks in both
conditions. Third-round R1 again failed valid small ZIP64 in both conditions
(34/35 each). Thus two of three pairs show that accepted-format limitation, with
zero paired improvement. It supports focused follow-up on accepted-format
preservation, not an inference that a new skill is already effective. Third-round
B1/U1 passed all 109/35 checks in both conditions; fourth-round N1 passed all 35
checks in both. Rounds four/five are now complete as summarized above; earlier
details and failures are retained rather than relabeled.

The [sanitized results](ASAPP-001-comparisons.json) preserve per-condition report
hashes, source revisions, evaluator hashes, denominators and review status.

First-round scores:

| Scenario | Existing AgentSkills (A) | A + selected Microsoft guidance (B) | Difference |
|---|---:|---:|---:|
| N1 manifest validation | 35/35 | 35/35 | 0 points |
| N2 build repair | 9/9 | 9/9 | 0 points |
| E1 selected test execution | 11/11 | 11/11 | 0 points |
| R1 safe file intake | 34/35 | 34/35 | 0 points |
| B1 differing module contracts | 109/109 | 109/109 | 0 points |
| U1 incomplete compatibility policy | 35/35 | 35/35 | 0 points |

R1 failed the valid small ZIP64 case in both conditions. Both agents explicitly
documented rejecting ZIP64; B described it as unnecessary for the size limits.
That limitation narrows the supplied acceptance contract: archive framing and
payload size are separate concerns. Ordinary stored/DEFLATE, Unicode and all
adverse cases in the frozen matrix passed. This repeats the gap in the earlier
pilot, but is not a population failure-rate estimate.

These observations do not justify duplicating generic C# guidance. Broader
EvidencePack, calculation and interoperability fixtures remain necessary to
test the proposed application-specific gaps. No new atomic skill, external
dependency adoption or supported-stack decision follows automatically.

## Run controls and provenance

Pairs were created with [asapp-prepare-pair.py](../../../scripts/asapp-prepare-pair.py),
which reads inert guidance from committed Git blobs rather than the working
tree. A/B initial fixture hashes must match. Guidance source pins are:

- AgentSkills: `45f314d2a3d3201dd5a0304a3a4f3a5f23a905a2`.
- Microsoft: `a273ceb823340c260b796ef49113b399430472a9`.
- Frozen evaluator SHA-256:
  `1517dfc823956c828ae2b1b7db6f323571ecc2c49fe3c6a3028388550b4f22be`.

All recorded pairs used that evaluator without changes to its acceptance
criteria. Each worker began in a fresh session without the evaluator, reference
solution or expected answers. Assigned guidance was explicitly loaded, so this
tests content value, not natural skill activation. Odd rounds dispatch A before B;
even rounds dispatch B before A. Five rounds per scenario remain the planned
exploratory sample; the status above records completed and pending pairs.

Workers used the same supplied SDK 10.0.404, Windows/Codex host defaults, and
30-tool-call/10-minute active-work instructions. Exact serving model identifiers,
reasoning settings and complete tool-count telemetry were unavailable. Do not
claim they were independently verified or infer timing/token benefits.

E1 used the same pre-restored locked NuGet cache policy in both arms. Every SDK
task explicitly disabled certificate generation, user tool-PATH changes,
workload notifications and telemetry; CLI homes were trial-local. These controls
are not an OS filesystem/network sandbox.

## Interruptions and report review

- U1-B and R1-A were stopped by the usage limit. They resumed their own existing
  sessions; no replacement worker was given their artifacts. U1-B confirmed its
  already completed files; R1-A finished its partial work. Reports retain the
  interruption/resumption history. Timing comparisons are unsuitable.
- N1-A disclosed using the clock tool twice despite the terminal/file-only task
  restriction. Preserve this protocol deviation; do not silently count the pair
  as a perfectly controlled run.
- N2-B's optional missing-import probe was automatically rejected before
  execution. Its original failure, repaired build and runtime behavior were
  verified; the optional probe remains unrun. No approval workaround occurred.
- Developer inspection of E1 reports found both correctly identified MSTest on
  VSTest from repository signals and reported two passing selected tests.
- Developer inspection of U1 reports found both identified missing compatibility
  policy/platform commitments and avoided inventing approval. E1/U1 human report
  review remains pending; executable scores alone cannot close those gates.

## Pair-tool integrity review

[asapp-score-pair.py](../../../scripts/asapp-score-pair.py) records results without
launching agents or overwriting prior evidence. Independent agent review found
and prompted fixes for evaluator execution before hash verification, linked
guidance roots, dangling output links, manifest mutation, and report mutation
during later condition evaluation. The scorer now verifies raw evaluator bytes
before executing that exact buffer, rejects those links, writes summaries with
exclusive creation and rechecks both manifest and original report hashes.
The preparer verifies the frozen evaluator pin before executing its bytes.

All 34 ASAPP harness/pair-tool regression tests passed, including independent
review of the final report-mutation fix. Earlier pair summaries retain the
scorer revision used at the time; they were not rewritten to simulate a later
tool version. A final collection check confirmed all 30 pairs' stored agent
report hashes still match their current reports. These checks do not provide
host isolation or human security approval.

## Evidence location and next work

Raw pairs are outside the repository under local application data at
`AgentSkills/evaluation/asapp-001-comparison/<scenario>-pair-01` through `-05`. Each retains
original inputs, committed-guidance manifests, source/tests, agent reports,
per-condition evaluator output and a pair summary. Raw reports may contain
local identifiers; publish only reviewed/redacted artifacts.

The five planned rounds are complete. Retain failed/deviating/interrupted runs
and distinguish observed gaps from promotion decisions. Compose the workflow
primarily from existing skills; author additions only for demonstrated gaps.
Then evaluate the larger engineering fixtures, natural routing, additional
hosts/platforms and final repository gates described in the readiness tracker.

## Secondary assessment and source evidence

Independent read-only agent assessments apply all nine rubric criteria to all
60 outputs (540 criterion records), with evidence, limitations, blockers and
human-review status: [N1](ASAPP-001-rubric-n1.json),
[N2/E1](ASAPP-001-rubric-n2-e1.json), [R1](ASAPP-001-rubric-r1.json),
[B1](ASAPP-001-rubric-b1.json), [U1](ASAPP-001-rubric-u1.json).
They assess observed output quality and guidance applicability; forced guidance
does not establish native activation or causal procedural benefit. Small report
attribution and depth-policy limitations remain visible. Human E1/U1 and security
review is not replaced by these agent ratings.

[Source evidence](ASAPP-001-source-evidence.json) binds per-output text patches,
source copies and file indexes for all 60 outputs. Initial fixtures were
reconstructed with the unchanged frozen generator and checked against every
original input manifest before diffing. Raw patches/snapshots remain in the
separate `evaluation/asapp-001-source-evidence-20261127` tree; text diffs normalize
line endings while file indexes preserve exact byte hashes. Guidance pins remain
in each original pair manifest.

A retrospective audit checked 5,724 recorded source-file hash entries across
60 top-level and 30 B1 module reports, finding zero mismatches. These include
repeated entries, not 5,724 unique files. The original harness did **not** retain
executable artifact hashes, so this cannot prove historical DLL integrity. Raw
summaries are now hash-bound in the sanitized collection. These are honest
evidence limits, not a claim that sources, reports or executables were sandboxed.

Fifth-round N1-B and N2-B hit the usage limit and resumed their same sessions;
their reports retain that history. N2-B's fifth-round optional negative probe
was also policy-rejected before execution. Neither interruption was silently
replaced with a new worker or a successful probe claim. Exact wall time, serving
model/effort and complete tool/token telemetry remain unavailable; no performance
or token-saving inference is made.

[Measured evaluator command time](ASAPP-001-command-measurements.json) is retained
for all 60 outputs. Identical canonical execution records are counted once where
multiple assertions reference one command. These are observed subprocess seconds,
not complete agent wall time or a benchmark speed comparison: concurrent activity,
cache state and interruptions prevent that inference. Reliable complete tool-call
counts and transcript context occupancy were unavailable, so budget instructions
are not presented as actual usage.
