# Offline install

Keystone runs without internet access. Each release has an offline kit, `keystone-offline-kit.zip`, holding everything needed to install and verify it on a machine that cannot reach GitHub.

## What the kit holds

| File | What it is |
|---|---|
| `keystone-windows-x64.exe`, `keystone-linux-x64`, `keystone-linux-arm64`, `keystone-macos-arm64`, `keystone-macos-x64` | The executables. Each carries its own runtime; nothing else is needed |
| `install.ps1`, `install.sh` | The installers |
| `SHA256SUMS` | SHA-256 checksums of every file; the installers check them before installing |
| `keystone-sbom.cdx.json` | The software bill of materials (CycloneDX 1.5): Keystone and every bundled library, with versions and licences |
| `LICENSE`, `NOTICE` | Apache License 2.0 |
| `keystone_guardrails-*.whl`, `*.tar.gz` | The Python package, for teams that install through an internal package index |
| `OFFLINE.md` | This guide |

## 1. Bring the kit across

On a machine with internet access, download `keystone-offline-kit.zip` and `SHA256SUMS` from the release page. Check the kit against the `keystone-offline-kit.zip` line in `SHA256SUMS`:

=== "Windows"

    ```powershell
    (Get-FileHash keystone-offline-kit.zip -Algorithm SHA256).Hash
    ```

=== "macOS and Linux"

    ```bash
    sha256sum keystone-offline-kit.zip     # macOS: shasum -a 256 keystone-offline-kit.zip
    ```

Copy the zip to the offline machine through your approved transfer route, then unzip it. It unpacks into a folder called `keystone`.

## 2. Install from the folder

The installers take `KEYSTONE_LOCAL_DIR`: with it set, they copy from the folder instead of downloading, and still check the checksum.

=== "Windows (PowerShell)"

    ```powershell
    cd keystone
    $env:KEYSTONE_LOCAL_DIR = (Get-Location).Path
    .\install.ps1
    keystone --version
    ```

    If scripts are blocked, run `powershell -ExecutionPolicy Bypass -File .\install.ps1` once, or ask your administrator.

=== "macOS and Linux"

    ```bash
    cd keystone
    KEYSTONE_LOCAL_DIR="$PWD" sh install.sh
    keystone --version
    ```

To install somewhere else, also set `KEYSTONE_INSTALL_DIR`.

## 3. Load the vulnerability database

`keystone scan` checks dependencies against a local database. On a machine with internet access, download the public OSV archive for each ecosystem you use:

| Ecosystem | Archive |
|---|---|
| npm | `https://osv-vulnerabilities.storage.googleapis.com/npm/all.zip` |
| Python | `https://osv-vulnerabilities.storage.googleapis.com/PyPI/all.zip` |
| Java | `https://osv-vulnerabilities.storage.googleapis.com/Maven/all.zip` |
| Go | `https://osv-vulnerabilities.storage.googleapis.com/Go/all.zip` |
| Rust | `https://osv-vulnerabilities.storage.googleapis.com/crates.io/all.zip` |
| .NET | `https://osv-vulnerabilities.storage.googleapis.com/NuGet/all.zip` |
| Ruby | `https://osv-vulnerabilities.storage.googleapis.com/RubyGems/all.zip` |
| PHP | `https://osv-vulnerabilities.storage.googleapis.com/Packagist/all.zip` |

Give each a clear name when saving (for example `npm-all.zip`), copy them across, then:

```bash
keystone vulndb import npm-all.zip PyPI-all.zip
keystone vulndb status
```

Refresh the archives as often as your policy asks; re-importing replaces older records.

To share one database across a team, import it once into a shared read-only location and point everyone at it with `KEYSTONE_VULNDB` or `--db`.

## 4. Use an internal mirror instead

If your organisation hosts release files on an internal artifact server, put the release files in one folder there and install with:

=== "Windows"

    ```powershell
    $env:KEYSTONE_DOWNLOAD_URL = "https://artifacts.example.internal/keystone/v0.4.1"
    irm "$env:KEYSTONE_DOWNLOAD_URL/install.ps1" | iex
    ```

=== "macOS and Linux"

    ```bash
    export KEYSTONE_DOWNLOAD_URL=https://artifacts.example.internal/keystone/v0.4.1
    curl -fsSL "$KEYSTONE_DOWNLOAD_URL/install.sh" | sh
    ```

In CI, the same variables work with `install.sh`, and the GitHub Action accepts a pinned version.

## What never leaves the machine

Installing and scanning send nothing anywhere. `keystone scan` reads files and the local database only. The single command that uses the network is `keystone vulndb update`, which downloads the public archives above and sends nothing about your code; offline machines use `keystone vulndb import` instead.
