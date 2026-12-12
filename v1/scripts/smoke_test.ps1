param(
    [string]$VivadoBin = $env:LLJYD_VIVADO_BIN,
    [string]$FpgaPart = 'xc7z020clg400-2',
    [ValidateSet('ENV-001','ENV-002','ENV-003','ENV-004','ENV-005','ENV-006','ENV-007','SOFTWARE','TOOLS')][string[]]$Test,
    [ValidatePattern('^[A-Za-z0-9][A-Za-z0-9._-]*$')][string]$Run = (Get-Date -Format 'yyyyMMdd-HHmmss')
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'activate.ps1') -VivadoBin $VivadoBin
$python = Join-Path $env:LLJYD_LOCAL 'venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $python)) { throw 'Run bootstrap.ps1 to create the Python environment' }
$arguments = @('--run', $Run, '--part', $FpgaPart)
foreach ($id in $Test) { $arguments += @('--test', $id) }
& $python (Join-Path $PSScriptRoot 'smoke.py') @arguments
exit $LASTEXITCODE
