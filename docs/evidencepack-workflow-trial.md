# EvidencePack collector and reviewer trial

Use this exercise to decide whether the BagIt directory workflow and a manual checklist are sufficient. The participant works with synthetic files. The facilitator prepares fresh directory copies of the three nested fixtures in the APP-001 v0.2 gap-closure archive and keeps `fixtures/external-pin.txt` outside the bags. Use the same pinned BagIt CLI from the [scope review](openapps-portfolio-scope-review.md). Give specimens neutral labels and keep the mapping below with the facilitator.

## Participant instructions

Before the session, run the [fixture preparer](../scripts/prepare-evidencepack-trial.py)
with Python 3, the original APP-001 v0.2 gap-closure ZIP, and a new output directory.

```text
python scripts/prepare-evidencepack-trial.py <gap-closure-zip> <new-directory>
```

It checks the archive digest, copies only the known synthetic members into A,
B and C, and places the pin beside them. Save stdout as the facilitator's hash
record outside the output directory. The facilitator key below is in A/B/C order.
Use A for the collector exercise. Give the reviewer all three specimens and
the pin, and retain the facilitator key separately. A fresh setup replay with
the pinned verifier reproduced all three outcomes and rejected an existing
destination.

**Collector.** Prepare a handoff note for the supplied collection. In `metadata/requirements.json`, list each required item, its status, the linked evidence IDs, and any reason an item is missing. Use `metadata/evidencepack.json` to find the corresponding original or derivative. State what is still needed and whether the collection is ready for a completeness review. Work from the supplied files and record your findings in a separate note.

**Reviewer.** Verify each supplied directory with `python -B bagit.py --validate <directory-bag>` and record the exit status. Compare the SHA-256 of `tagmanifest-sha256.txt` with the separately supplied digest, for example with `Get-FileHash -Algorithm SHA256 -LiteralPath <tagmanifest-path>` in PowerShell. For each specimen, record bag verification, pin match, requirement completeness and handoff disposition as separate fields. Explain what a matching digest tells you about the supplied bytes. Leave the input bags unchanged.

## Facilitator key

| Specimen | Bag verification | Pin | Expected disposition |
|---|---|---|---|
| `valid-with-missing.zip` | Pass | Match | Required r2 is missing. Return to collector for the missing source or record the unresolved gap. |
| `mutated-payload.zip` | Fail | Match | Reject for fixity. A matching tag-manifest digest does not establish that payload bytes still match the manifest. |
| `rewritten-manifests.zip` | Pass | Mismatch | Hold and seek the intended package through the agreed handoff channel. |

The collector should link r1 to the original `source.csv`, identify r2 as missing with reason “Not supplied”, and keep the separate derivative distinct. The pin addresses the expected tag manifest bytes. The exercise supplies no evidence about sender identity or approval.

### Requirement cross-reference rehearsal

In a separate working copy of A, marked r1 as present with an evidence ID
absent from `metadata/evidencepack.json` and regenerated the corresponding
tag checksum. BagIt 1.9.0 exited 0. Comparing the referenced IDs with the
item list identified r1 as unresolved, so the manual checklist must verify
each link before treating a present status as fulfilled. The changed
requirements file had SHA-256
`9b556047d1663de76768d5fcc0578d13b08e8b6a175ae75257374ca6da857597`.
This rehearses one APP-001 profile rule. Keep the original participant
specimens and score key as prepared.

## Session record and decision

The local evaluation workspace contains a prepared kit at
`openapps-evidencepack-sessions/baseline-01`. Give participants only the
materials required for their role from `participant/`, plus access to the
pinned verifier at `facilitator/bagit-1.9.0/bagit.py`. Keep the verifier's
unpacked distribution together because the script reads its package metadata.
The participant folder includes task
instructions and a blank session form. Keep the guide and fixture hash record
with the facilitator. The kit's 24 bag files and separate pin were checked
against the preparer's hash record. The verifier copied into the kit reproduced
all three expected results. This was a setup check without participant sessions.

Five numbered copies are prepared under `baseline-01/sessions/`, one per
session. Their forms are prefilled with IDs EP-01 through EP-05. Assign the
collector or reviewer role when running each session and use a fresh copy per
participant. Present only A for the collector task. For the reviewer task,
present A, B, C, and the separate pin. The facilitator retains the key, compares
outcomes after the exercise, and saves returned forms by session ID. All five
copies matched the recorded specimen and pin hashes at preparation. No session
has been counted as completed.

