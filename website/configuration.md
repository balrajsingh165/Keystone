# Configuration

Each repository has one `keystone.yaml`. `keystone init` writes it; you fill in the placeholders. Unknown keys are rejected.

## Example

```yaml title="keystone.yaml"
keystone_version: "0.6"          # quoted: an unquoted 0.2 is a number and fails
stacks: [python]                 # or stacks_by_path for a monorepo
tools: [claude-code, copilot]    # copilot, claude-code, cursor, codex; [] = AGENTS.md only
scm: github                      # github, gitlab, bitbucket, azure-repos, none
ci: jenkins                      # jenkins, github-actions, none
gate_mode: observe               # observe, warn, block, off
default_branch: main

repo:
  name: orders-service
  owner_team: platform
  criticality: medium           # high, medium, low
  critical_paths: [app/payments/**]

commands:                        # copied into AGENTS.md; the gate runs lint (G3) and test (G6)
  build: python -m build
  test: pytest -q
  lint: ruff check .
  setup: python -m pip install -r requirements.txt ruff pytest import-linter   # optional
```

## Keys

| Key | Required | Notes |
|---|---|---|
| `keystone_version` | yes | `"major.minor"` as a string |
| `stacks` / `stacks_by_path` | one of them | `java`, `react`, `python`, `go`, `node`, `rust`, `kotlin`, `solidity`, `generic` |
| `tools` | no | Default: all four |
| `scm`, `ci`, `gate_mode` | no | Defaults: `github`, `jenkins`, `observe` |
| `gate_modes` | no | Per-stage mode, e.g. `{G4: block}`. See [Skips and gate](skips-and-gate.md) |
| `default_branch` | yes | |
| `repo` | yes | `name`, `owner_team`, `criticality`; optional `critical_paths` (need two approvals) |
| `commands` | yes | `build`, `test`, `lint`; optional `setup`, which the gate runs on a fresh machine before lint, the architecture tests and the tests, to install what they need. `init` fills it in for Python and Node projects |
| `skills` | no | Omit to get every skill for your stacks. `[]` means the same as omitted |
| `overrides.disabled_rules` | no | Turn off a Should rule: `- {id: PY-011, reason: "..."}`. Must and locked rules cannot be disabled |
| `rules` | no | `org` and `team`: paths to shared team rules files, merged before `.keystone/rules/team.yaml`. See [Team rules](cli.md#team-rules) |
| `options` | no | `copilot_legacy_instructions`, `cursor_rule_file`: extra pointer files, both `false` by default |
| `skip` | no | See [Skips and gate](skips-and-gate.md) |
| `index` | no | `include`, `exclude` (glob patterns), `include_tests` (default `false`), `max_kb` (default 64; above it the index is split by folder), `committed` (default `true`; see below) |

### An index that is not committed

By default the docstring index is committed, and the gate fails a PR whose index is out of date. Two PRs that add code at the same place in the index then show a conflict on GitHub, which a local `git merge` resolves. A team that would rather never see that sets:

```yaml
index:
  committed: false
```

- `keystone sync` and `keystone index` still write `.keystone/index.md`, on each machine. `.keystone/.gitignore` keeps it out of commits.
- The gate no longer checks the index, and a missing or old one is a note from `keystone check`, not a failure.
- `AGENTS.md` tells the AI tool to run `keystone index` when the file is missing and after a pull.
- Switching an existing repository: set the option, run `keystone sync`, then `git rm -r --cached --ignore-unmatch .keystone/index.md .keystone/index` and commit. `keystone check` reports the index as `Still in git` until that is done.

The cost: nothing guarantees the index on a developer's machine is current, and a fresh clone has none until `keystone index` runs.

## Monorepos

```yaml
stacks_by_path:
  services/payments: [java]
  web/portal: [react]
```

The root `AGENTS.md` gets the core rules; each folder gets its own `AGENTS.md` with its stack's rules. `init` proposes this layout when the root has no build file but subfolders do.

## `.keystone/repo.md`

Your repository's context and local rules, copied into `AGENTS.md`. At most 60 lines. Do not mention the IDs of locked rules in it: `check` fails if you do.

## Errors

An invalid file prints `Config error: <path>: <message>` and exits with code 2. The `<path>` points at the wrong key. See [FAQ and troubleshooting](faq.md).
