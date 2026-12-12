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
$art="$version/artifacts/stage03"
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
foreach ($seq in @('341','5','7268')) {
    $ids=$seq.ToCharArray() | ForEach-Object { [string]$_ }
    $tag=if ($seq -eq '5') { '5fix' } else { $seq }
    Invoke-LabPython regression $ids | Tee-Object "$art/r$tag.log"
}
Invoke-LabPython adversarial | Tee-Object "$art/edges.log"
foreach ($item in @('02 spike','03 testfloat','06 atomic','08 endian')) {
    $n,$task=$item.Split(' ')
    $run=(Get-ChildItem "$art/poc-$n" -Directory | Where-Object Name -match '^\d{4}-' | Sort-Object CreationTime | Select-Object -First 1).Name
    Invoke-LabPython cross @($task,$run)
}
& "$env:LLJYD_LOCAL/msys64/usr/bin/bash.exe" -lc 'bash v1/experiments/stage03/software.sh' | Tee-Object "$art/software.log"
if ($LASTEXITCODE) { throw 'reference builds failed' }
Invoke-LabPython audit_software @((Get-Item "$art/poc-08/software.*").Name)
foreach ($item in @('01 impl1 1 0 2 3','02 impl2 0 1 2 3','03 bank1 0 10 11 12 13','04 bank2 0 1 2 3 4 5','05 bank2 2 1 0 3','06 bank1 0 1','07 bank1 0 1 2 3 4 5','08 impl2 0')) {
    $n,$batch,$variants=$item.Split(' ')
    $dir=New-Item -ItemType Directory "$art/poc-$n/$batch"
    $tcl=if ($batch -like 'bank*') { "$base/bank.tcl" } else { "$base/route.tcl" }
    if ($n -eq '02') {
        $s=[IO.File]::ReadAllText($tcl).Replace('   route_design -directive $strategy',
             '   if {$strategy=="Explore"} {phys_opt_design -directive Explore}'+"`n"+'   route_design -directive $strategy')
        $tcl="$dir/route.tcl"
        [IO.File]::WriteAllText($tcl,$s)
    }
    Push-Location -LiteralPath $dir
    try {
        $start=Get-Date
        & "$env:LLJYD_VIVADO_BIN/vivado.bat" -mode batch -source $tcl -tclargs ($base.Replace('\','/')) $n xc7z020clg400-2 5 @variants *>console.log
        "exit $LASTEXITCODE elapsed $(((Get-Date)-$start).TotalSeconds)" | Set-Content done.txt
        if ($LASTEXITCODE -or (Select-String '^ROUTE_ERROR' console.log)) {throw $batch}
    } finally { Pop-Location }
}
Push-Location (New-Item -ItemType Directory "$art/refine2")
try {
    & "$env:LLJYD_VIVADO_BIN/vivado.bat" -mode batch -source "$base/refine.tcl" -tclargs ($art.Replace('\','/')) *>console.log
    if ($LASTEXITCODE) {throw 'refine'}
} finally {Pop-Location}
Invoke-LabPython extra @('04/guard')
Invoke-LabPython extra @('05/wb')
Invoke-LabPython isolate
Invoke-LabPython collect @('--verify')
Invoke-LabPython compare
Invoke-LabPython threshold
Invoke-LabPython audit_extra @('--verify')
Invoke-LabPython check_reports @('--local')
Write-Output 'Replays recorded. Review negative slack, counterexamples, status and open requirements separately.'
