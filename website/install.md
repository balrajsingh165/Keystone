# Install and quick start

## Install

Keystone needs Python 3.11 or later. The package is `keystone-guardrails`; the command it installs is `keystone`.

!!! warning "Never `pip install keystone`"
    The name `keystone` on public PyPI belongs to an unrelated project. Always install `keystone-guardrails`, pinned to an exact version.

Install from a GitHub Release wheel:

```bash
pip install "https://github.com/balrajsingh165/Keystone/releases/download/v0.2.0/keystone_guardrails-0.2.0-py3-none-any.whl"
```

Or, if your organisation mirrors releases to an internal package index:

```bash
pip install "keystone-guardrails==0.2.0"
```

The released wheel includes the rules, templates and gate files of its version, so it needs no checkout of this repository. Check it works with `keystone --help`.

## Quick start in a team repository

Run from the repository root, on a branch.

**1. Initialise.** Detects the stack from build files and asks which AI tools you use.

```console
$ keystone init --tools claude-code,copilot
Stacks: .: python
Not checked by any stack pack: 12 .sol file(s). They get the generic rules and the index only.
Created keystone.yaml, .keystone/repo.md. Fill them in, then run keystone sync.
```

The `Not checked` line appears only when the repository has code in a language with no stack pack, here Solidity. The gate runs no stack-specific checks on those files.

**2. Fill in the placeholders** in `keystone.yaml`: `repo.name`, `repo.owner_team` and the `commands` (`build`, `test`, `lint`). See [Configuration](configuration.md).

**3. Describe the repository** in `.keystone/repo.md` (at most 60 lines): what it does, where things are, local rules, known traps. It is copied into `AGENTS.md`.

**4. Sync and commit.**

```bash
keystone sync
git add -A && git commit -m "Adopt Keystone"
```

Commit everything, including `.keystone/index.md`. AI tools read these files from the repository.

**5. Check in CI.** `keystone check` is gate stage G1. `sync` already wrote a gate pipeline (`Jenkinsfile.keystone` by default, or a GitHub Actions workflow with `ci: github-actions`). For GitHub Actions, set the repository variable `KEYSTONE_PIP_SPEC` to the wheel URL or `keystone-guardrails==<version>`.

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
