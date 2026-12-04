[CmdletBinding()]
param(
    [string]$Repository = $env:KUROPET_REPOSITORY,
    [string]$Tag,
    [switch]$NoLaunch,
    [switch]$AllowDependencies,
    [switch]$AcceptUnsignedBeta
)
$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT') { throw 'This installer needs Windows 10 or 11.' }
. (Join-Path $PSScriptRoot 'scripts/windows-location.ps1')
$nativeArch = if ($env:PROCESSOR_ARCHITEW6432) { $env:PROCESSOR_ARCHITEW6432 } else { $env:PROCESSOR_ARCHITECTURE }
if ($nativeArch -ne 'AMD64') { throw "No tested Windows installer for $nativeArch." }
if ([Environment]::OSVersion.Version.Major -lt 10) { throw 'Windows 10 or 11 is required.' }
if (-not $Repository -and (Get-Command git -ErrorAction SilentlyContinue)) {
    $origin = git -C $PSScriptRoot remote get-url origin 2>$null
    if ($origin -match '^(?:https://github\.com/|git@github\.com:)([\w-]+/KuroPet)(?:\.git)?$') { $Repository = $Matches[1] }
}
if (-not $Repository) { $Repository = '363006242/KuroPet' }
if ($Repository -notmatch '^[a-zA-Z0-9-]+/KuroPet$') { throw 'Pass -Repository OWNER/KuroPet from the project URL.' }
if (-not $Tag) {
    $release = Invoke-RestMethod -Uri "https://api.github.com/repos/$Repository/releases/latest" -UserAgent KuroPetInstaller
    $Tag = $release.tag_name
}
if ($Tag -notmatch '^v[0-9]+\.[0-9]+\.[0-9]+(?:-beta(?:\.[0-9]+)?)?$') { throw 'Expected a release tag, e.g. v0.9.0-beta or v1.0.0.' }
if (Get-Process -Name KuroPet -ErrorAction SilentlyContinue) {
    throw 'Quit KuroPet from the notification tray before installing or updating.'
}

$asset = 'KuroPet-windows-x64-setup.exe'
$base = "https://github.com/$Repository/releases/download/$Tag"
$temp = Join-Path ([IO.Path]::GetTempPath()) "kuropet-$([Guid]::NewGuid())"
New-Item -ItemType Directory -Path $temp | Out-Null
try {
    $checksumPath = Join-Path $temp 'SHA256SUMS'
    $installer = Join-Path $temp $asset
    Invoke-WebRequest -UseBasicParsing -Uri "$base/SHA256SUMS" -OutFile $checksumPath
    Invoke-WebRequest -UseBasicParsing -Uri "$base/$asset" -OutFile $installer
    $expected = @(Get-Content -LiteralPath $checksumPath | ForEach-Object {
        if ($_ -match ('^([a-fA-F0-9]{64})\s+' + [regex]::Escape($asset) + '$')) { $Matches[1] }
    })
    if ($expected.Count -ne 1 -or (Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash -ine $expected[0]) {
        throw 'Missing or mismatched SHA-256 checksum. Download again from GitHub Releases.'
    }
    $signature = Get-AuthenticodeSignature -LiteralPath $installer
    $unsigned = $signature.Status -ne 'Valid'
    if ($unsigned -and -not ($AcceptUnsignedBeta -and $signature.Status -eq 'NotSigned' -and
        $Tag -match '-beta' -and $Repository -eq '363006242/KuroPet')) {
        throw "Authenticode status: $($signature.Status). Stable packages require a valid signature. Ask the user before an explicitly selected unsigned Beta."
    }

    $webViewInstalled = $false
    foreach ($root in @(
        'HKLM:\SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients',
        'HKLM:\SOFTWARE\Microsoft\EdgeUpdate\Clients',
        'HKCU:\SOFTWARE\Microsoft\EdgeUpdate\Clients'
    )) {
        if (Get-ChildItem -Path $root -ErrorAction SilentlyContinue | ForEach-Object { Get-ItemProperty -LiteralPath $_.PSPath } |
            Where-Object { $_.name -eq 'Microsoft Edge WebView2 Runtime' -and $_.pv -and $_.pv -ne '0.0.0.0' }) {
            $webViewInstalled = $true
            break
        }
    }
    if (-not $webViewInstalled -and -not $AllowDependencies) {
        throw 'Microsoft Edge WebView2 Runtime is missing. Ask the user whether the official Microsoft dependency may be installed, then retry with -AllowDependencies.'
    }
    if (-not $webViewInstalled) {
        Write-Host 'The KuroPet installer will use the Microsoft WebView2 bootstrapper. Approve a Windows prompt only if its publisher and action are expected.'
    }
    $installed = if ($unsigned) {
        Start-Process -FilePath $installer -PassThru -Wait
    } else {
        Start-Process -FilePath $installer -ArgumentList '/S' -PassThru -Wait
    }
    if ($installed.ExitCode -ne 0) { throw "Installer exited with code $($installed.ExitCode). Run diagnose.ps1." }
    $exe = Join-Path (Get-KuroPetInstallDir) 'KuroPet.exe'
    if (-not (Test-Path -LiteralPath $exe -PathType Leaf)) { throw 'Installed executable was not found. Run diagnose.ps1.' }
    if (-not $NoLaunch) {
        $app = Start-Process -FilePath $exe -PassThru
        Start-Sleep -Seconds 3
        $app.Refresh()
        if ($app.HasExited -and -not (Get-Process -Name KuroPet -ErrorAction SilentlyContinue)) {
            throw 'KuroPet exited at startup. Run diagnose.ps1.'
        }
        Write-Host 'KuroPet is running. Use the tray menu or pet appearance → Dogs.'
    }
    Write-Host "Installed KuroPet $Tag."
} finally {
    Remove-Item -LiteralPath $temp -Recurse -Force
}
