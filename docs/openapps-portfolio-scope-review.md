# OpenApps portfolio scope review

The consolidation dossier proposes one immediate feasibility pilot, three sequenced candidates, four conditional candidates, three internal capabilities, and one inactive standalone project. Use these tiers to organize planning. The dossier's owner dispositions remain pending, including the formal removal of ShiftBridge from the active roadmap.

| Owner register | Proposed disposition | Capability to preserve |
|---|---|---|
| PORT-001 / PORT-002 | Test EvidencePack (APP-001) first. Sequence CalcBench (003), DataBridge (006), then ReportForge (010) behind individual decisions. | Exact calculations and provenance, tabular intake and lineage, evidence-linked HTML reports. |
| PORT-017 | Hold FieldForms (002), IssueTrack (008), TraceLite (007), and ProcedureKit (009) as conditional. | Offline capture, issue and action lifecycle, lot genealogy, and controlled instructions. Reuse existing tools where they meet the documented requirements. |
| PORT-006 / PORT-007 | Plan ReviewGate (005), SkillComposer (011), and SolutionBuilder (012) as internal capabilities. | Review subject and staleness checks, composition locks, and integration verification. Each product remains independently usable. |
| PORT-005 | Take ShiftBridge (004) off the active standalone roadmap, subject to owner disposition. | Retain exact receipt acknowledgment, owner transfer, immutable snapshots, missed handovers, and carry-forward rules. Reopen if a distinct handover need survives an existing-workflow comparison. |

The local inventory contains all 12 reports and gap-closure archives. The archive hashes match the consolidation dossier. The reference replay total reported by that dossier is 799 checks. The local folders have no Git metadata. Keep stable APP IDs and use the archived owner register for formal scope decisions.

## EvidencePack feasibility decision

Use APP-001's v0.2 gap register and profile as candidate requirements. Start with a synthetic directory bag and a locally reviewed BagIt comparator. Record its source revision, license, exact command, input and output hashes, exit status, and the applicable EP-G identifiers. Assess the ZIP transport separately so ZIP behavior cannot be mistaken for directory BagIt conformance.

| Test | Decision evidence |
|---|---|
| Verify a directory bag independently | An existing verifier accepts the intact fixture and rejects controlled payload and tag changes. Record base BagIt verification and APP-001 metadata/profile validation separately. |
| Show a missing requirement in an intact bag | A reviewer can distinguish byte integrity from an incomplete collection. Record what the plain folder and BagIt workflow already makes visible and what requires an added checklist or wrapper. |
| Review a rewritten manifest and an external digest pin | Explain what the verifier establishes about bytes in each case. Keep source identity and authority outside the claims. |
| Assess transport and recovery | Track accepted ZIP formats, bounded intake, safe failure, and interrupted publication as separate tests. Use the recorded ZIP64 false rejection as a compatibility regression to resolve before relying on the transport. |
| Compare the same collector and reviewer task | Record completion, errors, setup steps, recovery, and maintenance burden for the existing workflow and any thin wrapper. Use the dossier's proposed directional user sessions if approved. |

Prefer an existing-tool recipe if it meets the hard requirements. Consider a thin wrapper if the task comparison isolates a recurring completeness or review problem the recipe cannot solve. Hold a custom build until the owner reviews the evidence, supported platform, and scope.

The existing AgentSkills comparisons support starting with the experimental composition. Generic Microsoft guidance showed zero median executable improvement across the six scenarios. The EvidencePack harness covers a separate synthetic store and provides evidence about recovery, byte integrity, and review binding. Keep the previous benchmark results as historical engineering evidence and prioritize new work according to the portfolio decisions.

## Local feasibility result

The [collector and reviewer trial](evidencepack-workflow-trial.md) provides participant instructions, a facilitator key, and a session record for comparing the baseline workflow with any later wrapper.

Ran the Library of Congress BagIt CLI v1.9.0 directly from its checksum-verified source distribution in a temporary directory. The distribution SHA-256 was `9455006c2d1df88be95ec1fccabc5ea623389589ea4c85b3d85bd256f29d7656`. This was an isolated evaluation without package installation or dependency adoption. The command for each case was `python -B bagit.py --validate <directory-bag>`. [Release provenance](https://pypi.org/project/bagit/1.9.0/)

| Directory specimen | Exit | Observation |
|---|---:|---|
| Intact bag with a missing requirement | 0 | BagIt verified the bytes. The requirement file separately records required item r2 as missing. |
| Changed payload with original manifests | 1 | Payload checksum mismatch. |
| Changed requirements tag with original tag manifest | 1 | Metadata checksum mismatch. |
| Changed payload with rewritten manifests | 0 | The rewritten bag is internally consistent. Its tag manifest digest differs from the fixture's external pin, which matched the intact bag. |

## Decision for owner review

Recommend **keep the BagIt-plus-checklist recipe for the feasibility trial and hold a wrapper or standalone build**. Directory fixity, small trusted ZIP and ZIP64 transfers, and Windows process interruption checks support running the recipe. Untrusted intake and production transport remain open. The prepared kit contains a blank session form, so there is currently no participant evidence of recurring checklist friction. [Technical runs and trial instructions](evidencepack-workflow-trial.md)

| Decision | Evidence for recording a disposition |
|---|---|
| Keep the recipe | Collector and reviewer sessions show the workflow meets the required handoff outcomes with acceptable effort. |
| Prototype a thin wrapper | A recurring issue persists after clarifying the checklist, and the proposed wrapper addresses that specific step. Test it against the same outcomes. |
| Hold | Participant evidence is missing, the need is intermittent, or required outcomes cannot be demonstrated. |

PORT-001 and PORT-005 through PORT-007 remain proposed portfolio dispositions.
PORT-002 remains the suggested sequence. The next feasibility stage and any
production work require their respective owner decisions. Record the selected
disposition, rationale, owner, date and dossier version in the owner register.

### Evidence available for the CalcBench review

APP-003's gap-closure packet records two translated reorder-point cases and an
arithmetic energy-conversion check. The separate AgentSkills parity run executed
pinned upstream function subsets and matched the C# and rational oracle results
for one reorder point (260) and one energy conversion (2 MWh to 2,000 kWh).
The reorder-point source uses the same AgentLogistics revision as the APP-003
packet. The AgentSustain execution covers its conversion helper at a different
revision from the packet's finance sources. Finance parity remains open.
[Executed parity evidence](evaluation/reports/ASAPP-003-upstream-parity.md)

For the next approved feasibility stage, compare the existing helpers plus a
provenance record against the proposed workbench on exact conversions and
reorder point. Include the packet's weekly-demand case: normalized demand over
lead time must be exactly 200 before safety stock and rounding. Record unsupported
inputs and native review requirements. Evidence for the narrow core can support
a reuse decision without extending into finance, OEE, or yield. This inventory
prepares the review. The owner disposition on sequencing is still pending.
