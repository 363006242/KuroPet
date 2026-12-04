[CmdletBinding()]
param(
    [string]$Repository = $env:KUROPET_REPOSITORY,
    [string]$Tag,
    [switch]$NoLaunch,
    [switch]$AllowDependencies,
    [switch]$AcceptUnsignedBeta
)
$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'install.ps1') @PSBoundParameters
