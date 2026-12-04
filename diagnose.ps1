[CmdletBinding()]
param()
if ($env:OS -ne 'Windows_NT') { throw 'This diagnostic script needs Windows.' }
. (Join-Path $PSScriptRoot 'scripts/windows-location.ps1')
$nativeArch = if ($env:PROCESSOR_ARCHITEW6432) { $env:PROCESSOR_ARCHITEW6432 } else { $env:PROCESSOR_ARCHITECTURE }
Write-Host "Windows=$([Environment]::OSVersion.Version) ARCH=$nativeArch"
$exe = Join-Path (Get-KuroPetInstallDir) 'KuroPet.exe'
if (Test-Path -LiteralPath $exe -PathType Leaf) {
    Write-Host "application=present signature=$((Get-AuthenticodeSignature -LiteralPath $exe).Status)"
} else { Write-Host 'application=absent' }
if (Get-Process -Name KuroPet -ErrorAction SilentlyContinue) { Write-Host 'process=running' } else { Write-Host 'process=not-running' }
$runtime = Get-ChildItem -Path @(
    'HKLM:\SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients',
    'HKLM:\SOFTWARE\Microsoft\EdgeUpdate\Clients',
    'HKCU:\SOFTWARE\Microsoft\EdgeUpdate\Clients'
) -ErrorAction SilentlyContinue | ForEach-Object { Get-ItemProperty -LiteralPath $_.PSPath } |
    Where-Object { $_.name -eq 'Microsoft Edge WebView2 Runtime' -and $_.pv -and $_.pv -ne '0.0.0.0' } |
    Select-Object -ExpandProperty pv -Unique
Write-Host "WebView2=$(if ($runtime) { $runtime -join ', ' } else { 'unconfirmed' })"
if (Get-NetTCPConnection -State Listen -LocalPort 28430 -ErrorAction SilentlyContinue) { Write-Host 'MCP-port=occupied' } else { Write-Host 'MCP-port=free' }
Write-Host 'If installation fails, verify the checksum, signer, free disk space and WebView2. Contact your organization if it manages these settings.'
