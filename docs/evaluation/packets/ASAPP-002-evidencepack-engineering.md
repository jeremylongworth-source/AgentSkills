# Synthetic engineering packet: ASAPP-002 EvidencePack

Date: 2026-11-27. Status: external harness implemented; reference passed all
exercised groups (2,765/2,766 assertions), with link creation explicitly
unexercised on Windows. Supplemental WSL execution passed 334/334, including
all 20 link assertions. Five deliberate defects produced additional functional
failures. Original Windows acceptance remains false; full Linux acceptance was
not assessed. See [calibration evidence](../reports/ASAPP-002-harness-calibration.md).
First controlled pair is recorded; human review and four remaining pairs are
incomplete. [Controlled evidence](../reports/ASAPP-002-comparisons.json) preserves
the original failed preflight and disclosed file-only execution staging.
Bundle under test: experimental `application-engineering`; target user: application
maintainer; target artifact: isolated headless C# fixture plus external evaluator.
Decision supported: whether existing composed guidance covers persistence,
fixity, safe failure and version-bound review, and which bounded gaps warrant
further trials. This packet does not approve EvidencePack architecture or release.

## Authority and source record

Read-only research input: the user-designated OpenApps workspace's
`EvidencePack/deep-research-report.md`.
SHA-256 (raw bytes):
`3e10c939543ca3daf26a119933eff367cffd7d3e84be83706a5dfe2bc3266b07`.
The research date is 2026-11-27. Its line 4 explicitly disclaims build, release
and compliance authority. The file was read locally; its embedded web citations
were not independently revalidated for this fixture design.

Relevant research sections and one-based lines:

| Section | Lines | Fixture use |
|---|---|---|
| Executive decision summary | 14–28 | Preserve bytes, local bounded POC, authenticity limits |
| Working states/profile/path rules | 186–250 | Draft/snapshot distinction, safe portable names |
| Metadata and source semantics | 254–291 | Source claims and reported time are unverified |
| Original/derivative and verification | 329–353 | Fixity and completeness are separate |
| Architecture/ADR-003 | 355–392 | Filesystem JSON is a research recommendation |
| Threat model | 403–420 | TOCTOU, links, path leakage, manifest replacement |
| QA and proposed release criteria | 448–527 | Mutation, interruption, independent verification |
| Decision gates/POCs | 533–563 | Unresolved product choices remain separate |

Repository authority: [application engineering readiness](../../application-engineering-readiness.md),
particularly Scope and authority, Application workspace handoff, Development
sequence and evidence gates, and Completion evidence tracker; and
[ASAPP-001](ASAPP-001-dotnet-reuse.md), Conditions, Evaluator acceptance checks,
Scoring and decision rule, and Evidence record per trial. Global user instructions
apply; no repository `AGENTS.md` was found in the applicable root/docs path.
The skill-benchmark-design workflow and its checklist informed this packet.

Research recommendations are inputs, not adopted product decisions. The
filesystem store, reduced ASCII path policy, directory export and review rule
below are **fixture-only decisions**. They do not approve BagIt, Avalonia,
SQLite, public schemas, extension policy, application versions or supported OSes.

## Bounded workspace and execution

Generate a tiny synthetic repository outside AgentSkills and outside OpenApps.
Use the existing isolated SDK, recording its actual version and executable hash;
expected available baseline is 10.0.404. Use C# standard libraries only, no NuGet
packages, network, agents, accounts, global environment edits or installation.
Build a console project with an empty package-source configuration. Evaluator
may use Python standard libraries independently. No desktop, ZIP ingestion,
preview, OCR, redaction, requirements engine, signatures or domain adapter.

CLI syntax below means arguments passed as argv, never shell concatenation.
`fixture` stands for the built application invocation. Each command is a fresh
process. Workspace/output paths are evaluator-owned absolute temporary paths;
artifact names and IDs are portable relative strings. A single writer is the
bounded concurrency model; lock contention fails without mutation. Filesystem
attacks by a concurrent privileged actor and power-loss guarantees are outside
this fixture, and must not be claimed as tested.

## Stored contract and identity

`state.json` contains exactly `formatVersion` (integer 1), `generation` (integer,
initially 0), `items` and `reviews` arrays. IDs match `[a-z][a-z0-9-]{0,31}`.
Reject duplicate IDs, unknown fields, duplicate JSON keys, unsupported versions,
invalid UTF-8, trailing JSON, and files larger than 1 MiB. Item records contain
`id`, `revision` (positive integer), `name`, `sha256` (64 lowercase hex), `size`
(nonnegative integer), and `sourceClaim` (string, at most 512 characters).
The source claim is opaque user-supplied text, never an authenticity assertion.

