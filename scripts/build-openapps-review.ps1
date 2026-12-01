[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$OutputDirectory,
    [Parameter(Mandatory)][ValidateNotNullOrEmpty()][string]$OpenAppsRoot,
    [switch]$PublicSources,
    [switch]$BundleDesktopRuntime,
    [switch]$Verify
)

$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $OpenAppsRoot -PathType Container)) {
    throw 'OpenAppsRoot must be an existing application workspace directory.'
}
$OpenAppsRoot = (Resolve-Path -LiteralPath $OpenAppsRoot).Path
$outputPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)
if (Test-Path -LiteralPath $outputPath) {
    throw "Choose a new output directory. The path already exists: $outputPath"
}
if ($Verify) {
    if (-not $env:EVIDENCEPACK_BAGIT_SCRIPT -or
        -not (Test-Path -LiteralPath $env:EVIDENCEPACK_BAGIT_SCRIPT -PathType Leaf)) {
        throw 'Set EVIDENCEPACK_BAGIT_SCRIPT to an existing BagIt verifier before using -Verify.'
    }
    $null = Get-Command python -CommandType Application -ErrorAction Stop
}

$products = [ordered]@{
    EvidencePack = 'Dossier'
    CalcBench = 'Quantix'
    DataBridge = 'Flux'
    ReportForge = 'Narrate'
}

function Copy-DesktopRuntimeNotices {
    param([string]$Project, [string]$Package)

    $projectName = [IO.Path]::GetFileNameWithoutExtension($Project)
    $assetsPath = Join-Path (Split-Path -Parent $Project) 'obj/project.assets.json'
    $assets = Get-Content -LiteralPath $assetsPath -Raw | ConvertFrom-Json -AsHashtable
    $deps = Get-Content -LiteralPath (Join-Path $Package "$projectName.deps.json") -Raw | ConvertFrom-Json -AsHashtable
    foreach ($family in 'Microsoft.NETCore.App', 'Microsoft.WindowsDesktop.App') {
        $packName = "$family.Runtime.win-x64"
        $identity = @($deps.libraries.Keys | Where-Object { $_ -like "runtimepack.$packName/*" })
        if ($identity.Count -ne 1) { throw "Could not determine the bundled $family runtime version." }
        $version = $identity[0].Split('/')[1]
        $relativePath = "$($packName.ToLowerInvariant())/$version"
        $pack = $assets.packageFolders.Keys | ForEach-Object { Join-Path $_ $relativePath } |
            Where-Object { Test-Path -LiteralPath $_ -PathType Container } | Select-Object -First 1
        if (-not $pack) { throw "The restored runtime pack was not found: $relativePath" }

        $license = Get-ChildItem -LiteralPath $pack -File |
            Where-Object { $_.Name -in 'LICENSE', 'LICENSE.TXT' } | Select-Object -First 1
        if (-not $license) { throw "The restored runtime pack has no license: $relativePath" }
        $notice = Join-Path $pack 'THIRD-PARTY-NOTICES.TXT'
        if ($family -eq 'Microsoft.NETCore.App' -and -not (Test-Path -LiteralPath $notice -PathType Leaf)) {
            throw "The restored runtime pack has no third-party notices: $relativePath"
        }
        $notices = Join-Path $Package "licenses/$family"
        $null = New-Item -ItemType Directory -Path $notices
        Copy-Item -LiteralPath $license.FullName -Destination $notices
        if (Test-Path -LiteralPath $notice -PathType Leaf) { Copy-Item -LiteralPath $notice -Destination $notices }
        "$family $version"
    }
}

