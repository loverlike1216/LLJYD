#requires -Version 7
param([Parameter(Mandatory)][ValidateRange(1,8)][int[]]$Poc, [ValidatePattern('^[a-zA-Z0-9_-]+$')][string]$Tag='bank2')
$ErrorActionPreference='Stop'
$base=$PSScriptRoot
$v=(Resolve-Path "$base/../..").Path
. "$v/scripts/activate.ps1"
$root="$v/artifacts/stage03/r1"
if ((git -C $v remote get-url origin) -notmatch 'github.com[:/]loverlike1216/LLJYD(\.git)?$') {throw 'repository mismatch'}
foreach ($i in $Poc) {
 $n='{0:D2}' -f $i
 $ids=@('','0 1 2 3','0 1 2 3','0 10 11 12 13','0 1 2 3 4 5','2 1 0 3','0 1','0 1 2 3 4 5','0')[$i].Split(' ')
 $batch=if($n -eq '08' -and $Tag -eq 'bank2'){'impl2'}else{$Tag}
 $tcl=if($n -eq '08'){"$base/route.tcl"}else{"$base/bank.tcl"}
 foreach($path in @($v,"$v/artifacts","$v/artifacts/stage03",$root,"$root/poc-$n","$base/poc-$n/src")) {
  if((Test-Path -LiteralPath $path) -and ((Get-Item -LiteralPath $path).Attributes -band [IO.FileAttributes]::ReparsePoint)){throw $path}
 }
 $dir=New-Item -ItemType Directory -Path "$root/poc-$n/$batch"
 $env:TEMP=$env:TMP=$dir.FullName
 $files=@("$base/shell.sv",$tcl)+@(Get-ChildItem "$base/poc-$n/src/*.sv" -Name | ForEach-Object {"$base/poc-$n/src/$_"})
 if($i -eq 7){$files+="$base/poc-03/src/probe.sv"}
 if($i -eq 8){$files+="$base/poc-08/async.tcl"}
 Push-Location -LiteralPath $dir
 try {
  $start=Get-Date
  $files | ForEach-Object { "$( (Get-FileHash -LiteralPath $_).Hash ) $([IO.Path]::GetRelativePath($base,$_))" } | Set-Content sources.sha256
  "START $n $start $dir"
  & "$env:LLJYD_VIVADO_BIN/vivado.bat" -mode batch -source $tcl -tclargs ($base.Replace('\','/')) $n xc7z020clg400-2 5 @ids *>console.log
  $rc=$LASTEXITCODE
  "exit $rc elapsed $(((Get-Date)-$start).TotalSeconds)" | Set-Content done.txt
  if ($rc -or (Select-String '^ROUTE_ERROR' console.log) -or !(Select-String '^BATCH_DONE' console.log)) {Get-Content console.log -Tail 16;throw "$n failed"}
  "DONE $n $(Get-Date)"
 } finally {Pop-Location}
}