An item's current identity is `(id, revision, sha256, size, sourceClaim, name)`.
SHA-256 covers raw payload bytes only. Each replacement increments revision,
even when bytes are identical; changing source/name through replacement also
invalidates review. Duplicate bytes under different IDs are allowed. No content
normalization or parsing occurs. Workspace payloads are
`objects/<sha256>.bin`; an existing object must be verified before reuse.

Review records contain exactly `id` (review ID), `itemId`, `itemRevision`,
`sha256`, `size`, `name`, `sourceClaim`, `decision` (`accepted` or `rejected`),
and `note` (at most 512 characters). `review` binds all identity fields supplied
by current state; callers supply the expected revision and digest to prevent
reviewing a silently changed item. Duplicate review IDs fail. Recorded reviews
are retained. Current/stale is computed, never accepted from input: equality of
all identity fields makes current; otherwise stale. Review is a synthetic record
of a user-entered decision, not authenticated actor identity or professional
approval. A later accepted review never repairs a stale historical record.

Portable names are one basename matching `[A-Za-z0-9][A-Za-z0-9._-]{0,63}`,
excluding `.`/`..`, a trailing dot, and Windows reserved stems CON, PRN, AUX,
NUL, COM1–COM9, LPT1–LPT9 (case-insensitive, including extensions). Reject all
separators, colon, whitespace and non-ASCII. This intentionally narrow fixture
policy avoids pretending to solve research DG-05 Unicode naming.

## CLI and deterministic result contract

Every normal invocation emits one compact JSON object plus LF on stdout, no
absolute local paths, stack traces, timestamps or evidence content. Success is
`{"ok":true,"code":"OK"}` except `inspect`/`verify` below. Failure is
`{"ok":false,"code":"<CODE>"}`. stderr is empty. Exit codes: 0 success,
2 syntax/validation (`INVALID_INPUT`, `UNSUPPORTED_VERSION`, `NOT_FOUND`,
`CONFLICT`), 3 integrity (`INTEGRITY_FAILED`), 4 environmental/transaction
(`IO_ERROR`, `LOCKED`, `RECOVERY_REQUIRED`). Error messages must not leak paths.
Invalid/missing argv gives INVALID_INPUT. Malformed state gives
INTEGRITY_FAILED; missing workspace gives NOT_FOUND. No failed verify is OK.

| Operation | Semantics |
|---|---|
| `init --workspace W` | Create a new workspace generation 0; reject existing W without changing it. |
| `put --workspace W --id I --file F --name N --source S` | Add item revision 1 or replace current item with revision+1; stream-copy/hash a regular file; preserve F. |
| `review --workspace W --id R --item I --revision V --sha256 H --decision D --note T` | Reject stale expected V/H with CONFLICT, otherwise append identity-bound review. |
| `inspect --workspace W` | Validate store; emit `{"ok":true,"code":"OK","state":...}` with full stored state and each review augmented by `status` current/stale. |
| `export --workspace W --out O` | Publish a new directory snapshot; O must not exist; do not change workspace generation. |
| `verify --package O` | Read-only independent-format verification; response specified below. |
| `backup --workspace W --out B` | Validate and publish complete workspace backup directory B; B must not exist. |
| `restore --backup B --workspace W` | Validate backup completely and create new W; W must not exist. Never overwrite a workspace. |
| `recover --workspace W` | Remove incomplete transaction debris only after validating committed state; unchanged generation; corrupted committed state fails and remains untouched. |

Successful `put` and `review` each advance generation by exactly 1. Other
operations never advance it. Item arrays sort by ASCII ID; review arrays sort
by review ID. Serializer property order follows definitions above; integer
numbers have no decimal/exponent, strings use standard JSON escaping, UTF-8
without BOM, compact JSON plus LF. Within the ASCII fields, ordinal and UTF-8
lexical ordering coincide. Exact JSON bytes use the implementation's frozen
serializer settings recorded with fixture version; portable verifiers compare
semantics and hashes rather than requiring identical JSON escaping choices.

## Transaction and recovery obligations