$sampleFiles = @{
    EvidencePack = @('examples/spec.json', 'examples/input.csv')
    CalcBench = @('examples/unit-conversion.json')
    DataBridge = @('examples/profile.json', 'examples/stock.csv')
    ReportForge = @('examples/review/definition.json', 'examples/review/count.json')
}
$runtimeRequirement = if ($BundleDesktopRuntime) {
    'Use Windows x64 with Python 3.11 or later. The .NET Desktop Runtime is included.'
} else {
    'Use Windows with the .NET 10 Desktop Runtime and Python 3.11 or later.'
}
$work = [IO.Directory]::CreateTempSubdirectory('openapps-review-').FullName
$stagingPath = $null
$sourceCommits = [ordered]@{}
try {
    $checksums = foreach ($entry in $products.GetEnumerator()) {
        $brand = $entry.Value
        $repoName = if ($PublicSources) { $brand } else { $entry.Key }
        $repo = Join-Path $OpenAppsRoot $repoName
        $commit = git -C $repo rev-parse --verify HEAD
        if ($LASTEXITCODE -ne 0) { throw "Could not resolve the $brand commit." }
        $sourceCommits[$brand] = $commit
        $archive = Join-Path $work "$brand-source.zip"
        git -C $repo archive --format=zip "--output=$archive" $commit
        if ($LASTEXITCODE -ne 0) { throw "Could not archive $brand." }
        $source = Join-Path $work "$brand-source"
        Expand-Archive -LiteralPath $archive -DestinationPath $source
        $package = Join-Path $work $brand
        $project = Join-Path $source "desktop/$($entry.Key).Desktop.csproj"
        $deployment = if ($BundleDesktopRuntime) { @('-r', 'win-x64', '--self-contained', 'true') }
                      else { @('--self-contained', 'false') }
        dotnet publish $project -c Release @deployment -o $package --nologo --disable-build-servers | Out-Host
        if ($LASTEXITCODE -ne 0) { throw "$brand publish failed." }

        $engine = "$($entry.Key.ToLowerInvariant()).py"
        if ((Get-FileHash "$package/$engine").Hash -ne (Get-FileHash "$source/$engine").Hash) {
            throw "$brand packaged engine differs from its Git snapshot."
        }
        foreach ($file in $sampleFiles[$entry.Key]) {
            $relativePath = if (-not $PublicSources -and $entry.Key -eq 'ReportForge') {
                'examples/' + [IO.Path]::GetFileName($file)
            } else { $file }
            $sample = Join-Path $package $relativePath
            if (-not $PublicSources) {
                $null = New-Item -ItemType Directory -Path (Split-Path -Parent $sample) -Force
                Copy-Item -LiteralPath (Join-Path $source $file) -Destination $sample
            }
            if ((Get-FileHash -LiteralPath $sample).Hash -ne (Get-FileHash -LiteralPath (Join-Path $source $file)).Hash) {
                throw "$brand packaged sample differs from its Git snapshot: $relativePath"
            }
        }
        $appLicense = Join-Path $source 'LICENSE'
        if ($PublicSources -or (Test-Path -LiteralPath $appLicense -PathType Leaf)) {
            Copy-Item -LiteralPath $appLicense -Destination $package
        }
        $runtimePacks = if ($BundleDesktopRuntime) { @(Copy-DesktopRuntimeNotices -Project $project -Package $package) }
        @(
            "PMGate $brand local Windows review build"
            "Source commit $commit"
            if ($BundleDesktopRuntime) {
                "Bundled runtime: $($runtimePacks -join ', ')"
            }
            ''
            'Extract the entire ZIP and keep the files together.'
            $runtimeRequirement
            "Launch $($entry.Key).Desktop.exe from the extracted folder."
            if ($PublicSources) {
                'Press F1 for Help. If needed, use Choose Python to select an installed interpreter.'
                'Choose Load example to open the bundled example.'
            }
            if ($entry.Key -eq 'CalcBench' -and $PublicSources) {
                'Expect 2000 g. Save the record and open it again to verify the result.'
            } elseif ($entry.Key -eq 'CalcBench') {
                'Choose Import request and open examples/unit-conversion.json. Expect 2000 g.'
            }
            if ($entry.Key -eq 'ReportForge') {
                if ($PublicSources) { 'Choose Export HTML, then Verify HTML.' }
                else { 'Open examples/definition.json, choose Export HTML, then Verify HTML.' }
                'The report shows an observed count of 17 items and an unknown expected count.'
                'To customize the title, enter one in New report title, choose Set title, and save a new definition before exporting.'
            }
            if ($entry.Key -eq 'DataBridge') {
                if (-not $PublicSources) { 'Open examples/profile.json as the profile and examples/stock.csv as the source.' }
                'Choose a new job folder, then Map to new job. Expect one accepted and one quarantined record.'
                'In Export to Quantix, use source record 1, allow export from the quarantined job, and choose a new handoff folder.'
                if ($PublicSources) {
                    'Choose Copy exported request path in Flux, then Import copied request in Quantix. Expect a reorder point of 17 items.'
                    'Choose Open handoff folder to find the saved request and lineage.'
                } else {
                    'Choose Copy exported request path and paste it into Import request in Quantix. Expect a reorder point of 17 items.'
                }
            }
            if ($entry.Key -eq 'EvidencePack') {
                'For Create, Verify, and Publish, supply a local BagIt verifier script.'
                if ($PublicSources) {
                    'Choose Pick verifier script to select bagit.py from the BagIt 1.9.0 source ZIP.'
                    'In Create bag, enter a new bag folder and choose Create.'
                } else {
                    'In Create bag, open examples/spec.json as a draft, enter a new bag folder, and choose Create.'
                }
                'Choose Review created bag, then Verify. Expect BagIt and profile checks to pass, the pin to match, and requirements to be complete.'
                'To verify a published copy, choose Publish with a new destination, then choose Review published copy and Verify.'
            }
            'See Source-README.md for the workflow and configuration.'
        ) | Set-Content -LiteralPath "$package/Start here.txt" -Encoding utf8
        Copy-Item -LiteralPath "$source/README.md" -Destination "$package/Source-README.md"
        $zip = "PMGate-$brand-Windows-review.zip"
        Compress-Archive -LiteralPath $package -DestinationPath "$work/$zip"
        "$((Get-FileHash "$work/$zip").Hash.ToLowerInvariant())  $zip"
    }

    $outputParent = [IO.Path]::GetDirectoryName($outputPath)
    $null = [IO.Directory]::CreateDirectory($outputParent)
    $stageName = '.openapps-review-' + [guid]::NewGuid().ToString('N')
    $stagingPath = [IO.Path]::Combine($outputParent, $stageName)
    $null = New-Item -ItemType Directory -Path $stagingPath
    foreach ($entry in $products.GetEnumerator()) {
        Copy-Item -LiteralPath "$work/PMGate-$($entry.Value)-Windows-review.zip" -Destination $stagingPath
    }
    $checksums | Set-Content -LiteralPath "$stagingPath/SHA256SUMS.txt" -Encoding ascii
    $guide = @'
# PMGate Windows review kit

Extract each app ZIP in full and follow its Start here.txt.
Dossier also needs a local BagIt verifier for creating and verifying bags.

1. Quantix. Import the conversion example. Expect 2000 g.
2. Flux. Map the inventory example. Expect one accepted and one
   quarantined record. Export source record 1 and import the exported
   request into Quantix. Expect a 17-item reorder point.
3. Narrate. Open the sample definition, export HTML, and verify the
   export. Expect 17 observed items and an unknown expected count.
4. Dossier. Open the sample draft, create a bag, and verify it. Expect
   BagIt and profile checks to pass and requirements to be complete.

SHA256SUMS.txt lists the expected SHA-256 digest of each app ZIP.
Each app's Start here.txt records its source commit.
'@
    $commitTable = foreach ($entry in $sourceCommits.GetEnumerator()) {
        "| $($entry.Key) | [Review ZIP](PMGate-$($entry.Key)-Windows-review.zip) | $($entry.Value) |"
    }
    @(
        $guide
        ''
        $runtimeRequirement
        ''
        '## Source commits'
        ''
        '| App | Package | Git commit |'
        '|---|---|---|'
        $commitTable
    ) | Set-Content -LiteralPath "$stagingPath/README.md" -Encoding utf8
    if ($Verify) {
        $verifier = Join-Path $PSScriptRoot 'verify-openapps-handoff.py'
        python -B $verifier --review-kit $stagingPath | Out-Host
        if ($LASTEXITCODE -ne 0) { throw 'The staged review kit failed verification.' }
    }
    try {
        [IO.Directory]::Move($stagingPath, $outputPath)
    }
    catch {
        if (Test-Path -LiteralPath $outputPath) {
            throw "Choose a new output directory. The path already exists: $outputPath"
        }
        throw
    }
    $stagingPath = $null
    Write-Output $outputPath
}
finally {
    if ($null -ne $stagingPath -and (Test-Path -LiteralPath $stagingPath -PathType Container)) {
        $resolvedStage = (Resolve-Path -LiteralPath $stagingPath).ProviderPath
        if ($resolvedStage -eq [IO.Path]::Combine($outputParent, $stageName)) {
            Remove-Item -LiteralPath $resolvedStage -Recurse -Force
        }
    }
    # Delete only the private scratch directory allocated by this invocation.
    $tempRoot = [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\') + '\'
    $resolvedWork = (Resolve-Path -LiteralPath $work).ProviderPath
    if ($resolvedWork.StartsWith($tempRoot, [StringComparison]::OrdinalIgnoreCase) -and
        [IO.Path]::GetFileName($resolvedWork).StartsWith('openapps-review-', [StringComparison]::Ordinal)) {
        Remove-Item -LiteralPath $resolvedWork -Recurse -Force
    }
}
