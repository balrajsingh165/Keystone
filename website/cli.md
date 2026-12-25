# CLI reference

```text
keystone [--source PATH] [--repo PATH] [--skip NAME] [--reason TEXT] <command> [options]
```

## Commands

| Command | What it does | Options |
|---|---|---|
| `init` | Detect the stack; create `keystone.yaml` and `.keystone/repo.md`. Never overwrites | `--stacks java,react` `--tools claude-code,copilot` |
| `sync` | Write every generated file and the docstring index; delete ones no longer needed | |
| `check` | Fail if a generated file is missing, stale or hand-edited (gate G1) | |
| `index` | Write `.keystone/index.md` from docstrings and public signatures | |
| `audit` | Fail on missing docstrings or on comments (gate G13) | `--base REF` (changed files only), `--all` (default), `--update-baseline` (accept today's findings) |
| `scan` | Offline security scan of code, secrets and dependencies, with PDF, HTML, SARIF and JSON reports. See [Security scan](security-scan.md) | `--format pdf,html,sarif,json`, `--out DIR`, `--fail-on high`, `--checks code,secret,dependency`, `--exclude GLOB`, `--db FILE`, `--update-baseline` |
| `vulndb` | Show, import or update the local vulnerability database | `status`, `import FILE...`, `update --ecosystems npm,PyPI` |
| `lint` | Validate the central repository: rules, skills, examples, sizes, secrets | |
| `build` | Render every stack and tool combination for inspection | `--out DIR` (default `dist`) |
| `propose` | Open an update PR in every repository in `registry.yaml` | `--since REF`, `--dry-run` |
| `status` | Print the adoption report for every registered repository | |

`init` through `audit`, and `scan`, run in a team repository. `lint`, `build`, `propose` and `status` run in the central Keystone repository; `propose` and `status` need an authenticated `gh`.

## Global options

| Option | Meaning |
|---|---|
| `--source PATH` | Central Keystone content to use. Default: `KEYSTONE_SOURCE`, then the checkout the CLI runs from, then the copy bundled in the wheel |
| `--repo PATH` | Team repository root. Default: current folder |
| `--skip NAME` | Switch off a rule group, feature or gate stage for this run. Repeatable |
| `--reason TEXT` | Why. Required whenever something is skipped |

`--source` and `--repo` go before the command. `--skip` and `--reason` may go before or after it.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Clean |
| 1 | Drift or violation (`check`, `audit`, `lint` problems; `sync` found a hand-written pipeline or allow-list in its way) |
| 2 | Configuration or usage error |
| 3 | Internal error, or a failed `git`/`gh` call |

## Findings

`audit` and the gate scripts print every finding the same way, so a person or an AI tool can fix it without asking:

```text
[CORE-025] public unit has no docstring: calculate_total
  where: app/billing.py:42
  why:   ...
  fix:   ...
```
