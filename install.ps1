<#
.SYNOPSIS
Install the Keystone CLI on Windows. Nothing else is needed: no Python, no Node.

  irm https://github.com/balrajsingh165/Keystone/releases/latest/download/install.ps1 | iex

KEYSTONE_VERSION      release tag to install, such as v0.4.1 (default: the latest release)
KEYSTONE_INSTALL_DIR  where to put keystone.exe (default: %LOCALAPPDATA%\Programs\keystone)
KEYSTONE_DOWNLOAD_URL folder holding the release files, for a mirror (default: GitHub Releases)
KEYSTONE_LOCAL_DIR    unzipped offline kit to install from, with no network at all
#>
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$repo = 'balrajsingh165/Keystone'
$version = if ($env:KEYSTONE_VERSION) { $env:KEYSTONE_VERSION } else { 'latest' }
$dir = if ($env:KEYSTONE_INSTALL_DIR) { $env:KEYSTONE_INSTALL_DIR } else { Join-Path $env:LOCALAPPDATA 'Programs\keystone' }
$asset = 'keystone-windows-x64.exe'
$base = if ($env:KEYSTONE_DOWNLOAD_URL) {
    $env:KEYSTONE_DOWNLOAD_URL
} elseif ($version -eq 'latest') {
    "https://github.com/$repo/releases/latest/download"
} else {
    "https://github.com/$repo/releases/download/$version"
}

$tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("keystone-" + [System.Guid]::NewGuid())
New-Item -ItemType Directory -Path $tmp | Out-Null
try {
    $exe = Join-Path $tmp 'keystone.exe'
    $sums = Join-Path $tmp 'SHA256SUMS'
    foreach ($pair in @(@($asset, $exe), @('SHA256SUMS', $sums))) {
        if ($env:KEYSTONE_LOCAL_DIR) {
            Copy-Item -Path (Join-Path $env:KEYSTONE_LOCAL_DIR $pair[0]) -Destination $pair[1]
        } else {
            Invoke-WebRequest -UseBasicParsing -Uri "$base/$($pair[0])" -OutFile $pair[1]
        }
    }

    $line = Get-Content $sums | Where-Object { ($_ -split '\s+')[1] -in @($asset, "*$asset") } | Select-Object -First 1
    $expected = if ($line) { ($line -split '\s+')[0].ToLower() } else { '' }
    $actual = (Get-FileHash -Algorithm SHA256 $exe).Hash.ToLower()
    if (-not $expected -or $expected -ne $actual) {
        throw "keystone: checksum mismatch for $asset; nothing was installed."
    }

    New-Item -ItemType Directory -Force -Path $dir | Out-Null
    Move-Item -Force $exe (Join-Path $dir 'keystone.exe')
} finally {
    Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
}

$installed = & (Join-Path $dir 'keystone.exe') --version
Write-Host "Installed $installed to $dir\keystone.exe"

if ($env:GITHUB_ACTIONS -ne 'true') {
    $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
    if (-not (($userPath -split ';') -contains $dir)) {
        [Environment]::SetEnvironmentVariable('Path', ($userPath.TrimEnd(';') + ';' + $dir).TrimStart(';'), 'User')
        Write-Host "Added $dir to your user PATH."
    }
    if (-not (($env:Path -split ';') -contains $dir)) {
        $env:Path = ($env:Path.TrimEnd(';') + ';' + $dir)
    }
    Write-Host "Run: keystone init"
}
