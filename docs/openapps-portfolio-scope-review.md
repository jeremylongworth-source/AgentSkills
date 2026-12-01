# Application scope and feasibility overview

This public summary preserves historical engineering evidence, not private product
planning or current product readiness. The application engineering composition is
experimental. The original research inputs and archive-backed fixtures are not
included in this repository; where unavailable, the historical trials cannot be
fully reproduced from this checkout alone.

## EvidencePack feasibility decision

Use the historical APP-001 v0.2 synthetic fixture contract as candidate requirements. Start with a synthetic directory bag and a locally reviewed BagIt comparator. Record its source revision, license, exact command, input and output hashes, exit status, and the applicable EP-G identifiers. Assess the ZIP transport separately so ZIP behavior cannot be mistaken for directory BagIt conformance.

| Test | Decision evidence |
|---|---|
| Verify a directory bag independently | An existing verifier accepts the intact fixture and rejects controlled payload and tag changes. Record base BagIt verification and APP-001 metadata/profile validation separately. |
| Show a missing requirement in an intact bag | A reviewer can distinguish byte integrity from an incomplete collection. Record what the plain folder and BagIt workflow already makes visible and what requires an added checklist or wrapper. |
| Review a rewritten manifest and an external digest pin | Explain what the verifier establishes about bytes in each case. Keep source identity and authority outside the claims. |
| Assess transport and recovery | Track accepted ZIP formats, bounded intake, safe failure, and interrupted publication as separate tests. Use the recorded ZIP64 false rejection as a compatibility regression to resolve before relying on the transport. |
| Compare the same collector and reviewer task | Record completion, errors, setup steps, recovery, and maintenance burden for the existing workflow and any thin wrapper. Use directional user sessions only if approved. |

Prefer an existing-tool recipe if it meets the hard requirements. Consider a thin wrapper if the task comparison isolates a recurring completeness or review problem the recipe cannot solve. Hold a custom build until the owner reviews the evidence, supported platform, and scope.

The existing AgentSkills comparisons support starting with the experimental composition. Generic Microsoft guidance showed zero median executable improvement across the six scenarios. The EvidencePack harness covers a separate synthetic store and provides evidence about recovery, byte integrity, and review binding. Keep the previous benchmark results as historical engineering evidence and prioritize new work according to reviewed application requirements.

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

### Calculation workbench evidence

The bounded calculation comparison executed pinned upstream function subsets and
matched the C# and rational oracle results for a reorder point (260 items) and an
energy conversion (2 MWh to 2,000 kWh). This is narrow executable evidence, not
full financial or operational parity. See [executed parity evidence](evaluation/reports/ASAPP-003-upstream-parity.md).

For future reviews, compare existing helpers against proposed workbenches with
exact conversions, unit normalization, reproducibility and explicit review
requirements. No product sequencing or release authorization is implied.
