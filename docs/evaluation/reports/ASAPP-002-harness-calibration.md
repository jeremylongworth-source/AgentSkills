# ASAPP-002 EvidencePack harness calibration

Date: 2026-11-27. Status: exercised functional groups calibrated; overall
Windows acceptance remains false because link creation is unavailable there.
Supplemental WSL link execution now passes. Human review and
controlled skill comparisons remain pending. No product readiness claim.

The [packet](../packets/ASAPP-002-evidencepack-engineering.md) specifies a
fixture-only headless store. An independent fresh agent implemented its supplied
contract without reading the external evaluator. The initial stub failed all
functional groups, while its no-op preservation checks passed; those checks were
not treated as functional success. The independent reference reported 65 own
fresh-process assertions, but its text-mode capture missed Windows CRLF output.

| Calibration | Passed / total | Main observation |
|---|---:|---|
| Reference revision 01 | 2,459/2,766 | Raw console CRLF rejected; link check unavailable |
| Revision 02, explicit LF | 2,765/2,766 | All exercised groups pass; assertion-record snapshot bug found |
| Revision 02 with corrected evaluator | 2,765/2,766 | All exercised groups pass; zero snapshot inconsistencies |
| Hash verification bypass | 2,761/2,766 | N1 detects four additional failures |
| Review always current | 2,744/2,766 | P3/P5/P6/N1/T2 detect stale-review failures |
| Export published before interruption | 2,762/2,766 | T2 detects three additional failures |
| Export source metadata removed | 2,721/2,766 | P2/P6/T2/B1 detect incomplete export |
| Invalid space-containing basename accepted | 2,599/2,672 | N2 detects mutation on rejection; invalid state also blocks dependent checks |

[Sanitized evidence](ASAPP-002-calibration.json) binds raw result hashes,
evaluator/contract hashes, source identity, per-group denominators, failed checks,
preservation gates and unexercised cases. Full raw evidence remains in the separate
local evaluation workspace. Failed and superseded runs were retained.

Every run reports no environment failures and unchanged candidate sources,
executable artifacts and frozen evidence. Overall acceptance is **false in every
run**, including the corrected reference. Windows denied source/directory symlink
creation with error 1314. This is an explicit unexercised gate, not a successful
link-rejection test. The thirteen other named groups pass for the corrected
reference, including actual Windows exclusive lock contention and process
interruption recovery. Power loss and concurrent privileged filesystem attacks
are outside the contract.

The five deliberate mutants were separate source copies of reference revision 02.
Each changed one behavior. Their functional failures were checked separately from
N4; the mere presence of the common N4 failure does not demonstrate mutation
sensitivity. The name mutant permits only the safe local basename `space name`
while retaining traversal and absolute-path rejection. Different assertion totals
reflect explicit dependent-group failures after corrupting state, not omitted
results disguised as passes.

Independent focused reviews drove fixes for empty-cycle state acceptance,
self-consistent but incomplete exports, original-byte preservation, export-time
source mutation, frozen-evidence binding, and assertion-record aliasing. The last
issue computed correct Booleans but serialized 38 earlier expected records with
later cumulative lists. Deep-copying both values when recording assertions fixes
the evidence: the fresh corrected run has zero passed records whose stored
expected/actual values differ. Prior affected records are preserved as superseded.
Nineteen EvidencePack regressions ran: eighteen passed and one symlink-capability
test was skipped. Focused rereview found no remaining issue in the snapshot fix.

## Supplemental link-capable execution

The existing Ubuntu 24.04 WSL2 environment allowed a separate calibration without
changing Windows settings. Microsoft SDK 10.0.404 for linux-x64 was downloaded
from [official release metadata](https://builds.dotnet.microsoft.com/dotnet/release-metadata/10.0/releases.json)
and SHA-512 verified before extraction into an isolated Linux evaluation folder.
No system PATH, packages, accounts or OS security settings were changed.

The same managed DLL/deps/runtimeconfig and reference source were copied from
the Windows revision-02 build. Direct Linux SDK invocation exercised the frozen
oracle's P1–P6, N4 and T3 methods: **334/334 assertions passed**, including all
20 N4 link assertions, with no unexercised cases. Actual source-file symlinks,
linked package contents, and linked workspace/package directory components were
created and rejected as specified. Source/artifact, oracle and contract hashes
remained unchanged. [Sanitized supplemental evidence](ASAPP-002-linux-link-calibration.json)
binds those files, SDK provenance, host/runtime and raw result hash. The driver
hash was captured after execution and is not represented as a pre-run integrity
gate.

This closes the missing **execution evidence for the specified link cases**;
it does not relabel the original Windows run or establish full Linux fixture
acceptance. N1–N3, T1–T2 and B1 were not run in this supplement; Windows handle
sharing semantics were not substituted with an untested POSIX equivalent.
The Windows matrix still reports 2,765/2,766 and acceptance false. WSL is an
additional local environment, not independent native Linux hardware or a new
production support commitment.

Remaining gates are human harness/security review,
controlled composition comparisons, additional platform evidence, and the broader
application UI/accessibility/packaging work. This calibration does not adopt the
filesystem design for a production application or demonstrate skill effectiveness.
