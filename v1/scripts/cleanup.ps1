[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)]
    [ValidatePattern('^[A-Za-z0-9][A-Za-z0-9._-]*$')]
    [string]$Run
)
$ErrorActionPreference = 'Stop'
$parent = Join-Path (Split-Path -Parent $PSScriptRoot) 'artifacts/environment'
$target = Get-Item -LiteralPath (Join-Path $parent $Run)
$canonicalParent = [IO.Path]::GetFullPath($parent)
if (-not $target.PSIsContainer -or $target.Parent.FullName -ne $canonicalParent) {
    throw 'Only individual environment run directories may be removed'
}
for ($item = $target; $item; $item = $item.Parent) {
    if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Reparse point: $item" }
}
$pending = [Collections.Generic.Stack[IO.DirectoryInfo]]::new()
$pending.Push($target)
while ($pending.Count) {
    foreach ($entry in Get-ChildItem -LiteralPath $pending.Pop().FullName -Force) {
        if ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Reparse point: $entry" }
        if ($entry.PSIsContainer) { $pending.Push($entry) }
    }
}
if ($PSCmdlet.ShouldProcess($target.FullName,'Remove only this environment run')) {
    Remove-Item -LiteralPath $target.FullName -Recurse -Force
}
