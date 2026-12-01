# ASAPP-003 bounded upstream parity

Date: 2026-11-27. Status: two executed function-parity cases passed; human review
and controlled skill comparisons remain pending.

[Sanitized evidence](ASAPP-003-parity.json) records exact input/output, commands,
source pins/hashes, interpreter and SDK identity, dirty-state fingerprints,
candidate artifact hashes and before/after integrity checks. Full raw results and
the reproducible frozen adapter are retained separately under
`evaluation/asapp-003-parity-01`. No upstream repository was modified.

| Case | Executed upstream arithmetic | C# and independent rational oracle |
|---|---|---|
| AgentLogistics `crp-correct-invocation` | Lead 8 days; demand 25/day × 8 = 200; plus safety 60 gives raw/ceil ROP 260 | Both returned raw/threshold `260`, unit `count` |
| AgentSustain energy conversion | `convert('2','MWh','kWh')` returned value 2000, unit kWh, factor 1000 | Both returned value `2000`, unit `kWh` |

Logistics inputs labeled `cases` and safety-stock `cases` map one-to-one to the
fixture's generic count dimension. No pack conversion is inferred. Its
`ceil_whole_unit` policy maps explicitly to fixture `ceil`; day remains day.
Only selected exact integer results were compared, not the upstream float
tolerance or whole response envelopes.

The adapter executed source-reviewed AST subsets from exact pinned Git blobs:
Logistics time constants and `lead_time_in_demand_units`, `assert_close`, and
`validate_numeric_case`; Sustain unit constants and `number`/`convert`.
Wrapping Logistics' assertion function captured its **calculated actuals** and
delegated to the original checks. This is executable subset parity, not merely
reading expected fixture JSON. It is also not a full-module import, CLI or whole
upstream test-suite run.

Pins are AgentLogistics `509e6cf0429c5a2c2ae74a4043fea4e90d2386ee` and
AgentSustain `f73962b0b2ab50d7359671718c9aac592d224fc6`. Selected worktree files
matched those blobs. The C# reference DLL was executed without rebuilding;
candidate sources/artifacts, frozen upstream files, driver, SDK, inputs and
upstream dirty-state fingerprints remained unchanged. Actual SDK version was
10.0.404, interpreter Python 3.14.3. No network or global configuration changes
were part of this execution; process suppression is not an OS sandbox.

## Breadth disposition

The connected CalcBench research also proposes OEE component and material-yield
calculations. It does not finalize the machine representation for incomplete
OEE factors, time-boundary vocabulary, or by-product/rework accounting. Those
product policies remain unresolved; the kernel and this parity slice do not
claim to implement them. A later bounded fixture can declare its own explicit
synthetic policies before authoring known-answer cases, without adopting them
for CalcBench. No finance, broad unit library, weekly/pack conversion, operational
inventory decisions or full product capability is inferred from these two cases.

This adds provenance-backed cross-language arithmetic evidence for the current
kernel. It does not establish that any skill improves numerical work. The next
required experiment is a fresh frozen comparison on the kernel under the declared
skill protocol, with larger scientific scope remaining separately dispositioned.
