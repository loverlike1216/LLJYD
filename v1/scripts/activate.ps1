param([string]$VivadoBin = $env:LLJYD_VIVADO_BIN)
if ($PSVersionTable.PSVersion.Major -lt 7) { throw 'PowerShell 7+ is required' }
$versionRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$env:LLJYD_VERSION_ROOT = $versionRoot
$env:LLJYD_LOCAL = Join-Path $versionRoot 'env/.local'
if (-not $VivadoBin) {
    $vivado = Get-Command vivado.bat -ErrorAction SilentlyContinue
    if ($vivado) { $VivadoBin = Split-Path -Parent $vivado.Source }
    elseif (Test-Path -LiteralPath 'D:\Vivado\2025.2\2025.2\Vivado\bin\vivado.bat') {
        $VivadoBin = 'D:\Vivado\2025.2\2025.2\Vivado\bin'
    }
}
if ($VivadoBin) { $env:LLJYD_VIVADO_BIN = (Resolve-Path -LiteralPath $VivadoBin).Path }
