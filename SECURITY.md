# Security policy

## Supported versions

Security fixes go into the latest release. The previous minor release gets a fix too when the problem is serious and an upgrade is not simple.

| Version | Supported |
|---|---|
| 0.4.x | Yes |
| 0.3.x | Serious problems only |
| older | No |

## Reporting a vulnerability

Report it privately through GitHub: open the repository's **Security** tab and choose **Report a vulnerability**. If you cannot use GitHub, email Keystone Security at team@fortiqo.xyz. Please do not open a public issue, pull request or discussion for it.

Include what you can of:

- the Keystone version (`keystone --version`) and your operating system;
- the command or file that shows the problem, and what happens compared with what you expected;
- whether you think it can be used against someone else's repository or machine.

You will get an answer within five working days. When the problem is confirmed, the fix is released as soon as it is ready, and the advisory is published with credit to you unless you prefer otherwise.

## Scope

In scope: the `keystone` CLI and its executables, the installers (`install.sh`, `install.ps1`), the GitHub Action in `action.yml`, the gate pipelines and scripts in `gate/`, and the release files.

Out of scope: findings in the deliberately unsafe test fixtures under `evals/` and `tools/keystone/tests/`, and the third-party tools the gate calls (report those to their own projects).

## Verifying a release

Every release ships `SHA256SUMS` and a signed build provenance record, `keystone-provenance.sigstore.json`. With the GitHub CLI:

```bash
gh attestation verify keystone-linux-x64 --repo balrajsingh165/Keystone
```

On a machine without internet access, pass the shipped record and a trusted root saved earlier:

```bash
gh attestation trusted-root > trusted_root.jsonl   # once, on a connected machine
gh attestation verify keystone-linux-x64 --repo balrajsingh165/Keystone \
  --bundle keystone-provenance.sigstore.json --custom-trusted-root trusted_root.jsonl
```

## Unsigned executables

The release executables are not code-signed yet. They are safe to run once you have checked them, but macOS and Windows warn about an unknown publisher the first time. Signing switches on automatically in the release workflow when certificates are added.

Check a download before you run it:

```bash
sha256sum -c SHA256SUMS --ignore-missing          # Linux; on macOS: shasum -a 256 -c SHA256SUMS
gh attestation verify keystone-linux-x64 --repo balrajsingh165/Keystone
```

`install.sh` and `install.ps1` already check the SHA-256 for you.

- **macOS:** the first time, right-click `keystone` in Finder and choose **Open**, or run `xattr -d com.apple.quarantine /path/to/keystone`.
- **Windows:** if SmartScreen stops it, check the checksum first (`Get-FileHash keystone-windows-x64.exe`), then choose **More info**, then **Run anyway**.