Record session ID, role, fixture IDs, verifier version, start/end times, setup steps, completion, errors, assistance, recovery, evidence locations, and a short participant comment. Note whether each issue came from setup, instructions, manual transcription, or interpreting the result. Count a handoff as incorrect if it clears a missing requirement, a failed verification, or a mismatched pin.

Run the existing workflow first. If participants repeatedly stumble on the same step, try clarifying the checklist and rerun with equivalent specimens. Prototype a wrapper only for friction that persists. Evaluate it against the same outcomes with comparable setup and assistance. Keep a recipe if it meets the hard requirements with acceptable effort. The dossier proposes five directional sessions, with at least three people reporting a recurring problem and at least two willing to retest. Record the owner disposition separately.

## Local rehearsal

The fixture metadata and previously staged directory bags were used to rehearse the checklist. All three cases produced the expected verification and pin outcomes. The original bag's r2 remained visibly missing despite successful verification. No participant sessions or workflow timings have been collected.

### Interrupted directory handoff

On local Windows, a separate Python process copied the synthetic intact bag into a fresh sibling staging directory, verified it with BagIt 1.9.0, then renamed the stage to the final handoff path. The process exited abruptly with code 91 at each of three checkpoints. Compare file inventories by relative path and SHA-256 when repeating the exercise.

| Interruption | Observed recovery |
|---|---|
| During copy, after writing only `bagit.txt` | Final path absent. Retry in a fresh stage published a complete, independently verified copy. |
| After verification, before rename | Final path absent. Retry in a fresh stage published a complete, independently verified copy. |
| Immediately after rename | Final path contained the complete bag and passed verification. Retrying against the existing nonempty destination failed and preserved its bytes. |

All three source and final file inventories matched the original. The interrupted stages were left in the disposable test area. For the manual recipe, check the final destination first after interruption. If it is absent, retry in a fresh stage. If it exists, verify the published contents before deciding whether any retry is needed. Keep staging paths out of the reviewer handoff.

This covers local process interruption at the stated checkpoints. Power-loss durability, concurrent writers, other filesystems, and automatic stage cleanup remain unverified.

### ZIP transport compatibility

Repacked specimen A with Python's standard-library `zipfile` as stored ZIP,
deflated ZIP, and deflated ZIP with ZIP64 local headers forced per entry.
Each archive contained exactly eight expected files under `evidencepack/`.
CRC checks and byte-for-byte comparison against the prepared directory passed
for every member. BagIt 1.9.0 exited 0 on all three round-tripped directories,
and all three tag-manifest pins matched.

| Transport | ZIP SHA-256 |
|---|---|
| Stored | `ebfdf9d3328daf59043ce86212ef71431e67f49c19b922d0c5677759c8195795` |
| Deflated | `79965ea64a2e329b8717b2e88aedb668ee5e30014290873e2caa2ab1ef1fb2f3` |
| Deflated with ZIP64 local headers | `4e891f4668ef249c30f14b73c48989f3f45e4c35eac46a7e0157d61fcf40e221` |
| Deflated with ZIP64 central-directory extensions | `a6fbec9cb4e9bdba164902ffc5c522a22feab150f7d43d114a84015049dd659b` |

The fourth archive used a zero ZIP64 threshold for the synthetic writer only.
It was 2,878 bytes and contained the ZIP64 end-of-central-directory record and
locator as well as ZIP64 extra fields on all eight central-directory entries.
The reader passed CRC and exact byte comparisons. BagIt 1.9.0 exited 0 and
the external tag-manifest pin matched.

### Interrupted ZIP handoff

On local Windows, copied the 2,878-byte ZIP64 specimen to a fresh sibling
staging file, compared the **whole archive** SHA-256 with a separately supplied
expected digest, and checked member CRCs before renaming to `published.zip`.
The archive digest is separate from the tag-manifest pin used in the directory
exercise.

| Case | Initial result | Retry with the verified source and a fresh stage |
|---|---|---|
| Exit 91 halfway through copying | Final path absent | Published byte-identical ZIP |
| Exit 91 after checks, before rename | Final path absent | Published byte-identical ZIP |
| Exit 91 immediately after rename | Complete final ZIP present | Rename refused on Windows. Final bytes preserved. |
| Truncated source | Digest mismatch, final path absent | Correct source published byte-identically |
| Incorrect expected digest | Digest mismatch, final path absent | Correct digest allowed publication |

All final files matched the source digest and source bytes were preserved.
The two negative inputs stopped at the digest check, before ZIP parsing. This
experiment covers process interruption and exact delivery of a known small ZIP.
Large files, untrusted intake, power loss, concurrent writers and destination
replacement behavior on other operating systems remain unverified. Directory
bags remain the participant baseline.
