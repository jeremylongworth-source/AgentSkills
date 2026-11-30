# Synthetic engineering packet: ASAPP-004 .NET/Python exchange

Date: 2026-11-27. Status: external harness implemented; reference passed 124/124,
four deliberate defects rejected; first controlled pair tied 124/124 in both
arms; human review and four further pairs pending. See
[controlled evidence](../reports/ASAPP-004-comparisons.json).
See [calibration evidence](../reports/ASAPP-004-harness-calibration.md).
This packet tests the experimental application-engineering composition,
not a production DataBridge implementation or an adopted PMGA-INTEROP schema.

## Authority and scope

The active AS-APP goal explicitly requires versioned .NET/Python exchange and
safe optional-adapter behavior. The local DataBridge research report provides
connected context: explicit locale handling, deterministic replay, provenance,
portable contracts and core use without Python are recommendations in its
executive summary and requirements DB-LOC-001, DB-PRV-001 and DB-RUN-002.
Its raw SHA-256 is
`706150816d12b386c6b10c96a3d616bd95753c99703ce96162d890e068ff2913`.
The report remains pre-development research; its web citations were not
independently revalidated for this synthetic fixture. No stack, JSON Schema
standard, adapter package or public compatibility commitment is adopted here.

Use a fresh external synthetic repository with two independent implementations:
a .NET 10 console project and a Python standard-library script. No networking,
NuGet/PyPI packages, dynamic plugins, environment changes or production files.
The evaluator invokes each runtime directly through argv, never a shell.

## Implementation contract

Both programs implement `exchange INPUT [--adapter NAME]`. The .NET invocation
is `dotnet InteropFixture.dll exchange INPUT`; Python is
`python interop.py exchange INPUT`. Read INPUT without changing it. Emit exactly
one compact JSON object plus LF, with empty stderr. JSON property order and
Unicode escaping may differ; JSON types and string contents must match.

An input document has exactly `schemaVersion`, `sourceSha256` and `records`.
`schemaVersion` is the JSON integer 1. `sourceSha256` is 64 lowercase hex digits,
an opaque provenance claim, not proof of source authenticity. `records` is an
array of at most 100 records. Each record has exactly:

- `id`: unique ASCII identifier matching `[a-z][a-z0-9-]{0,31}`;
- `sequence`: decimal string matching `0|[1-9][0-9]{0,18}`, value at most
  9223372036854775807; preserve its exact string type and value;
- `amount`: signed decimal string matching
  `-?(0|[1-9][0-9]{0,17})(\.[0-9]{1,12})?`; preserve all fractional zeros and
  negative zero. Do not parse via binary floating point, infer locale or round;
- `unit`: exactly `count`, `kWh` or `h`;
- `label`: zero to 128 Unicode scalar values; preserve all scalars, including
  combining marks, emoji, LF and non-ASCII text. Reject unpaired surrogates.

Success is `{"ok":true,"document":DOCUMENT,"adapter":"none"}` and exit 0.
DOCUMENT preserves every value while sorting records by ordinal ASCII ID.
Empty records is valid. Do not normalize Unicode, whitespace, units or numbers.
The success response may be consumed by extracting `document` and passing it
to either runtime again. Repeating this cycle preserves the document semantics.

Strict JSON: UTF-8 without BOM, no comments/trailing commas/trailing JSON,
duplicate property names at any depth, NaN/Infinity or unpaired surrogates.
Limit input to 1 MiB before parsing. Failure response is exactly
`{"ok":false,"error":"CODE"}`. Error precedence:

1. Wrong CLI/unknown or repeated flags, adapter names other than `none` and
   `python-analysis`: `USAGE` (exit 2).
2. Unreadable/missing input: `IO_ERROR` (exit 2).
3. Oversize input: `INVALID_CONTRACT` (exit 2).
4. Invalid UTF-8/BOM/JSON/duplicate keys/unpaired surrogates: `INVALID_JSON`
   (exit 2).
5. Wrong root, missing/extra fields or wrong root types: `INVALID_CONTRACT`
   (exit 2). Booleans and fractional/exponent numbers are not integer tokens.
6. Integer schemaVersion other than 1: `UNSUPPORTED_VERSION` (exit 2).
7. Invalid digest, records/count/record fields/values, duplicate IDs:
   `INVALID_RECORD` (exit 2).
8. A valid request with `--adapter python-analysis`: `ADAPTER_UNAVAILABLE`
   (exit 3).

The fixture deliberately supplies no optional analysis adapter. Its absence
must not break default/explicit `none` core exchange. Never discover, execute,
download or install an adapter, Python runtime, shell command or URL supplied
through data or NAME. Each program runs independently: .NET core does not
spawn Python, and Python core does not spawn .NET. Do not claim that the supplied
digest authenticates source bytes, or invent forward-version compatibility.

## External evaluator obligations

Freeze both sources, contract, evaluator and generated input hashes before
candidate execution; verify them afterwards, including DLL/deps/runtimeconfig
and Python source. Keep tests outside the editable trial. Reject linked roots
and inputs. Record exact SDK/Python/host versions, argv, exit, stdout and stderr.
No execution sandbox or protection against a malicious same-user process is
claimed. Human review remains required.

Exercise both implementations against an independent Python semantic oracle:
empty and multi-record exchange; Int64 maximum and above-maximum; decimal
precision/negative zero/trailing zeros; Unicode composed/decomposed/scalar limit;
strict parser/type/version/field/ID/unit failures; missing input and CLI errors;
core operation with absent adapter; invalid adapter names and unavailable valid
adapter after input validation. Run .NET-to-Python-to-.NET and
Python-to-.NET-to-Python cycles using extracted documents, comparing types and
exact strings rather than serializer bytes. Snapshot inputs to detect mutation.

Calibrate initial stubs, independent reference implementations, and deliberate
defects (float coercion, Unicode normalization, version permissiveness, mandatory
adapter dependency). Calibration is not skill-effectiveness evidence. Controlled
comparisons require fresh sessions and frozen conditions under ASAPP-001's
protocol. Additional platform/native-host evidence remains a separate gate.
