# CLI reference

```text
keystone [--source PATH] [--repo PATH] [--settings DIR] [--skip NAME] [--reason TEXT] <command> [options]
```

## Commands

| Command | What it does | Options |
|---|---|---|
| `init` | Detect the stack; create `keystone.yaml` and `.keystone/repo.md`. Never overwrites | `--stacks java,react` `--tools claude-code,copilot` |
| `sync` | Write every generated file and the docstring index; delete ones no longer needed | |
| `check` | Fail if a generated file is missing, stale or hand-edited (gate G1) | |
| `index` | Write `.keystone/index.md` from docstrings and public signatures | |
| `audit` | Fail on missing docstrings or on comments (gate G13) | `--base REF` (changed files only), `--all` (default), `--update-baseline` (accept today's findings) |
| `scan` | Offline security scan of code, secrets and dependencies, with PDF, HTML, SARIF and JSON reports. See [Security scan](security-scan.md) | `--format pdf,html,sarif,json`, `--out DIR`, `--fail-on high`, `--checks code,secret,dependency`, `--exclude GLOB`, `--db FILE`, `--changed-since REF`, `--import-sarif FILE`, `--update-baseline` |
| `vulndb` | Show, import or update the local vulnerability database | `status`, `import FILE...`, `update --ecosystems npm,PyPI` |
| `lint` | Validate the central repository: rules, skills, examples, sizes, secrets | |
| `build` | Render every stack and tool combination for inspection | `--out DIR` (default `dist`) |
| `propose` | Open an update PR in every repository in `registry.yaml` | `--since REF`, `--dry-run` |
| `status` | Print the adoption report for every registered repository | |
| `uninstall` | Take Keystone out of a repository and put your own files back. Lists the plan unless `--yes` is given | `--path DIR` (any folder in the repository; default: current folder), `--yes` |
| `repos` | List the Keystone repositories on this machine: path, version, stacks, gate mode, state, last sync | `--json`, `--find DIR`, `--forget PATH` |
| `rule` | Add, edit, disable or list this repository's rules. See [Team rules](#team-rules) | `add --text T --why W [--severity must] [--applies-to python] [--enforced-by X]`, `edit ID ...`, `disable ID --reason R`, `list [--json]` |

`init` through `audit`, `scan` and `uninstall` run in a team repository; `repos` runs anywhere. `lint`, `build`, `propose` and `status` run in the central Keystone repository; `propose` and `status` need an authenticated `gh`.

## Global options

| Option | Meaning |
|---|---|
| `--source PATH` | Central Keystone content to use. Default: `KEYSTONE_SOURCE`, then the checkout the CLI runs from, then the copy bundled in the wheel |
| `--repo PATH` | Team repository root. Default: current folder |
| `--settings DIR` | Folder holding a trusted `keystone.yaml` and `.keystone`, such as a copy from the base commit. `audit` reads its skips, settings and baseline from it and `scan` its baseline, so a change under review cannot alter them |
| `--skip NAME` | Switch off a rule group, feature or gate stage for this run. Repeatable |
| `--reason TEXT` | Why. Required whenever something is skipped |

`--source`, `--repo` and `--settings` go before the command. `--skip` and `--reason` may go before or after it.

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

## Uninstall and the machine list

`keystone uninstall` removes only what Keystone wrote: files whose generated header still matches, `keystone.yaml` and `.keystone/`. A generated file you edited by hand is kept and named. Your own `AGENTS.md`, `CLAUDE.md`, Copilot or Cursor file gets its original back from `.keystone/backup/`, which sync fills before it first adds a link block, or loses only the link block if you changed it since. Run it without `--yes` first to see the plan, then commit the result.

```text
keystone uninstall                       # current repository, dry run
keystone uninstall --path D:\code\orders --yes
```

`init` and `sync` record each repository in a list kept in your user settings folder (`KEYSTONE_HOME` overrides it). The list never leaves the machine. `keystone repos` shows it, with each repository's state worked out offline: up to date, stale, hand-edited, missing or unreadable. `keystone repos --find D:\code` adds repositories set up before the list existed.

## Team rules

`keystone rule` adds your team's own rules on top of the central ones. They live in `.keystone/rules/team.yaml`, numbered `TEAM-001` upwards, and `keystone sync` writes them into `AGENTS.md` under "Team rules".

```bash
keystone rule add --text "Every new endpoint has a rate limit." --why "Abuse protection." --severity must --applies-to python
keystone rule edit TEAM-001 --text "Every public endpoint has a rate limit."
keystone rule edit PY-011 --severity must --reason "Payments code"   # tighten a central Should rule
keystone rule disable JAVA-009 --reason "Legacy module, migration planned"
keystone rule list
keystone sync
```

Rules can only get stricter. A central rule can be tightened from Should to Must, but not otherwise edited. Only an overridable Should rule can be disabled, and it needs a reason. A Must rule, or any rule marked locked on the [rules page](rules.md), is refused. An org or platform team can share rules across repositories: name their files in `keystone.yaml` under `rules.org` and `rules.team`. They are merged before the repository's own file, and a repository cannot weaken them.

Some rules carry the `gate only` label on the [rules page](rules.md). The pipeline checks them with a formatter or linter, so they are left out of `AGENTS.md` to keep it short. They still apply.
