param(
  [string]$RepoRoot = '',
  [string]$Validator = ''
)

$ErrorActionPreference = 'Stop'

if ([string]::IsNullOrWhiteSpace($RepoRoot)) {
  $scriptDir = if ($PSScriptRoot) { $PSScriptRoot } else { Split-Path -Parent $MyInvocation.MyCommand.Path }
  $RepoRoot = (Resolve-Path (Join-Path $scriptDir '..')).Path
}

if ([string]::IsNullOrWhiteSpace($Validator)) {
  $homeDir = if ($env:USERPROFILE) { $env:USERPROFILE } else { $HOME }
  $Validator = Join-Path $homeDir '.codex/skills/.system/skill-creator/scripts/quick_validate.py'
}

$skillsDir = Join-Path $RepoRoot 'skills'
$skills = Get-ChildItem -Path $skillsDir -Directory | Sort-Object Name

if (Test-Path $Validator) {
  foreach ($skill in $skills) {
    python $Validator $skill.FullName | Out-Null
    if ($LASTEXITCODE -ne 0) {
      throw "External skill validation failed for $($skill.Name) (exit code $LASTEXITCODE)."
    }
  }
} else {
  Write-Host "External skill validator not found; using repo-local skill checks."
}

foreach ($name in @('validate-skill-files.py', 'validate-skillsets.py', 'validate-scenarios.py', 'validate-docs.py')) {
  python (Join-Path $RepoRoot "scripts/$name") --repo-root $RepoRoot
  if ($LASTEXITCODE -ne 0) {
    throw "$name failed (exit code $LASTEXITCODE)."
  }
}
