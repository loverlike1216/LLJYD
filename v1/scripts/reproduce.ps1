param([string]$VivadoBin = $env:LLJYD_VIVADO_BIN, [string]$FpgaPart = 'xc7z020clg400-2')
& (Get-Command pwsh).Source -NoLogo -NoProfile -File (Join-Path $PSScriptRoot 'smoke_test.ps1') -VivadoBin $VivadoBin -FpgaPart $FpgaPart -Run "fresh-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
exit $LASTEXITCODE
