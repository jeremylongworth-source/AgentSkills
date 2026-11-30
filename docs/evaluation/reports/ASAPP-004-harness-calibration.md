# ASAPP-004 interoperability harness calibration

Date: 2026-11-27. Status: executable calibration recorded, human review and
controlled skill comparisons pending. No skill-effectiveness claim.

The [packet](../packets/ASAPP-004-dotnet-python-interop.md) defines a fixture-only
versioned exchange contract. The independent external evaluator exercises both
implementations against a Python semantic oracle and alternates documents through
both three-step runtime cycles. [Sanitized evidence](ASAPP-004-calibration.json)
binds raw result hashes, evaluator/contract/helper hashes and source hashes.
Full raw argv/output and immutable evidence directories remain in the separate
local evaluation workspace.

| Calibration | Passed / total | Accepted |
|---|---:|---|
| Incomplete C#/Python stubs | 0/122 | No |
| Independent reference revision 01 | 0/122 | No: Windows CRLF output |
| Reference revision 02, explicit LF | 122/122 | Yes, executable fixture checks |
| Same reference, expanded large-version matrix | 124/124 | Yes, executable fixture checks |
| Same reference, Python bytecode writes suppressed | 124/124 | Yes, executable fixture checks |
| Python amount coerced through float | 113/122 | No |
| Python label normalized to NFC | 114/122 | No |
| Python unsupported-version check bypassed | 120/122 | No |
| Python core requires absent adapter | 112/122 | No |

All runs reported no environment failures and unchanged candidate sources,
executable artifacts and frozen evidence. Defect variants were separate copies
of revision 02, each with one deliberate Python defect; the C# reference stayed
unchanged. These mutation results establish sensitivity to those defects, not
exhaustive robustness. Reference revision 02 changes only console newline
configuration from revision 01. The original failing runs were retained.

The independently authored reference's own 74 process assertions used text-mode
capture, which hid Windows newline conversion. The external evaluator captures
raw bytes and rejected that output. Both implementations now explicitly emit LF;
the contract was preserved rather than weakening acceptance.

Focused harness review found and verified fixes for noncompact output acceptance
and missing positive `h` unit coverage. A later oracle correction preserves valid
integer tokens beyond Python's configured conversion limit, so a 5,000-digit
schemaVersion is unsupported rather than malformed JSON. The unchanged reference
passed both added runtime checks (124/124). Focused rereview verified token types,
error precedence and the retained 1 MiB input bound. The four mutation rows above
belong to the preserved earlier 122-check corpus; they were not relabeled as
expanded-matrix runs. Ten oracle/evidence regressions passed.
Before controlled interop trials, the Python command now uses `-B` so importing
an authored helper cannot create a bytecode cache and falsely fail source
preservation. A real two-file import regression verifies unchanged trial bytes,
with inherited bytecode-suppression/cache-prefix variables removed for the test.
Eleven interop tests pass; the same reference again passed 124/124 with the new
command. Earlier runs retain their original evaluator hashes and argv.
The broader ASAPP suite now passes 71 tests with one symlink-capability skip
(72 total); that skip belongs to Windows EvidencePack link checks, separately
exercised in the WSL supplement.

Source review of the exact revision-01 Python and C# files found no subprocess,
network, dynamic-import/assembly-loading or adapter-discovery path. Python imports
only json/re/sys; both cores use fixed adapter names and return unavailable after
validation. Reviewed hashes are respectively
`da45684152e0362291122ac2b25f23e30e8bbd68a959186eff24b3b254299e2a` and
`1819b2af9ab27bc99769672ad69262796aec0f4ad9b806472dc1454daf7a7e7f`.
Revision-02 source hashes are recorded in the evidence JSON; parent review of its
diff confirmed only explicit stdout newline configuration. This is source review,
not dynamic proof that no child process or filesystem probe occurred, and not a
review of all runtime dependencies.

Environment: one local Windows host, .NET SDK 10.0.404 and Python 3.14.3. No
packages or adapter installations. Actual host/version strings and executable
hashes are in raw reports. No Linux/macOS, desktop UI, native skill activation,
production shared schema or public compatibility commitment is validated here.

Next gates: human harness/security review, controlled skill comparisons, broader
host evidence and the consolidated maintainer decision package.
