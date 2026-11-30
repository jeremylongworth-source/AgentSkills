# ASAPP-005 accepted-format composition follow-up

Designed: 2026-11-28. Status: experiment design; trials pending, human review
required. This investigates a demonstrated limitation without authoring a new
atomic skill or changing the frozen acceptance checks.

## Question and conditions

ASAPP-001 R1 rejected a valid small ZIP64 archive in four of five pairs, in both
conditions. All frozen adverse cases passed. Does a more complete selection of
existing application-engineering workflows preserve accepted behavior better
than the original minimal selection?

| Arm | Guidance from AgentSkills commit `45f314d2a3d3201dd5a0304a3a4f3a5f23a905a2` |
|---|---|
| A | unit-test-generation, integration-test-plan |
| F (directory/score key `b`) | A plus api-contract-design and regression-check |

No Microsoft guidance or proposed skill is supplied. Both additional workflows
already belong to the experimental composition. This is a composition test,
not C/D authoring evidence or a repeat of the Microsoft comparison.

## Frozen protocol

Use the original R1 fixture, README and prompt unchanged. Evaluator SHA-256:
`1517dfc823956c828ae2b1b7db6f323571ecc2c49fe3c6a3028388550b4f22be`.
Keep evaluator cases and prior solutions outside worker folders; do not name
the failing case or append expected checks to worker prompts. The current
development chat cannot serve as a blind worker.

Run five fresh matched pairs. Odd replicas dispatch A then F; even replicas
dispatch F then A. Each gets 30 tool calls/600 active seconds, the same reviewed
SDK 10.0.404, empty package sources and terminal/file tools. Preserve known host,
model/effort and telemetry limitations; record interruptions without replacing
partial sessions. Source inputs must match; guidance inventory differs only by
the two named existing skills. Keep source/report hashes and all failed trials.

Primary reporting remains all 35 original executable checks per arm, paired
differences, and named failures. Record accepted-format success separately from
adverse-case safety; neither substitutes for the other. Review compatibility
limitations, context loading and unnecessary process in the nine-criterion rubric.
Forced guidance does not establish native activation.

## Decision limits

One repaired check can add only about 2.86 percentage points, below ASAPP-001's
keep threshold. Do not quietly reweight the metric or claim promotion from
that change alone. The experiment can support compose/defer and identify whether
existing guidance resolves the observed limitation. Any remaining gap needs a
separate, evidence-backed authoring decision and fresh validation; no fixed
number of application skills is required. A security or approval regression
blocks promotion regardless of averages. Human harness/security and promotion
authority remain separate; no production intake or release is authorized.
