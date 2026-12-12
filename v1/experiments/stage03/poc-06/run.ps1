param([int]$Seed=0,[string]$Part='xc7z020clg400-2',[double]$PeriodNs=5,[int[]]$Variant=@(0),[ValidateSet('sim','route','all','vectors')][string]$Mode='all',[int]$Count=0)
$ErrorActionPreference='Stop'
$version=(Resolve-Path "$PSScriptRoot/../../..").Path
. "$version/scripts/activate.ps1"
$n=(Split-Path -Leaf $PSScriptRoot).Substring(4)
if(!$Seed){$Seed=20300+[int]$n}
& "$env:LLJYD_LOCAL/venv/Scripts/python.exe" -B -X utf8 "$PSScriptRoot/../run.py" $n $Seed $Part $PeriodNs $Mode $Count @Variant
if($LASTEXITCODE){throw "poc-$n failed with $LASTEXITCODE"}