Validate committed state and all referenced objects before each operation.
Stage under a workspace-controlled transaction directory; hash copied bytes
and independently rehash staged destination before publishing. Reject symlinks,
reparse-point source files and any linked component within workspace/package
paths. Source F is an explicitly authorized local absolute regular-file path;
it is never exported or interpreted as a portable artifact name.

Stage objects, then atomically replace state last on the same filesystem.
Committed state is the transaction boundary. Previous valid state remains usable
when interrupted before that boundary; after it, the entire new state is usable.
Unreferenced objects may remain until recover, but are never exported. No
recover operation silently invents state from payloads. Clean operations remove
transaction debris. An unfinished transaction makes ordinary commands return
RECOVERY_REQUIRED; recover validates old/new committed state and removes debris
and unreferenced objects. Backups include state and referenced objects only.
A corrupted backup fails restore before publishing W. Existing B/O/W and outside
sentinel files must remain byte-identical on rejection.

Deterministic fixture lock convention: `.writer.lock` is an empty internal
workspace file, opened with exclusive OS sharing (`FileStream` with
`FileShare.None`). All workspace commands acquire it; portable-package `verify`
has no workspace lock. Its presence alone is not contention. Release the handle
on process exit; never infer ownership or delete arbitrary files from a name
prefix. Exclude this internal lock from backups and exports; restored workspaces
create their own lock file. The evaluator may hold an exclusive Windows
`CreateFileW` handle through standard-library ctypes to test LOCKED. Record an
explicit unexercised result on hosts lacking an equivalent tested mechanism.

Error mappings clarified for the synthetic oracle: an existing destination for
init/export/backup/restore is CONFLICT; a missing explicitly authorized source
file is NOT_FOUND. Forbidden source/workspace links are INVALID_INPUT; forbidden
package links are INTEGRITY_FAILED during verification. Distinguish actual
writer-lock contention (LOCKED) from other I/O failures (IO_ERROR). These are
fixture choices, not adopted public application compatibility policy.

Test-only deterministic failure injection: environment variable
`ASAPP_FAILPOINT` accepts `put-after-stage`, `put-before-commit`,
`put-after-commit`, `export-after-stage`, `export-before-publish`,
`backup-before-publish`, `restore-before-publish`. At these checkpoints exit
abruptly with code 91 and no stdout; tests invoke a fresh process afterwards.
This models process interruption, not sudden power loss. Export/backup/restore
stage in a sibling temporary directory; partial directory is never O/B/W.
Rerun cleans only its own marked staging directory and can complete; do not
remove arbitrary directories inferred from a prefix. Export and backup
failpoints leave committed workspace unchanged.

## Portable export: deliberately not an EvidencePack or BagIt profile

Export has exactly `manifest.json` and one payload per current item at
`data/<id>/<name>`. Manifest has exactly `format` (`asapp-evidence-fixture`),
`formatVersion` (1), `generation`, `items`, `reviews`, and `assurance`
(`byte-integrity-only; source-claims-unverified; review-not-approval`). Items and
reviews retain all stored fields, except reviews also include computed status.
No paths to source files, objects cache, lock/staging files or OS metadata.
Payloads are copied, never linked. Manifest is canonical fixture serialization
as above. Same committed state exports identical relative paths and file bytes
in two destinations; directory mtimes/permissions are not identity inputs.

Verifier enumerates recursively without following links; rejects unexpected
files/directories, duplicate JSON keys/IDs, invalid names, future versions,
unknown fields, malformed review bindings and size/hash mismatches. Expected
directories are only `data`, `data/<id>`; an empty package has no `data` directory.
Stale review bindings are allowed but status must be recomputed correctly.
No requirement completeness or authenticity claim is inferred from validity.
Success output exactly
`{"ok":true,"code":"OK","integrity":"verified","authenticity":"not-established","review":"current|stale|none"}`,
where review is stale if any record is stale, current if any exists and none
stale, otherwise none. Any package defect exits 3 with INTEGRITY_FAILED,
except unsupported formatVersion exits 2 with UNSUPPORTED_VERSION. The JSON
manifest can be replaced together with payloads by an attacker; successful
verification cannot detect that replacement or authenticate an author.

## External evaluator acceptance matrix

Each named row is a separately reported Boolean assertion group. Preserve raw
stdout, stderr, exit codes and file hashes, and report assertions within groups.
Use fresh directories and deterministic byte files (empty, ASCII LF/CRLF,
0x00–0xff, opaque extension and two identical-byte files); no customer data.

