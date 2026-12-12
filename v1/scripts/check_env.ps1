param([string]$VivadoBin = $env:LLJYD_VIVADO_BIN)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'activate.ps1') -VivadoBin $VivadoBin
& git --version
& (Join-Path $env:LLJYD_LOCAL 'venv/Scripts/python.exe') --version
$bash = Join-Path $env:LLJYD_LOCAL 'msys64/usr/bin/bash.exe'
if (Test-Path -LiteralPath $bash) {
    $env:MSYSTEM = 'UCRT64'
    $env:CHERE_INVOKING = '1'
    & $bash -lc 'for tool in gcc g++ make cmake ninja verilator iverilog yosys z3 dtc; do printf "\n== %s ==\n" "$tool"; command -v "$tool" || continue; case "$tool" in iverilog) "$tool" -V 2>&1 | head -n 2;; *) "$tool" --version 2>&1 | head -n 2;; esac; done'
}
$cross = Join-Path $env:LLJYD_LOCAL 'xpack-riscv-none-elf-gcc-15.2.0-1/bin/riscv-none-elf-gcc.exe'
if (Test-Path -LiteralPath $cross) { & $cross --version }
if ($env:LLJYD_VIVADO_BIN) {
    foreach ($tool in 'vivado','xsim') {
        & (Join-Path $env:LLJYD_VIVADO_BIN "$tool.bat") -version
        "$tool version command exit=$LASTEXITCODE"
    }
}
$spike = Join-Path $env:LLJYD_LOCAL 'spike-build-cxx23/spike.exe'
if (Test-Path -LiteralPath $spike) {
    $spikeParent = & (Join-Path $env:LLJYD_LOCAL 'msys64/usr/bin/cygpath.exe') -au (Split-Path -Parent $spike)
    $env:LLJYD_SPIKE_PARENT = $spikeParent
    & $bash -lc '"$LLJYD_SPIKE_PARENT/spike" --help 2>&1 | head -n 1'
}
