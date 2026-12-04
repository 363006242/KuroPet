[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT') { throw 'This uninstaller needs Windows.' }
. (Join-Path $PSScriptRoot 'scripts/windows-location.ps1')
if (Get-Process -Name KuroPet -ErrorAction SilentlyContinue) { throw 'Quit KuroPet from its tray menu first.' }
$file = Join-Path (Get-KuroPetInstallDir) 'uninstall.exe'
if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { Write-Host 'KuroPet was not found in the current-user install path.'; return }
# Use the application's registered interactive uninstaller and keep the user's data unless selected there.
$run = Start-Process -FilePath $file -PassThru -Wait
if ($run.ExitCode -ne 0) { throw "KuroPet uninstall exited with code $($run.ExitCode)." }
