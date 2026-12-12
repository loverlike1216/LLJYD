[CmdletBinding()]
param(
    [string]$Python = 'python',
    [ValidateRange(1,16)][int]$BuildJobs = 6,
    [switch]$AllowPackageDrift,
    [switch]$SkipSpike
)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. (Join-Path $PSScriptRoot 'activate.ps1')
$localPath = $env:LLJYD_LOCAL
$lock = Get-Content -LiteralPath (Join-Path $env:LLJYD_VERSION_ROOT 'env/TOOLCHAIN_LOCK.json') -Raw | ConvertFrom-Json
New-Item -ItemType Directory -Path $localPath -Force | Out-Null
for ($item = Get-Item -LiteralPath $localPath; $item; $item = $item.Parent) {
    if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Reparse point: $item" }
}
$env:TMP = $localPath
$env:TEMP = $localPath
$env:PIP_NO_CACHE_DIR = '1'
$env:CHERE_INVOKING = '1'
$env:MSYSTEM = 'MSYS'

function Get-LockedArchive($Asset) {
    $archiveName = [IO.Path]::GetFileName(([uri]$Asset.url).AbsolutePath)
    $path = Join-Path $localPath $archiveName
    if (-not (Test-Path -LiteralPath $path)) {
        & curl.exe -fLsS --retry 2 $Asset.url -o "$path.download"
        if ((Get-FileHash -LiteralPath "$path.download").Hash -ine $Asset.sha256) {
            throw "Archive hash mismatch: $archiveName.download"
        }
        Move-Item -LiteralPath "$path.download" -Destination $path
    }
    if ((Get-FileHash -LiteralPath $path).Hash -ine $Asset.sha256) { throw "Archive hash mismatch: $archiveName" }
    return $path
}

$venvPython = Join-Path $localPath 'venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $venvPython)) {
    & $Python -c 'import sys; assert sys.version_info[:2] == (3, 10), sys.version'
    & $Python -m venv (Join-Path $localPath 'venv')
}
& $venvPython -c 'import sys; assert sys.version_info[:2] == (3, 10), sys.version'
& $venvPython -m pip install --disable-pip-version-check --no-deps -r (Join-Path $env:LLJYD_VERSION_ROOT 'env/requirements.lock')

$gnuBin = Join-Path $localPath 'xpack-riscv-none-elf-gcc-15.2.0-1/bin/riscv-none-elf-gcc.exe'
if (-not (Test-Path -LiteralPath $gnuBin)) {
    & tar.exe -xf (Get-LockedArchive $lock.xpack) -C $localPath
}
& $gnuBin --version | Select-Object -First 1

$bash = Join-Path $localPath 'msys64/usr/bin/bash.exe'
if (-not (Test-Path -LiteralPath $bash)) {
    & tar.exe -xf (Get-LockedArchive $lock.msys2) -C $localPath
}
$expected = Get-Content -LiteralPath (Join-Path $env:LLJYD_VERSION_ROOT "env/$($lock.msys2.package_lock)")
$actual = & $bash -lc 'pacman -Q'
if (Compare-Object $expected $actual) {
    & $bash -lc 'pacman-key --init && pacman-key --populate msys2'
    # Updates to MSYS itself may close that subprocess. Open a new one each time.
    for ($attempt = 0; $attempt -lt 2; $attempt++) {
        & $bash -lc 'pacman -Syu --noconfirm'
    }
    $packages = $lock.msys2.packages -join ' '
    & $bash -lc "pacman -S --needed --noconfirm $packages"
    $actual = & $bash -lc 'pacman -Q'
    if ($difference = Compare-Object $expected $actual) {
        $difference | Format-Table | Out-Host
        if (-not $AllowPackageDrift) { throw 'MSYS2 packages differ from the lock. See ENVIRONMENT_REPRODUCTION.md.' }
    }
}

foreach ($source in $lock.git_sources) {
    $dest = Join-Path $localPath $source.path
    if (-not (Test-Path -LiteralPath $dest)) {
        & git init $dest
        & git -C $dest remote add origin $source.url
        & git -C $dest fetch --depth 1 origin $source.commit
        & git -C $dest checkout --detach FETCH_HEAD
    }
    if ((& git -C $dest remote get-url origin) -ne $source.url -or (& git -C $dest rev-parse HEAD) -ne $source.commit) {
        throw "Unexpected source checkout: $dest"
    }
    if ($source.path -in 'spike-src','riscv-tests') {
        & git -C $dest submodule update --init --recursive --depth 1
    }
}
foreach ($entry in $lock.submodule_commits.PSObject.Properties) {
    if ((& git -C (Join-Path $localPath $entry.Name) rev-parse HEAD) -ne $entry.Value) {
        throw "Unexpected submodule revision: $($entry.Name)"
    }
}

Push-Location -LiteralPath $localPath
try {
    $env:MSYSTEM = 'UCRT64'
    & $bash -lc 'make -C berkeley-softfloat-3/build/Win64-MinGW-w64 -j4 SPECIALIZE_TYPE=RISCV "MAKELIB=ar crs \$@" && make -C berkeley-testfloat-3/build/Win64-MinGW-w64 -j4 "MAKELIB=ar crs \$@" testfloat_gen.exe testfloat_ver.exe testsoftfloat.exe'
    if (-not $SkipSpike) {
        $spike = Join-Path $localPath 'spike-src'
        $patch = Join-Path $env:LLJYD_VERSION_ROOT 'env/spike-msys.patch'
        $PSNativeCommandUseErrorActionPreference = $false
        & git -C $spike apply --reverse --check $patch 2>$null
        $alreadyPatched = $LASTEXITCODE -eq 0
        $PSNativeCommandUseErrorActionPreference = $true
        if (-not $alreadyPatched) { & git -C $spike apply $patch }
        $env:MSYSTEM = 'MSYS'
        & $bash -lc 'mkdir -p spike-build-cxx23 && cd spike-build-cxx23 && { test -f Makefile || ../spike-src/configure --without-boost --without-boost-asio --without-boost-regex CXXFLAGS="-O0 -g0 -std=gnu++23" CFLAGS="-O1 -g0"; }'
        & $bash -lc "cd spike-build-cxx23 && make -j$BuildJobs CFLAGS='-Wno-error=maybe-uninitialized' spike"
    }
}
finally {
    Pop-Location
}
Write-Output "LLJYD bootstrap completed in $localPath"
