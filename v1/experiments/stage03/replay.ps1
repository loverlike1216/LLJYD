#requires -Version 7
# Non-destructive full rerun on a fresh Stage 01/Stage 03 checkout.
$ErrorActionPreference = 'Stop'
$version = (Resolve-Path "$PSScriptRoot/../..").Path
$root = (Resolve-Path "$version/..").Path
Set-Location -LiteralPath $root
$state = Get-Content shared/PROJECT_STATE.json -Raw | ConvertFrom-Json
if ($state.project_id -ne 'LLJYD' -or $state.active_version -ne 'v1' -or
    (git remote get-url origin) -notmatch 'github.com[:/]loverlike1216/LLJYD(\.git)?$') { throw 'LLJYD checkout required' }
. "$version/scripts/activate.ps1"
$base=$PSScriptRoot
$art="$version/artifacts/stage03/r1"
foreach ($path in @($root,$version,"$version/artifacts",$art)) {
    if ((Test-Path -LiteralPath $path) -and ((Get-Item -LiteralPath $path).Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw $path }
}
if ((Test-Path -LiteralPath $art) -and (Get-ChildItem -LiteralPath $art -Force)) {
    throw 'Existing evidence protected. Use individual run.ps1 launchers for incremental reruns.'
}
[IO.Directory]::CreateDirectory($art) | Out-Null
$env:TMP=$env:TEMP=$art
$env:PYTHONUTF8='1'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:MSYSTEM='UCRT64'
$env:CHERE_INVOKING='1'
$py="$env:LLJYD_LOCAL/venv/Scripts/python.exe"
function Invoke-LabPython {
    param([string]$File,[string[]]$Options=@())
    & $py -B "$base/$File.py" @Options
    if ($LASTEXITCODE) { throw "$File exit $LASTEXITCODE" }
}
foreach ($n in 1..8) {
    [IO.Directory]::CreateDirectory("$version/reports/stage03/revision/poc-$('{0:D2}' -f $n)") | Out-Null
}
foreach ($seq in @('21','3','45','768')) {
    $ids=$seq.ToCharArray() | ForEach-Object { [string]$_ }
    $tag=$seq
    Invoke-LabPython regression $ids | Tee-Object "$art/r$tag.log"
}
Invoke-LabPython adversarial | Tee-Object "$art/edges.log"
Invoke-LabPython closure/issue
foreach ($item in @('02 spike','03 testfloat','06 atomic','08 endian')) {
    $n,$task=$item.Split(' ')
    $run=(Get-ChildItem "$art/poc-$n" -Directory | Where-Object Name -match '^\d{4}-' | Sort-Object CreationTime | Select-Object -First 1).Name
    Invoke-LabPython cross @($task,$run)
}
& "$env:LLJYD_LOCAL/msys64/usr/bin/bash.exe" -lc 'bash v1/experiments/stage03/software.sh' | Tee-Object "$art/software.log"
if ($LASTEXITCODE) { throw 'reference builds failed' }
Invoke-LabPython audit_software @((Get-Item "$art/poc-08/software.*").Name)
Invoke-LabPython image_replay
& "$base/implement.ps1" -Poc 2,1,3,4,5,6,7,8
Push-Location (New-Item -ItemType Directory "$art/refine2")
try {
    & "$env:LLJYD_VIVADO_BIN/vivado.bat" -mode batch -source "$base/refine.tcl" -tclargs ($art.Replace('\','/')) *>console.log
    if ($LASTEXITCODE) {throw 'refine'}
} finally {Pop-Location}
Invoke-LabPython extra @('04/guard')
Invoke-LabPython extra @('05/wb')
Invoke-LabPython isolate
Invoke-LabPython extra @('04/late','0')
Invoke-LabPython extra @('04/late','1')
Invoke-LabPython extra @('08/memory')
Invoke-LabPython closure/build @('emit')
Invoke-LabPython closure/sim @('0','1','2','3','4')
Invoke-LabPython closure/build @('impl')
Invoke-LabPython closure/queue_bank @('emit')
Invoke-LabPython closure/sim @('queue','0','1','2','3')
Invoke-LabPython closure/queue_bank @('impl')
Invoke-LabPython closure/parallel @('emit')
Invoke-LabPython closure/sim @('parallel2','0')
Invoke-LabPython closure/parallel @('impl')
Invoke-LabPython closure/netlist
Invoke-LabPython closure/slot_owner @('emit')
Invoke-LabPython closure/sim @('slot','0','1','2','3')
Invoke-LabPython closure/slot_owner @('impl')
Invoke-LabPython closure/drain @('emit')
Invoke-LabPython closure/sim @('drain','0','1','2','3')
Invoke-LabPython closure/drain @('impl')
Invoke-LabPython extra @('04/drain_late','0')
Invoke-LabPython extra @('04/drain_late','1')
Invoke-LabPython closure/late_fault
Invoke-LabPython collect @('--verify')
Invoke-LabPython compare
Invoke-LabPython threshold
Invoke-LabPython audit_extra @('--verify')
Invoke-LabPython audit_revision
Invoke-LabPython check_reports @('--local')
Write-Output 'Replays recorded. Review negative slack, counterexamples, status and open requirements separately.'
