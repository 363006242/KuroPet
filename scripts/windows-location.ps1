function Get-KuroPetInstallDir {
    $key = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('Software\KuroPet\KuroPet')
    if ($key) {
        try {
            $registered = [string]$key.GetValue('')
            if ($registered -and [IO.Path]::IsPathRooted($registered) -and
                (Test-Path -LiteralPath (Join-Path $registered 'KuroPet.exe') -PathType Leaf)) {
                return $registered
            }
        } finally { $key.Dispose() }
    }
    return (Join-Path $env:LOCALAPPDATA 'KuroPet')
}
