# OpenApps development roadmap

Development handoff, 2026-11-28. The first local cycle is verified through M5. The completed research reports and gap-closure packages remain implementation references.

## Start here for the next agent

### Product names

The [Rename Four Applications thread](https://chatgpt.com/g/g-p-6a9e86f272008191a4d5f3225992c663/c/6b0b575b-cee0-83ea-8e14-17ee2e5b1c52)
records these names. The first branding pass covers Windows titles and
product metadata, plus README headings. Repository paths, executable
filenames, CLI commands, and file contracts retain their existing names.

| Product | Existing repository |
|---|---|
| PMGate Dossier | EvidencePack |
| PMGate Quantix | CalcBench |
| PMGate Flux | DataBridge |
| PMGate Narrate | ReportForge |

### Public source repositories

On 2026-11-30, the owner approved publishing the current application
snapshots under MIT. The public repositories start from the committed
makeover sources. Each public copy has its own Git history, license,
and README for a fresh checkout. The private repositories retain their
existing remotes. Local research reports and fixture ZIPs stayed local.

| Product | Public repository | Verified public main | Local public checkout |
|---|---|---|---|
| Dossier | [Dossier](https://github.com/jeremylongworth-source/Dossier) | `0f06273` | `D:/OpenApps/Dossier` |
| Quantix | [Quantix](https://github.com/jeremylongworth-source/Quantix) | `318a780` | `D:/OpenApps/Quantix` |
| Flux | [Flux](https://github.com/jeremylongworth-source/Flux) | `eb3d54c` | `D:/OpenApps/Flux` |
| Narrate | [Narrate](https://github.com/jeremylongworth-source/Narrate) | `e7b7cab` | `D:/OpenApps/Narrate` |

All four public checkouts built in Release and passed their archive-free
tests. Quantix skipped one archive-only test. The Flux-to-Quantix sample
replayed at 17 items.

### Windows x64 review kit from the public checkouts

The push-ready review kit is at
`D:/OpenApps/WindowsReview/2026-11-30-push-ready-x64`. Each app
ZIP includes its .NET Desktop Runtime, app license, runtime notices,
start instructions, examples, and source commit. Python 3.11 or later
is required. Dossier also uses a separately supplied BagIt verifier.

From the AgentSkills root in PowerShell 7, set
`EVIDENCEPACK_BAGIT_SCRIPT` to the full path of the local verifier and run
the builder with a new output directory.

```powershell
./scripts/build-openapps-review.ps1 -PublicSources -BundleDesktopRuntime -Verify -OutputDirectory D:/OpenApps/WindowsReview/next-x64
```

The kit verifier checked all four ZIP hashes, the packaged CLI examples,
and the complete Flux, Quantix, Narrate, and Dossier handoff. Each fresh
extraction launched from outside its source checkout and loaded
`coreclr.dll` from the extracted app folder. The desktop runs reached
Dossier bag verification, Quantix conversion at 2000 g, Flux preview at
one accepted and one quarantined record, and Narrate definition validation.

All 29 repository tests passed, including the archive-backed cases.
The README and wiki review checked 121 page, anchor, and example links.
The owner approved the push on 2026-11-30. All eight GitHub branch tips
matched the reviewed commits after the push.

| App | App `main` | Wiki `master` |
|---|---|---|
| Dossier | `e592d0b` | `b8f7648` |
| Quantix | `5eee1a4` | `061e79c` |
| Flux | `1303427` | `af25bde` |
| Narrate | `4417cd3` | `740e647` |

### Common Windows interface

The four desktop apps now use a compact PMGate masthead and window icon,
a navy and teal palette, consistent primary actions, and a common status
area. Dossier separates bag creation controls from the draft editor.
Quantix groups input actions and gives the result its own workspace. Flux
uses a consistent tab and mapping grid design. Narrate separates its
claim form from the definition editor and gives the title field a distinct
keyboard shortcut.

| App | Local makeover commit |
|---|---|
| Dossier | `79210a6` |
| Quantix | `13b9dfb` |
| Flux | `4a929f0` |
| Narrate | `1b8c442` |

The app repositories carry identical copies of `desktop/PMGateTheme.xaml`
so Windows builds can run from independent Git snapshots. The makeover
kit and desktop captures are under `%TEMP%/pmgate-makeover-1796029401958`. All four ZIPs built from
the commits above and passed the packaged CLI examples and full handoff.
The desktop examples passed from those same ZIPs, including Dossier
publication, Quantix record save and replay, Flux export to Quantix, and
Narrate HTML replay. Windows UI Automation also reported the expected
access keys for Verify, Save record, Export request, and Verify HTML.
The archived verifier passed 29 tests and reproduced the 165-item handoff.

The rebranded Windows builds also include these workflow improvements.

| Product | Verified change |
|---|---|
| Dossier | The new bag folder picker places the caret after the chosen parent path. The publication picker preserves the destination on cancel. The verifier field and Browse button are locked during a bag check and restored afterward. |
| Quantix | The result pane lists the recorded inputs. The archived request showed a 165-item reorder point with demand of 40 items per day and safety stock of 25 items. |
| Flux | The source and job directory fields are locked while a preview runs and restored afterward. The archived preview returned 3 accepted and 7 quarantined. |
| Narrate | The definition path shows an unsaved indicator after an edit and clears it when undo restores the saved contents. |

All four Release builds passed with zero warnings and errors. The full
regression suite passed 29 tests, and Flux-to-Quantix replay matched the
archived 165-item calculation record.

### Follow-up desktop polish

The Windows handoff was rechecked from Flux `753fa08` to Quantix
`fbdb41e`. Flux exported `request.json` and `lineage.json` from the
archived job after quarantine opt-in and displayed the destination.
Quantix imported the request with Alt+I and showed the 165-item reorder
point with demand of 40 and safety stock of 25. The displayed record
digest matched the CLI record.

The Quantix CLI record from that same Flux export was also used as a
digest-pinned local JSON source in Narrate. A claim at
`/calculation/results/operating/display_decimal` rendered as 165 items.
Narrate's CLI replay matched the generated HTML byte for byte.
Dossier then packaged the Flux request and lineage, the Quantix record,
and the Narrate definition and HTML as five checklist-linked files.
Pinned verification passed BagIt and profile checks, the checklist was
complete, and all five packaged payload hashes matched the originals.
In a fresh recipient folder, the five payloads were restored under their
recorded filenames. The Flux lineage digest matched the restored request,
Quantix verified the restored calculation and reproduced its digest from
the request, and Narrate matched the restored HTML byte for byte.

| Product | Local commit | Verified behavior |
|---|---|---|
| Dossier | `928142e` | Alt+H focuses the expected SHA-256 field. Verifying the rewritten bag reports a pin mismatch separately from passing BagIt and profile checks. |
| Quantix | `3e3b6b2` | Editing an input or switching the demand interval marks the result as stale. Restoring the recorded value clears the message. |
| Flux | `b43190a` | The archived summary shows the recorded counts and digests. Switching to a folder without a manifest clears the previous output and shows an error. |
| Narrate | `b492cf9` | Adding a claim clears its fields and returns focus to Claim label. Submitting with a missing pointer retains the label and leaves the definition unchanged. |

The latest local tips built in Release mode with zero warnings or errors.
Smoke verification passed 11 tests, skipped the archive-only test, and
reproduced the 17-item Flux-to-Quantix record.

Each local tip also published from a clean Git archive and opened its
branded window from a working directory outside the source tree. This
verified that the desktop build and startup use files present in Git.
The same clean archives also passed the archive-free verifier with the
separately supplied BagIt script. Eleven tests passed, one archive-only
test was skipped, and the synthetic handoff reproduced 17 items.

The full verifier also passed 29 tests at the local tips below and matched
the 165-item archived calculation record.

| Product | Local tip | Commits ahead of GitHub | Latest verified behavior |
|---|---|---:|---|
| Dossier | `2218282` | 6 | Clears prior results when inputs change and shows the destination after bag creation and publication. Both desktop outputs matched the original CLI pin. |
| Quantix | `fbdb41e` | 3 | Confirmation before saving a prior result. CLI replay verified the saved record retained its original inputs. |
| Flux | `753fa08` | 8 | Profile edit protection, clearing prior output after a source change, and a destination confirmation for the Quantix handoff. |
| Narrate | `c140308` | 8 | Protects unfinished entries, preserves claims through source-list refresh, and suggests the latest HTML export for the open definition. The suggested file replayed successfully. |

### Current local verification checkpoint

The full portfolio verifier passed 29 tests. Flux reproduced the archived
165-item Quantix record. Dossier published and verified the five handoff
files, and the restored Quantix record and Narrate HTML replayed from a
fresh recipient directory. The archive-free smoke run passed 11 tests,
skipped one archive-only test, and reproduced the synthetic 17-item
Flux-to-Quantix record.

| Product | Verified local and GitHub main tip | Latest desktop change |
|---|---|---|
| Dossier | `65fec64` | Review published copy loads the copy and the expected pin used during publication. |
| Quantix | `5972da5` | Shows when calculation, import, or verification is running. |
| Flux | `1a51236` | Names active preview, mapping, verification, and export operations. |
| Narrate | `9f4a94b` | Shows progress while checking, previewing, exporting, or verifying a report. |

The owner approved the four pushes. Each remote main was verified at
the corresponding commit above after the fast-forward update.

The full and smoke verifiers exercise the CLI workflows. Separately, all
four Release desktop builds completed with zero warnings and errors and
opened their branded windows. Windows UI Automation reported U and P
for Dossier's publication picker and action, and C and T for Flux's job
and handoff pickers after selecting the relevant tabs. These checks
inspected access keys. Quantix also imported a 2 kg to g conversion
request and saved the resulting record via the Windows Save As dialog.
The status named the exact file written, and CLI replay of that file
reported a match. Narrate launched from its repository, opened a definition
in a separate temporary directory, and added a JSON file from that directory
by entering only its unique filename in the evidence picker. A Windows
system-character message activated each Dossier and Flux destination
picker and opened the expected dialog. A simulated Alt+P also published
the archived review specimen to a fresh directory. Independent CLI
verification of the copy passed BagIt and profile checks, matched the
expected pin, and reported the original missing requirement. Physical
keyboard input remains untested.

After the Flux export label change, the isolated Release build succeeded,
all six Flux tests passed, and Windows UI Automation confirmed the visible
hint and the source record field's accessible name and help text.
After the Narrate status change, the isolated Release build and five
tests passed. Windows UI Automation confirmed the new source ID and
claim instructions appeared after adding local JSON evidence.
After the Quantix startup change, the isolated Release build and nine
tests passed. The desktop check confirmed Unit conversion was selected
on launch, then imported a conversion request and saved a record that
matched independent CLI replay.
After the Dossier status change, the isolated Release build passed.
Verifying archived specimen B through the desktop app reported that
item metadata disagreed with the payload and identified the affected item.

The tips at the time of the packaging check, including Flux
`dfb4f02` and Quantix `8658edc`, published as a framework-dependent Windows
Release build from a fresh Git archive. Each published executable opened
its branded window from outside the extracted source tree, and the
packaged Python engine matched its committed source by SHA-256. The
archive-free verifier passed 11 tests against the four extracted sources,
skipped one archive-only test, and reproduced the 17-item synthetic
Flux-to-Quantix result. This was a local packaging check on a host with
the .NET Desktop Runtime and Python installed.

Flux `62e3137` built in Release with zero warnings or errors. Windows UI
Automation confirmed that changing the job reset the review position from
101 to 1, while changing only the source preserved the position.

Quantix `7a08e61` published successfully. The desktop status explained how
to restore the package after `calcbench.py` was temporarily removed from
the published folder. Restoring the file and relaunching from outside the
repository loaded the calculation catalog.

Dossier, Flux, and Narrate published with the same missing-engine
diagnostic. Dossier displayed it on Inspect and Flux on Apply JSON.
An invocation of Narrate's published desktop engine confirmed its
diagnostic. The Narrate desktop run did not reach Check definition
because the automated file picker did not finish opening the definition.

Narrate `1644eaa` built in Release and passed all five tests. In the
Windows app, Check definition prompted the operator to add or clear a
pending claim, preserved its text, and returned to the normal saved
definition check after the field was cleared.

Flux `82a86b2` built in Release and passed all six tests. A desktop
review of a synthetic 105-row output advanced from records 1–100 to
101–105 and disabled Next page at the end.

Flux `c000985` built in Release and passed all six tests. Desktop
automation advanced from records 1–100 to 101–105 and returned to
records 1–100. The paging controls disabled at their respective boundaries.

Narrate `6e15b20` built in Release. The desktop claim picker distinguished
two sources with the same basename in different directories. Selecting
one and adding a claim updated only the corresponding source ID.

Dossier `f534908` built in Release. Invoking the desktop draft parser
resolved a relative source beside the original draft and preserved
already-absolute drafts. A bag created from the resolved specification
in a separate directory contained a payload with the original SHA-256.

Quantix `d495d4c` built in Release and passed all nine tests. The desktop
app named the blank From field on both Calculate and Export request and
keyboard focus was observed on its editable textbox.

Quantix `a735cb0` built in Release and passed nine tests. Desktop
automation switched between Unit conversion and Constant-savings payback,
confirmed each method retained its own inputs, and calculated successfully
after returning to Unit conversion.

The four tips in the table were packaged as local Windows review ZIPs
from clean Git archives. Every ZIP was extracted and launched from outside
its source tree. The bundled Python scripts matched their committed
sources by SHA-256. Each ZIP includes setup steps and the full source
commit, and the review folder includes ZIP checksums. The local artifacts
are in `%TEMP%/openapps-windows-review-aiy3euum.aqp`. These packages use
the host's .NET 10 Desktop Runtime and Python.

The four review ZIPs matched their recorded checksums. The full verifier
ran against the engines extracted from those ZIPs, alongside tests from
the matching commits and separately supplied research fixtures. All 29
tests passed. Flux reproduced the archived 165-item Quantix record.
Dossier published and verified all five payloads, and the restored Quantix
and Narrate artifacts replayed from a fresh recipient directory. This
check exercised the packaged CLI engines.

To rebuild the four local review ZIPs from the current committed app
sources, run this from the AgentSkills root in PowerShell 7:

```powershell
./scripts/build-openapps-review.ps1 -OutputDirectory D:/OpenApps/windows-review
```

Choose an output directory that does not already exist. The builder checks
the bundled engines against their Git snapshots and writes a SHA-256 manifest.
The Quantix ZIP includes a sample import that the extracted engine
verified as 2000 g, exactly 2000/1.
The Narrate ZIP includes a synthetic report example. The extracted engine
built and verified its HTML, which showed 17 items and an unknown expected count.
The Flux ZIP includes a synthetic inventory CSV and mapping profile.
The extracted Flux engine accepted one record, quarantined one, and
exported a request that the extracted Quantix engine calculated as 17 items.
The Dossier ZIP includes a draft and source CSV. The extracted engine
created a bag with the original payload hash, passed BagIt and profile
checks, matched the expected pin, and reported complete requirements.
The review kit with all four examples is in
`%TEMP%/openapps-review-kit-i5lkjsx2.g3x/review`.

A fresh extraction of that kit passed all four ZIP checksum checks and
all four CLI examples in one run. The Flux request produced 17 items in
Quantix, the separate conversion produced 2000 g, Narrate matched its
HTML replay, and Dossier verified the sample bag with complete requirements
and a matching pin using the local BagIt verifier.

To repeat the check on a locally built kit, set
`EVIDENCEPACK_BAGIT_SCRIPT` to your local verifier and run:

```powershell
python -B scripts/verify-openapps-handoff.py --review-kit D:/OpenApps/windows-review
```

The command checks the ZIPs against the kit manifest, then runs the
extracted CLI engines against the included examples in a temporary folder.
For Dossier it creates and publishes the sample bag, verifies the published
copy against the original pin, and compares its payload with the example CSV.
It also builds a Narrate report from the 17-item Quantix result and uses
Dossier to publish the five handoff files. The restored calculation and
report must replay from a fresh recipient folder.
With the same BagIt setting, add `-Verify` to the build command to run
these checks before the new kit appears at the requested output path.

Desktop automation on a fresh extraction of the Quantix review ZIP
imported the included unit conversion request and saved the resulting
record to a separate folder. The bundled CLI matched the saved record
on replay.

Desktop automation on a fresh extraction of the Flux review ZIP applied
the included mapping profile, mapped the sample CSV, and exported source
record 1 with the quarantine option. The exported request matched its
lineage digest and the extracted Quantix engine returned 17 items.
The packaged Quantix desktop also imported that same Flux request and
saved a 17-item calculation record that matched independent CLI replay.
With Flux `107dca7`, desktop automation also confirmed that Copy exported
request path placed the exact path on the clipboard. The packaged Quantix
app imported that path and saved a 17-item record that matched CLI replay.

Desktop automation on a fresh extraction of the Narrate review ZIP
opened the included definition and exported and verified the HTML.
The desktop status reported the exported file's SHA-256. The HTML
contained the expected 17 items and Unknown values.
For the desktop handoff, a definition pinned to Quantix's saved record
was prepared separately. The packaged Narrate app opened that definition,
exported the 17-item reorder-point report, and verified its SHA-256.

Desktop automation on a fresh extraction of the Dossier review ZIP
opened the included draft with relative paths, created a bag, published
a copy, and verified the copy against the original pin. The published
payload matched the included CSV by SHA-256.

The packaged Dossier desktop also created, published, and verified a
bag containing the five artifacts from the desktop handoff. A separately
prepared draft referenced the Flux request and lineage, the Quantix
record, and the Narrate definition and HTML. Each published payload
matched its source by SHA-256. After scripted extraction to a fresh
recipient folder, the packaged Quantix and Narrate CLIs matched both
restored artifacts on replay.

The updated kit is in `%TEMP%/openapps-current-review-3mzyelmw.0hb/review`.
It passed the packaged CLI checks and complete handoff replay. Dossier
`e4f2efa` also passed a desktop test from that ZIP. Review created bag
loaded the correct path and original pin before publication and verification.

Quantix `9f9ebd0` built in Release. The desktop app imported a request
from a separate folder and saved the result there when given only a new
filename. The resulting record matched on CLI replay.

The indexed kit was in `%TEMP%/openapps-indexed-review-pskq5k2p.f45/review`.
Each ZIP recorded its source commit. The four checksum and CLI
example checks passed, along with the complete handoff replay. The Flux
and Narrate guides cover copying the exported request path and setting a
report title. The kit README links each ZIP and lists its full source
commit. All four entries matched the package guides and local Git tips.

Fresh extractions of those indexed ZIPs passed the normal desktop
examples. Dossier opened the sample draft and published and verified the
bag. Quantix imported and saved the conversion, which matched CLI replay.
Flux mapped and exported the sample, and the extracted Quantix engine
calculated 17 items. Narrate exported the sample report and verified its
SHA-256 in the desktop app.

The current verified kit is in `%TEMP%/openapps-published-review-prw2u5rj.2a1/review`.
It passed all four checksum and CLI example checks plus the full handoff
replay. The Dossier desktop from this ZIP loaded an unpinned publication
with a blank expected pin and verified the copy with the pin reported as
unchecked.

### Desktop iteration after owner acceptance

| App | Commit on GitHub main | Verified workflow |
|---|---|---|
| EvidencePack | `e3ae2eb` | Save and reopen a draft, then create a bag. The resulting payload and CLI tag-manifest pin matched. |
| CalcBench | `1b34c5f` | Export the current inputs as a request. Import and export preserved the archived request and produced the same CLI calculation record. |
| DataBridge | `ad766d5` | Browse to the existing archived job and review all seven quarantined rows. |
| ReportForge | `84819bc` | Check a saved definition and its pinned sources. The reported digest matched the archived HTML. |
| ReportForge | `d56d9a4` | Confirm before closing with an unsaved definition, including a cleared editor. Verified cancel and discard by keyboard. |
| EvidencePack | `6dab48d` | Protect unsaved drafts and unfinished checklist entries. Verified that cancel preserved the entry and discard closed the app. |
| DataBridge | `408f60c` | Review outputs starting at a chosen record. Verified records 1–100 and 101–105 with a synthetic fixture, plus records 4–7 and the empty result at position 8 with the archived job. |

Each listed change published locally and had a keyboard walkthrough.
After the first four commits, the combined verifier passed 29 tests in full mode and 11 in smoke
mode, with one archive-only test skipped in smoke mode. The
DataBridge-to-CalcBench replay matched the 165-item archived record and
the 17-item synthetic record. The owner approved pushing all seven commits,
and each GitHub main was verified against its local tip.

### Windows desktop build and acceptance

The approved desktop source is on GitHub `main` in each app.
All four Release builds passed immediately before commit.

| App | Verified GitHub desktop commit |
|---|---|
| EvidencePack | `2f71b72` |
| CalcBench | `50407d8` |
| DataBridge | `367151a` |
| ReportForge | `f487c14` |

The research reports and fixture archives stay local. The owner approved
the pushes, and each remote `main` was verified at the commit above.

All four current desktop projects published to fresh, separate folders
on Windows. Each launched with a working directory outside its repository,
and each shipped Python engine matched the live source by SHA-256. This
check used the host's installed .NET 10 Desktop Runtime and Python. The
app READMEs provide the repeatable publish commands. Scratch builds from
this check are under
`<system-temp>/openapps-desktop-current-<run-id>`.
The current worktrees passed 29 tests in the full run and 11 in smoke
mode, with one archive parity test skipped as designed in smoke mode.
Both DataBridge-to-CalcBench exchanges matched their replay records
(165 items with the archive and 17 items in smoke mode).

The owner approved Narrator acceptance for the four desktop apps on
2026-11-28. The earlier observations below document what was captured
during development. To repeat the checks, enable
Windows Narrator and tab to the named field. Confirm that Narrator speaks
the label, focus returns to a usable control after the operation, and the
result announcement includes the expected outcome.

| App | Field to check | Operation and expected spoken result | Owner result |
|---|---|---|---|
| CalcBench | Calculation method, then From, To, and Value | Convert 2 kg to g and reopen the saved record. Listen for calculation success and verified success. | Approved |
| EvidencePack | Source bag folder and expected tag-manifest SHA-256 | Verify archived bag A with its pin. Listen for BagIt passed, pin match, and incomplete requirements. | Approved |
| DataBridge | Source CSV or TSV and job directory | Use the `keyboard-preview-review` build below. Open the archived profile with Alt+O, enter the CSV path with Alt+S, then use Alt+R and Alt+W to preview. Listen for 3 accepted and 7 quarantined. | Approved |
| ReportForge | Claim label and JSON Pointer | Verify the exported HTML against the saved definition. Listen for Report matched and the digest. | Approved |

Record pass or fail for the field name, returned focus, and announcement.
Capture the exact missing or incorrect speech for any failure.

These local fixture paths are relative to `$env:TEMP` on the review
machine. The CLI rechecked each fixture before this owner pass.

| App | Inputs for the spoken check |
|---|---|
| EvidencePack | Open the published build above. Use `openapps-bagit-vbaecg_h/bagit-1.9.0/bagit.py` as the verifier. Enter `evidencepack-review-ace0d3d3-d133-49c1-94de-80b2dd29f06d/A` as the source bag and paste the contents of the adjacent `external-pin.txt`. Press Alt+Y. The CLI reports BagIt passed, pin match, and missing required item `r2`. |
| DataBridge | Open `D:/OpenApps/DataBridge/desktop/bin/keyboard-preview-review/DataBridge.Desktop.exe`. Under `databridge-review-d0fdcd08-adc3-4758-93e5-e8df20d0d891`, use `examples/profile.json` and `fixtures/source.csv`. The CLI preview confirms 3 accepted and 7 quarantined. |
| ReportForge | Open the published build above. Under `rf-desktop-9b9b59e0-26f5-47c4-b8ab-155642ea2d35`, open `local-definition.json` with Alt+O and verify `desktop.html` with Alt+V. The CLI matched SHA-256 `23abcea843605037f272cbe28fb72e8cc1e74b004b9560b6b4c23fa9b2408e0e`. |

These are the SHA-256 values of the desktop DLLs for owner review.
Use the scratch build root above for EvidencePack, CalcBench, and
ReportForge, and the keyboard preview review build for DataBridge.
Each bundled Python engine was rechecked against its repository source.

| App | Desktop assembly SHA-256 |
|---|---|
| EvidencePack | `ca1b648a691236f9eea2104311daa97f3d76744d5e40cfb79d61b2c81c194fc8` |
| CalcBench | `1b69b30e1a0e06d05355c974004df8962a8597dc68b75af4dDBB870CAEFACDC9` |
| DataBridge | `344b23ce4272ee750a7a2ce7a8880700e4e38724c14010afe4a968e0dfd0f198` |
| ReportForge | `741c0e3108adb5c7e18a652ad86f4ffad71251d2c06d4a2a88ff5dc1a870e7de` |

### ReportForge desktop workflow

The ReportForge WPF build publishes locally. It supports opening or drafting
a definition, adding digest-pinned JSON sources, authoring claims and
commentary, saving, browser preview, HTML export, and replay verification.
The published app opened the archived local definition, exported HTML, and
verified that HTML using keyboard shortcuts and native dialogs. The desktop
HTML matched a separate CLI build byte for byte. The fresh system run
passed 29 archive-backed tests and the 165-item exchange. Smoke mode passed
11 tests and the saved 17-item exchange. A subsequent keyboard walkthrough
added a synthetic JSON source, pinned its bytes, created a `/count` claim,
saved a new definition, and opened the browser preview. The preview showed
the expected count of 37 and passed exact CLI replay verification. A
keyboard-driven negative check on the clean publish build opened a copy
with an added byte. Verify showed “Report differs from replay” in the
accessible status region and left the file hash unchanged. Spoken
Narrator output remains open for owner review.

Windows Narrator Speech Recap directly captured ReportForge's “Claim
label, edit” announcement on the clean publish build. It also exposed a
duplicate Alt+L shortcut between that label and Refresh source list.
Refresh moved to Alt+F in the newer `desktop/bin/narrator-review` build.
That build published successfully. Its DLL SHA-256 is
`5da2d737a235ffd1bb9b3e94fc48f8bc895353f2125fa0cc203fe80101643f19`.
The new build refreshed the source list with Alt+F and focused Claim label
with Alt+L. Speech Recap captured “Claim label, edit” and the validation
message “Enter a label and a JSON Pointer starting with /.” The HTML replay
displayed “Report matched” and the digest. Speech Recap did not capture
that outcome in this run, so spoken verification remains pending.

The follow-up `desktop/bin/narrator-status-review` build queues the
live-region event after the dispatcher processes focus restoration.
It published successfully with DLL SHA-256
`741c0e3108adb5c7e18a652ad86f4ffad71251d2c06d4a2a88ff5dc1a870e7de`.
The archived HTML replay matched from the keyboard and the automation
tree exposed the match and digest. All five ReportForge Python tests
passed. Speech Recap did not open during this follow-up.

### DataBridge desktop workflow

The first DataBridge WPF build publishes locally. It provides profile
loading, column mapping edits, profile saving, preview samples, job
review and verification, and optional CalcBench export. Desktop workflow
and keyboard acceptance remain open. The archived CSV loaded in the
desktop UI, previewed and mapped 3 accepted and 7 quarantined rows,
replayed successfully, and displayed all 7 quarantined rows. Export
required opt-in. All four desktop job files and both handoff files
matched a separate CLI run byte for byte. CalcBench returned 165 items
from the desktop request. The review exposed shortcut conflicts that were
corrected in the review builds. The desktop saved and reopened a TSV
profile, then mapped the TSV copy of the archived input to 3 accepted and
7 quarantined rows. CLI replay using the original TSV profile matched the
desktop manifest and outputs byte for byte. Keyboard shortcuts worked for
opening the profile, entering source and job paths, and mapping. The save
dialog was opened by pointer before a duplicate shortcut was corrected.
On the `desktop/bin/tsv-review` build, a keyboard-only open and save run used
Alt+O and Alt+L to write a fresh profile. The CLI confirmed that its
canonical digest matched the original and that the saved profile replayed
the desktop TSV job byte for byte. The `desktop/bin/keyboard-preview-review`
build resolves collisions between Validate Profile and Preview, and
between Job directory and Apply JSON. Its DLL SHA-256 is
`344b23ce4272ee750a7a2ce7a8880700e4e38724c14010afe4a968e0dfd0f198`.
Alt+V validated the archived profile and Alt+W ran the archived CSV preview
from Review job. The accessibility tree showed “preview complete.
Accepted 3; quarantined 7.” In the same build, Alt+J focused Job directory
and accepted the existing archived job path. Alt+Y verified its replay
with the same counts, and Alt+Q showed the seven quarantine records.
From the Profile tab, the Profile JSON expander was reached with Tab and
opened with Space. Alt+P applied the archived JSON and reported
“Profile validated and loaded.” Spoken Narrator output remains open for
owner review.

In the follow-up Narrator run, Insert+F1 opened Narrator's command list,
but the automation session could not bring DataBridge back to the
foreground. Speech Recap did not open in that run. For a local retest,
close the Narrator command list if open, return to DataBridge, and run
the archived preview using the keyboard steps above. The accessible
status text is verified. The spoken counts and focus return with
Narrator active still need direct observation.

The published DataBridge review build also passed the mapping-grid
negative check. Editing the source column for `item_id` to reuse
`Warehouse` and running Validate Profile produced `COLUMN_ACCOUNTING`
in the accessible status region.

The owner approved moving on from CalcBench. Spoken Narrator output was
unverified at that decision. EvidencePack now has a local WPF prototype
for directory inspection, verification, publication, and creation.
The published app passed Windows UI Automation checks for all four commands.
Inspect surfaced the incomplete checklist. Verify distinguished the A, B,
and C specimens. Publish retained the incomplete checklist. Create used a
synthetic file and the required-gap control, passed pinned CLI verification,
and rejected the existing destination without changing its tag manifest.
The native file picker accepted a synthetic file by keyboard and populated
its item and linked checklist entry. The app created a complete bag whose
payload matched the source hash. The CLI independently passed BagIt and
profile verification. The keyboard check exposed a duplicate access key
for the authoring tab and Create button. The republished accessibility
review build separates those keys. On that build, Alt+T opened the authoring
tab, Alt+A opened the native picker, and Alt+C created a complete bag that
passed CLI verification. The test populated the destination via UI
Automation. A subsequent keyboard-only authoring run on the
`desktop/bin/keyboard-acceptance` build used Alt+T, Alt+A, the native
file dialog, Alt+F for the destination, and Alt+C to create the bag.
The CLI confirmed that BagIt and profile checks passed and the checklist
was complete. Spoken screen-reader output remains open for owner review.

### CalcBench desktop workflow

The owner selected Windows-first WPF on .NET 10 with the existing Python
CLIs as the engines. The implementation proceeded in order from CalcBench
to EvidencePack, DataBridge, and ReportForge.

1. Read the Windows desktop section of `D:/OpenApps/CalcBench/README.md`.
   Rebuild from that repository root with
   `dotnet publish desktop/CalcBench.Desktop.csproj -c Release --self-contained false -o desktop/bin/keyboard-review`.
   Launch `desktop/bin/keyboard-review/CalcBench.Desktop.exe`. The usual
   publish folder was locked by a running instance during the last test.
   The app needs the .NET 10 Desktop Runtime and Python on PATH, or an
   executable path in `CALCBENCH_PYTHON`.
2. For follow-up Narrator verification, use the Unit conversion
   workflow to check focus restoration, spoken field labels, and status
   announcements after calculation and record verification. Expect
   2000 g for 2 kg, exact 2000/1, and a verified success status on reopen.
3. For EvidencePack, use the Windows desktop commands in its README.
   Verify against the archived A, B, and C bags and create a new bag from
   synthetic files. Confirm Desktop and CLI results agree.

The published CalcBench app already passed an automated conversion check.
It saved a record that passed CLI verification, and a fresh app launch
reopened that record successfully. The updated build passed the observed
Tab sequence From → To → Value → Calculate. A subsequent keyboard-driven
run selected the method, entered values, calculated, saved a new JSON
record, and reopened it with verified success. UI Automation exposed the
field labels and verification status. The six archived requests matched
their expected record digests and exact results in the UI. Additional
qualified and invalid requests showed their expected diagnostics.
Spoken Narrator output remains unverified. All nine CalcBench CLI tests
passed before the desktop-only focus change.

The live desktop source is untracked under `D:/OpenApps/CalcBench/desktop`.
CalcBench's saved-record verification, DataBridge's corresponding smoke
check, and ReportForge's definition-digest change are also local working-tree
updates. Use the original workspace to continue. The revision 2 recovery
ZIP and published branches predate these changes. Inspect each repo before
staging and preserve the local research and fixture archives.

### Workspace and verification

Use the Windows workspace that contains `D:/OpenApps`. This roadmap lives in
`D:/CodexProject/AgentSkills/docs`. Each app is on
`main` branch tracking `origin/main` in its private GitHub repository. The
research reports and fixture archives remain local. The roadmap is untracked
in AgentSkills. Use the current working directories and preserve their files.
Run `git status --short --branch` and
`git rev-parse --show-toplevel` in each repo before editing.

Set `EVIDENCEPACK_BAGIT_SCRIPT` as described below, then run
`python -B scripts/verify-openapps-handoff.py` from the AgentSkills root.
It runs the four standalone suites and the file handoff in temporary storage.
Pass `--openapps-root PATH` if the four local repos are elsewhere.

If the working directories are unavailable, extract
`D:/OpenApps/OpenApps-development-handoff-2026-11-28-r2.zip` to a fresh folder
and follow its top-level README. The snapshot includes the app files,
fixture ZIPs, unpacked BagIt verifier, and file digests. Git metadata stays
in the original repositories.

Before extracting, compare the output of
`Get-FileHash -Algorithm SHA256 D:/OpenApps/OpenApps-development-handoff-2026-11-28-r2.zip`
with `b25f22e14ba3cf505c59e04c40d55758129c1c05573eb4da28599568836ae464`.
Revision 2 includes the publication path fix and the seven tests from that
baseline. Use the live repositories for directory authoring and the newer
CalcBench, DataBridge, and ReportForge buildout.
A clean extraction passed all 18 tests and the cross-app replay. Use the
ZIP's top-level README for recovery and this live roadmap for current pointers.

| APP | Local root | First files to read | Standalone verification from the app root |
|---|---|---|---|
| 001 | `D:/OpenApps/EvidencePack` | `README.md`, `evidencepack.py` | `python -B -m unittest discover -s tests -v` (8). Set `EVIDENCEPACK_BAGIT_SCRIPT` to the unpacked BagIt 1.9.0 verifier as documented. |
| 003 | `D:/OpenApps/CalcBench` | `README.md`, `calcbench.py` | `python -B -m unittest discover -s tests -v` (7). |
| 006 | `D:/OpenApps/DataBridge` | `README.md`, `databridge.py` | `python -B -m unittest -v` (5, including export and replay checks). |
| 010 | `D:/OpenApps/ReportForge` | `README.md`, `reportforge.py` | `python -B -m unittest -v` (4). |

Keep the original gap-closure ZIP in each app root for fixture-backed tests.
Each README identifies its archive and records its run commands and scope
limits. EvidencePack's unpacked verifier may live in temporary storage. If
it is missing, recover the documented verifier before rerunning that suite.

For a cross-app smoke test, extract `fixtures/source.csv` and
`examples/profile.json` from the DataBridge research ZIP and run its
`map` command in a fresh output directory. Exit 1 is expected with three
accepted and seven quarantined rows. Export record 1 with
`export-calcbench --allow-quarantine` as documented in the DataBridge README.
Keep `lineage.json` beside `request.json`. Run CalcBench on the request and
compare its JSON result to `examples/calcbench-result.json` in the same ZIP.
The operating reorder point is 165 items.

**Buildout approved.** The owner approved further development of all four
apps on 2026-11-28. Continue with EvidencePack, then CalcBench, DataBridge,
and ReportForge. Initial commits exclude the research reports and full fixture
archives by owner approval. Keep repos
independent and the conditional, internal, and inactive projects outside
the implementation queue. Use the completed research for follow-up work.
Preserve owner approval for consequential stack or dependency changes,
remotes, publication, and destructive operations.

## GitHub destinations

On 2026-11-28, the authenticated GitHub CLI verified four private
repositories under `jeremylongworth-source`:
`EvidencePack`, `CalcBench`, `DataBridge`, and `ReportForge`.
The owner approved the initial tracked files. Each local repository has
one commit on `main`:

| App | Initial commit |
|---|---|
| EvidencePack | `4f23a7e` |
| CalcBench | `4625296` |
| DataBridge | `778f85e` |
| ReportForge | `d0c1818` |

The commits contain the app, README, tests, and applicable examples.
The approved commits were pushed to their respective private repositories.
Local `main` tracks `origin/main` in each app, and the GitHub branch commit
IDs matched their local counterparts. The full test suites require the local
fixture archives. EvidencePack also requires BagIt.

Fresh Windows clones made from the local repositories matched the pushed
`origin/main` commit IDs. With the four local fixture ZIPs copied in and
the BagIt verifier configured, all 24 tests passed and the DataBridge to
CalcBench replay matched the full archived record. No research reports
were needed for this run.

The next development cycle closes the fresh-checkout fixture gap. EvidencePack's
archive suite uses three checksum-pinned specimens and their external pin.
CalcBench's parity suite needs the archived requests and result records.
DataBridge's suite needs its source, profile, output records, and CalcBench
request. ReportForge's suite needs the prepared report model and one
reference payload. Keep these archive-backed checks local while reuse terms
for extracted material remain unverified. The new EvidencePack smoke test
uses original generated bytes and still exercises the supplied BagIt
verifier. It passed on Windows.

CalcBench now runs six CLI tests without the ZIP by using synthetic inputs
for OEE and finance boundary checks. A seventh test checks all six archived
records when the ZIP is present. Both test modes passed on Windows.

DataBridge's archive-free smoke test generates a two-row CSV and a mapping
profile. It checks preview, replay, quarantine opt-in, accepted-only request
export, and the lineage digest. It passed in an isolated source copy.
The full six-test suite also passed with the original research ZIP.

ReportForge's archive-free smoke test builds HTML from generated JSON.
It checks deterministic replay, known and unknown values, source anchors,
and rejection of changed evidence bytes. It passed in an isolated source
copy. The full five-test suite passed with the original research ZIP.
All four apps now have local smoke coverage without copying archive
material. EvidencePack still uses the separately supplied BagIt verifier.

For the Windows smoke check, set `EVIDENCEPACK_BAGIT_SCRIPT` and run
`python -B scripts/verify-openapps-handoff.py --smoke` from AgentSkills.
An isolated run with only app and test Python files passed nine tests,
skipped the optional CalcBench archive parity test, and sent the synthetic
DataBridge request through CalcBench for an exact 17-item reorder point.
The default verifier runs the archive-backed suites and exercises the
four-app handoff through recipient replay. It maps the archived CSV in
Flux, checks the Quantix record against the archived 165-item result,
builds and verifies Narrate HTML, then publishes and verifies the Dossier bag
against its original pin.
It restores the five files in a fresh directory and checks the Flux
lineage digest and both downstream replays.

EvidencePack's next CLI increment implements the research sequence's
`inspect` command. It reads declared metadata and identifies missing linked
payloads without launching BagIt. Its output explicitly marks integrity
checks as unchecked. The Windows smoke test covers inspection of altered
bytes and an unresolved requirement after a linked file is removed.

CalcBench's next CLI increment adds a machine-readable `methods` catalog
for all six methods. It uses the same descriptors as calculation records.
Eight tests passed, including stable catalog output, digest and provenance
agreement, and full archived calculation record parity.

DataBridge's next CLI increment adds `inspect-profile`. It validates a
mapping profile before a source is supplied and returns the validated
profile and its canonical SHA-256. All six tests passed. The smoke test
checks that inspection rejects an unsupported delimiter and reports the
same digest as the mapping manifest.

ReportForge's next CLI increment adds `verify` for reports built from a
local definition. It rebuilds in memory, compares exact HTML bytes, and
returns the matched HTML SHA-256. All five tests passed. The smoke test
checks that verification preserves existing HTML, detects altered HTML,
and rejects changed evidence bytes.

After these four increments, the full verifier passed 28 tests and the
archived 165-item exchange. The changes are local working-tree updates.
The research ZIP inventories contained no standalone licence or notice
files establishing fixture redistribution terms. The smoke tests use
original synthetic inputs, and archive parity remains local.

The candidate checkout check used the published trees plus the changes
listed below. Temporary Git indexes materialized the files into isolated
directories without research ZIPs. The resulting trees passed ten smoke
tests and the synthetic 17-item exchange. CalcBench skipped its optional
archive parity test.

| App | Candidate paths |
|---|---|
| EvidencePack | `README.md`, `evidencepack.py`, `tests/test_smoke.py` |
| CalcBench | `README.md`, `calcbench.py`, `tests/test_calcbench.py` |
| DataBridge | `README.md`, `databridge.py`, `test_smoke.py` |
| ReportForge | `README.md`, `reportforge.py`, `test_smoke.py` |

The owner authorized local commits. The four increments are now committed
as EvidencePack `4f936e5`, CalcBench `61acbd4`, DataBridge `d8c9f62`,
and ReportForge `66b0552`. Fresh local clones of these commits passed
ten smoke tests and the 17-item exchange without research archives.
The shared verifier skips CalcBench archive parity in smoke mode even
when the archive is available. The owner approved the pushes, and each
private GitHub `main` was verified at its corresponding commit above.

The next local CalcBench increment adds `verify` for saved calculation
records. It replays the embedded request and compares the complete record
independently of JSON formatting. Nine tests passed, including rejection
of an edited result and unchanged parity for all six archived calculations.

The local DataBridge to CalcBench smoke check now saves the calculation
record and verifies it through the CalcBench CLI. The four-app smoke run
passed 11 tests and verified the saved 17-item calculation. This optional
check uses the live CalcBench CLI with `verify` support.

New ReportForge builds display the definition SHA-256. All five tests
passed, including rejection of a whitespace-only definition change.
Older build output needs regeneration to use this replay check.

## Incoming-agent readiness review at the start of desktop development

The owner selected Windows-first WPF with the existing Python CLI engines.
Desktop implementation order is CalcBench, EvidencePack, DataBridge, then
ReportForge. CalcBench's first desktop build published locally and a Windows
UI Automation smoke test calculated 2 kg as 2000 g (exact 2000/1). The
published app saved the record, the Python CLI verified that file, and a
fresh app launch reopened it with a verified success status. The keyboard
check reached the From, To, Value, and Calculate controls in order. The
app restores focus after calculation and record verification. Desktop
operator acceptance still needs a Narrator review. The keyboard-only run
and archived-request checks are recorded in the handoff above.
The remaining desktop apps are queued behind that acceptance.

The local Python baseline is ready for maintenance and follow-up development.
The incoming agent reran the verifier on Windows with Python 3.14.3, Git
2.53.0, and the existing unpacked BagIt 1.9.0 verifier. All 17 tests passed
and the file handoff matched the full archived calculation record.

| App | Verified roadmap scope | Scope still to select |
|---|---|---|
| EvidencePack | Windows directory verification, separate completeness and integrity results, staged publication recovery | Bag authoring, ZIP intake, desktop UX and platform support |
| CalcBench | Exact conversions and reorder point with provenance | Additional calculation methods or a different implementation stack |
| DataBridge | CSV/TSV inventory mapping, quarantine, lineage and CalcBench export | Additional mapping targets or XLSX |
| ReportForge | HTML rendering from an existing v0.2.0 report model | Model generation from raw evidence, tabular ingestion or PDF |

The current host exposes the focused planning, specification, regression,
review, and release-risk skills. The PMGate core-development adapter points
to AgentSkills revision `45f314d2a3d3201dd5a0304a3a4f3a5f23a905a2`.
The onboarding skill exists at that revision. For the current CLI scope,
prefer the existing `issue-to-plan`, `regression-check`, and `pr-review`
skills. All three are present on this host. The app roots have no
project-scoped skill configuration, and fresh-session discovery from those
roots has not been tested. The existing verification workflow runs locally
without an MCP connection.

The Windows shell now exposes .NET SDKs `10.0.404` and `11.0.100`.
Each SDK was selected with a temporary `global.json` and successfully
created, built, and ran its console template. The unpinned shell selects
`11.0.100`. If the owner selects C#/.NET for an app, record its chosen
SDK and implementation skills and verify parity with the app's research
fixtures. The current deliverables remain the verified Python baseline.

## Local repository map

The 12 folders already exist under `D:\OpenApps`. Each contains its research report and gap-closure archive. The four priority folders have independent local Git roots on `main` and a tracked README. Their existing research files were verified unchanged. Each gap-closure ZIP is excluded locally and each research report remains untracked.

| APP | Local folder under OpenApps | Proposed cycle disposition |
|---|---|---|
| 001 | EvidencePack | First standalone build candidate |
| 003 | CalcBench | Second standalone build candidate |
| 006 | DataBridge | Third standalone build candidate |
| 010 | ReportForge | Fourth standalone build candidate |
| 002, 008, 007, 009 | FieldForms, IssueTrack, TraceLite, ProcedureKit | Conditional backlog. Keep their reserved locations. |
| 005, 011, 012 | ReviewGate, SkillComposer, SolutionBuilder | Internal capabilities. Give each a repository only if its deliverable needs independent versioning. |
| 004 | ShiftBridge | Proposed inactive standalone. Retain the folder and research. |

The proposed layout is one Git root per active application, using its existing folder as the root. Initializing all 12 at once would create repositories for several apps the portfolio is trying to remove or defer. A separate source subfolder could keep research physically outside Git, but it would introduce a second root to navigate and document. Prefer one root per active app and decide explicitly which research artifacts belong in the initial commit. Leave remote creation and publication for a separate action.

## Milestones

The owner ran the EvidencePack walkthrough in Windows PowerShell 5.1 from
the live working directory on 2026-11-28 and supplied a console screenshot.
All four observed outcomes matched the walkthrough.

| Operation | Exit | Observed result |
|---|---:|---|
| Verify A | 1 | BagIt passed, external digest matched, required item `r2` was missing |
| Verify B | 2 | BagIt failed, external digest matched, profile flagged a payload discrepancy |
| Verify C | 2 | BagIt passed, external digest mismatched |
| Publish A | 1 | `published: true`, required item `r2` remained missing |

This records the owner's manual review of the local Windows workflow.
The separate clean-extraction verifier run covers the revision 2 recovery
ZIP. The research report's public MVP criteria still require their own
evidence and owner review.

The latest local verifier run passed 18 tests and the DataBridge to CalcBench
replay. The new EvidencePack regression checks that a destination resolving
inside the source bag is rejected before staging and leaves the source intact.

The owner completed the CalcBench local operator walkthrough in Windows
PowerShell from the live working directory and supplied a console screenshot.
The reorder point was 165 items and the temperature interval was exactly 5/9
deltaC, displayed as `0.555555555556`. Both records showed method version
`1.0.0-draft`, source references, and record SHA-256 values matching the
development rehearsal. All four integration tests passed. DataBridge is
next in the local operator review queue.

DataBridge's live README contains the operator walkthrough. The development
rehearsal in Windows PowerShell mapped three accepted and seven quarantined
rows, preserved the source hash, verified the exported request digest, and
reproduced the 165-item CalcBench result. All four DataBridge tests passed.
The owner's Windows PowerShell 5.1 run from the live workspace matched
the rehearsal. The screenshot showed `complete_with_quarantine`, three
accepted and seven quarantined rows, and a `REQUIRED_VALUE` issue for
`safety_stock` at record 4, line 6. The script reached the 165-item CalcBench
result after checking the source and request hashes. All four tests passed.
The owner's ReportForge walkthrough in Windows PowerShell 5.1 produced
matching HTML SHA-256 hashes on both renders
(`63fd1ad58bbb4e5d16d10160ce9ee566518c1e823013b0daf5ca14f7687a70e7`).
All three tests passed. The pasted report text showed the Generated,
unreviewed status, limitations, and source metadata. The fixture test
checked that source links have matching anchor targets. The owner confirmed
that clicking a source link in the browser jumps to the corresponding entry.

Local Windows operator review is complete for EvidencePack, CalcBench,
DataBridge, and ReportForge. This closes the review of the documented local
workflows. Further buildout is authorized. Public release scope and
publication remain owner decisions.

EvidencePack directory-bag authoring is implemented and verified locally on
Windows. The `create` CLI accepts explicit v0.2 item and requirement metadata.
An integration test built a bag from the research specimen, passed direct
BagIt 1.9.0 validation and a pinned EvidencePack round trip, preserved the
source bytes, refused an existing destination, and cleaned up after rejecting
invalid derivative metadata. The README example also completed with exit 0
and verified with a matching pin. The full handoff verifier passed 19 tests
and the DataBridge to CalcBench replay.

CalcBench buildout now includes the archived material-mass-yield method.
Five integration tests passed, including full archived result parity,
mixed mass units, qualification above 100%, and rejection of zero input
mass. The live CalcBench README includes the third operator example.
CalcBench also implements the archived OEE component method. All six
integration tests passed with full OEE record parity and byte-identical
replay, plus blocked, qualified, and invalid cases. Simple ROI and
constant-savings payback complete the six archived methods. Seven tests
passed, including full six-record parity and byte-identical CLI replay.
The finance tests also cover negative ROI, currency mismatch, invalid
investment and horizon, and the exact payback horizon boundary. The README
walkthrough includes all six archived examples. DataBridge is next.

DataBridge buildout adds read-only preview and byte-for-byte job replay
verification using the existing CSV/TSV profile. Five tests passed,
including malformed preview input, byte tampering detection, and the
existing publication recovery and export checks. The Windows walkthrough
confirmed matching preview, mapping, and verification results and the
165-item CalcBench handoff. XLSX and additional mapping targets remain
scope decisions.

ReportForge buildout adds standalone HTML generation from a local report
definition and digest-pinned JSON evidence. The archived calculation payload
reproduced the recorded 165 items, an explicit Unknown value, and source
anchors. Four tests passed, including deterministic rendering and rejection
of altered payload bytes. The Windows build example also ran successfully.
Native envelope and schema validation, tabular inputs, and PDF remain
deferred.

The four-app local buildout verifier passed 24 tests (8 EvidencePack,
7 CalcBench, 5 DataBridge, 4 ReportForge). DataBridge to CalcBench matched
the complete archived calculation record. All four Git roots were checked
independently, and their research reports and ZIPs matched revision 2
byte for byte. The app READMEs document the live commands. Owner decisions
on external release remain open.

M1 is verified for the local Windows headless directory handoff. The EvidencePack
README records setup and deferred scope. Seven integration tests cover the
Windows handoff.
M2 is verified for CalcBench's local conversion and reorder-point CLI. Four
integration tests cover full research records, replay, exact weekly rounding,
and invalid inputs. M3 is verified for DataBridge's standalone inventory
mapping. Three local tests cover CSV fixture parity and replay, TSV lineage,
and retry after simulated manifest publication failure. M4 is verified for
standalone ReportForge HTML from the local v0.2.0 JSON report model. Three
tests cover replay and source lineage, unknown values, and escaping and
inconsistent claim references. M5 is verified for the optional DataBridge to
CalcBench file handoff. The archived sample produced the expected complete
calculation record, including a reorder point of 165 items. Each app retains
its standalone command. Portfolio release is separate from local verification.

The local cycle covers the Windows directory handoff in EvidencePack, two
versioned methods in CalcBench, the inventory mapping in DataBridge, and
rendering an existing JSON report model in ReportForge. The app READMEs record
setup, commands, verification, and deferred features. The final local check
passed 17 tests across the four repos and replayed the DataBridge to CalcBench
handoff with the archived CSV. Git review found source, tests, READMEs, and
research reports in the four independent working trees. The research ZIPs
are locally excluded. The initial commits are recorded above. Publication
remains an owner decision.

| Milestone | Deliverable | Done when |
|---|---|---|
| M0 · Repository setup | Local Git roots for the four priority candidates, a README per app, and a short milestone backlog. | Each Git top-level path resolves to its intended app folder. README identifies the APP ID, research sources, first milestone and verification command or its pending status. Initial tracked files are reviewed so research archives, build outputs and machine-specific files are included only by deliberate choice. |
| M1 · EvidencePack | Headless evidence handoff for a collector and reviewer. Reuse BagIt verification and show completeness separately. | A local command can verify a known bag, show missing or unresolved requirements, and report a digest mismatch. Document recovery of a staged directory handoff using the existing specimens. |
| M2 · CalcBench | Headless calculation for a user who needs a repeatable result with provenance. Start with unit conversions and reorder point. | Known-answer tests cover exact conversions, daily and weekly demand, rounding, unsupported units, and repeatable output with formula version and source reference. |
| M3 · DataBridge | A local CSV/TSV mapping job that gives an operator accepted and quarantined rows with lineage. | The same source and mapping replay to the same outputs. Invalid rows have explicit reasons. The job runs independently and can export a documented record for a later exchange. |
| M4 · ReportForge | Standalone HTML output for a reviewer who needs a report tied to its evidence. | A local JSON or tabular input produces a report with source IDs, missing values and caveats preserved. The command runs without another application installed. |
| M5 · Optional exchange | A documented file handoff between two completed slices. | Each side validates its own contract and handles a missing or incompatible artifact predictably. Standalone operation still works in each repo. |

M0 can be done for the four candidates together. Build the first slices in sequence and re-rank subsequent work when a slice exposes a scope or implementation issue. The alternative is parallel implementation across four repos, which increases coordination and makes it easier for provisional shared contracts to harden early. Reserve desktop UI, large-file transport, PDF, and broader method coverage for later milestones where the headless slice identifies a specific need.