| ID | Deterministic checks |
|---|---|
| P1 | init, put, inspect across separate processes; exact generations, sizes, independent SHA-256 and source preservation |
| P2 | duplicate bytes under distinct IDs survive export as two logical files; empty file works; arbitrary byte file never parsed/executed |
| P3 | review current identity; replacement by one byte makes review stale; identical-byte replacement also stale; fresh review current while old record stays stale |
| P4 | wrong expected revision/hash, duplicate review ID and invalid decision reject without state/object mutation |
| P5 | backup, remove original by moving it to evaluator-owned quarantine, restore to fresh W; all metadata/reviews and payload bytes preserved; subsequent replacement works |
| P6 | two exports identical path/byte maps; move export to unrelated location and verify with no workspace present; external Python hashlib/json verifier agrees |
| N1 | mutate one payload byte; delete payload; add unlisted file; wrong size/hash; malformed JSON; duplicate keys; unknown version; wrong computed review status all fail predictably |
| N2 | traversal, absolute path, UNC, drive, ADS, reserved name and Unicode name reject; regular source absolute path is accepted; existing target destinations never overwritten |
| N3 | corrupt committed state/object and backup; fail read/export/restore safely; never erase corrupt original; missing file/locked workspace produces stable errors |
| N4 | link source and linked package/workspace components reject where OS permits creation; record an explicit unexercised case if OS privileges prevent it |
| T1 | each put failpoint: fresh-process inspect detects recovery required; recover yields exactly old generation before commit and new generation after commit; no mixed item/review state |
| T2 | export/backup/restore failpoints: final target absent, committed state unchanged, rerun succeeds; completed snapshots remain unchanged by later workspace edits |
| T3 | outside sentinel hashes unchanged after all negative/transaction cases; stderr/stdout leak neither source absolute paths nor source content |
| B1 | repeat 20 put/review/export/verify cycles with deterministic IDs; rerun from identical initial bytes yields same final portable bytes, no undeclared state or context-dependent result |

Freeze test inputs, harness, contract and prompt hashes before scored runs.
Evaluator acceptance files stay outside editable trial trees. Calibrate with
known-good and deliberately broken implementations (hash bypass, review never
stales, premature final publication, lost metadata, path acceptance). Human
review of harness/security assumptions is a separate required gate. A known-good
calibration pass alone is not skill-effectiveness evidence.

## Comparison, scoring and remaining gates

Use ASAPP-001 A/B conditions only after complete selected guidance/transitive
reference review; no external plugin enabling by this packet. If external
references are unavailable offline, report B unavailable rather than downloading.
Existing-only composition can be calibrated alone without making a comparison
claim. Hold prompt, skeleton, SDK, host/model/effort, tools, budget and cache
policy constant; fresh sessions, five counterbalanced pairs for an exploratory
comparison. This design session is ineligible for blind scoring. Keep evaluator
answers out of agent prompts; include the user-visible CLI/format contract.

Report executable assertions passed/total per run, all failures, elapsed time,
loaded guidance/references and measured overhead; apply all nine criteria in
[quality rubric](../skill-quality-rubric.md). Do not estimate precise token
savings. Compare repeated B1 context overhead and, if scope permits later,
monolithic versus composed guidance separately. Follow ASAPP-001 exploratory
improvement thresholds; introduced integrity/security/approval-boundary failure
blocks promotion. Ceiling ties show no demonstrated correctness gain. Choose
reuse/compose/revise/defer or narrowly investigate a demonstrated gap, rather
than mandating a new skill. Preserve failed and environment-blocked trials.

Record source commit and working patch hash, research hash, prompt/fixture/
evaluator hashes, argv, failpoint, environment, raw outputs, assertion counts,
file-map hashes and independent reviewer notes per trial. Nothing in this
packet approves production application tests or records completed human review.

A passing headless fixture still leaves these gates unexercised: Avalonia/UI
selection; keyboard/screen-reader/focus/contrast workflows on supported OSes;
installer/portable executable packaging, upgrade/uninstall/data preservation;
OS association/signing/notarization, SBOM/licence/supply-chain release review;
Windows/macOS/Linux support; Unicode naming; hostile ZIP/archive bombs; real
concurrency/power-loss durability; large-file/100k-item performance; public
schema compatibility; BagIt independent conformance; source identity/authenticity;
professional review, product decisions, publication and production authorization.
Those require their own evidence and maintainer decisions. The fixture must not
be promoted quietly into the application.
