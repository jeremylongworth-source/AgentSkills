param(
  [Parameter(Mandatory = $true)][string]$ExpectedAccount,
  [string]$RepoRoot = '.'
)

$ErrorActionPreference = 'Stop'
if ($ExpectedAccount -notmatch '^[A-Za-z0-9][A-Za-z0-9-]{0,38}$') {
  throw 'Invalid expected GitHub account.'
}
$path = Join-Path $RepoRoot '.github/FUNDING.yml'
if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
  throw 'Missing .github/FUNDING.yml.'
}
# Enforce the documented canonical scalar form. Other funding keys are allowed.
$lines = @(Get-Content -LiteralPath $path)
$entries = @($lines | Where-Object { $_ -cmatch '^github\s*:' })
$expected = '^github:\s+' + [regex]::Escape($ExpectedAccount) + '\s*$'
if ($entries.Count -ne 1 -or $entries[0] -cnotmatch $expected) {
  throw "Expected exactly one canonical github: $ExpectedAccount funding entry."
}
Write-Host "ok: canonical GitHub funding entry ($ExpectedAccount)"
