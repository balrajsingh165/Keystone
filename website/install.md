# Install and quick start

## Install

One command. It downloads the executable for your system, checks its SHA-256 and puts
`keystone` on your PATH. Nothing else is needed: no Python, no Node.

```bash
# Linux or macOS
curl -fsSL https://github.com/balrajsingh165/Keystone/releases/latest/download/install.sh | sh
```

```powershell
# Windows
irm https://github.com/balrajsingh165/Keystone/releases/latest/download/install.ps1 | iex
```


Pin a version the way the whole team does, so everyone runs the same rules:

```bash
curl -fsSL https://github.com/balrajsingh165/Keystone/releases/latest/download/install.sh | KEYSTONE_VERSION=v0.4.2 sh
```

Check it works with `keystone --version`.

### Unsigned executables

The release executables are not code-signed yet. They are safe to run once you have checked them, but macOS and Windows warn about an unknown publisher the first time. Signing switches on automatically in the release workflow when certificates are added.

Check a download before you run it:

```bash
sha256sum -c SHA256SUMS --ignore-missing          # Linux; on macOS: shasum -a 256 -c SHA256SUMS
gh attestation verify keystone-linux-x64 --repo balrajsingh165/Keystone
```

`install.sh` and `install.ps1` already check the SHA-256 for you.

- **macOS:** the first time, right-click `keystone` in Finder and choose **Open**, or run `xattr -d com.apple.quarantine /path/to/keystone`.
- **Windows:** if SmartScreen stops it, check the checksum first (`Get-FileHash keystone-windows-x64.exe`), then choose **More info**, then **Run anyway**.


**In CI on GitHub Actions:**

```yaml
- uses: balrajsingh165/Keystone@v0.4.2
  with:
    version: v0.4.2
- run: keystone check
```

**In any other CI** (Jenkins, GitLab, Bitbucket), run the same `install.sh` line in the job.

**From Python**, if you prefer: `pip install` the `keystone_guardrails` wheel from the
[release page](https://github.com/balrajsingh165/Keystone/releases). Never `pip install keystone`:
that name on PyPI is an unrelated project.

**Without internet access**, use the offline kit attached to every release: see [Offline install](offline.md). Each release also carries a software bill of materials, `keystone-sbom.cdx.json`.

## Quick start in a team repository

Run from the repository root, on a branch.

**1. Initialise.** Detects the stack from build files and asks which AI tools you use.

```console
$ keystone init --tools claude-code,copilot
Stacks: .: python
Not checked by any stack pack: 12 .swift file(s). They get the generic rules and the index only.
Created keystone.yaml, .keystone/repo.md. Fill them in, then run keystone sync.
```

The `Not checked` line appears only when the repository has code in a language with no stack pack, here Swift. The gate runs no stack-specific checks on those files.

**2. Fill in the placeholders** in `keystone.yaml`: `repo.name`, `repo.owner_team` and the `commands` (`build`, `test`, `lint`). See [Configuration](configuration.md).

**3. Describe the repository** in `.keystone/repo.md` (at most 60 lines): what it does, where things are, local rules, known traps. It is copied into `AGENTS.md`.

**4. Sync and commit.**

```bash
keystone sync
git add -A && git commit -m "Adopt Keystone"
```

Commit everything, including `.keystone/index.md`. AI tools read these files from the repository.

**5. Check in CI.** `keystone check` is gate stage G1. `sync` already wrote a gate pipeline (`Jenkinsfile.keystone` by default, or a GitHub Actions workflow with `ci: github-actions`). The GitHub Actions gate installs the Keystone version that wrote it; set the repository variable `KEYSTONE_VERSION` only to override that. On Jenkins, install Keystone on the agent with `install.sh`.

## Day to day

| When | Run |
|---|---|
| You changed `keystone.yaml` or `.keystone/repo.md` | `keystone sync` |
| You changed a docstring or a public signature | `keystone index` |
| Before pushing | `keystone check` and `keystone audit --base origin/main` |
| A `keystone: update to v<version>` PR arrives | Review the rule changes it lists, then merge |

## Which files are yours

`keystone.yaml`, `.keystone/repo.md`, and any AI or PR file you already had. Everything Keystone writes has a generated header and is overwritten by `sync`; do not edit it by hand, or `check` fails.

Already have your own `AGENTS.md`, `CLAUDE.md`, Copilot or Cursor file? Keep it. `sync` adds one marked link block to it and writes the rules to `.keystone/AGENTS.md` instead. Your own PR template is kept as it is.

Adopting an existing codebase? Run `keystone audit --update-baseline` once and commit `.keystone/audit-baseline.json`. After that only new findings fail.
