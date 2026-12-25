# CLI reference

<p class="lead"><code>keystone</code>, installed by the <code>keystone-guardrails</code> distribution. Python 3.11+.</p>

```text
usage: keystone [-h] [--source SOURCE] [--repo REPO] [--skip SKIP]
                [--reason REASON]
                {init,sync,check,index,audit,lint,build,propose,status} ...
```

## Global options

`--source` and `--repo` go **before** the command. `--skip` and `--reason` may go before or after it: `keystone check --skip standard --reason "…"`.

| Option | Default | Meaning |
|---|---|---|
| `--source PATH` | see lookup order | Path to the central Keystone content. Lookup order: `--source`, `KEYSTONE_SOURCE`, the checkout the CLI runs from, the bundled copy in the wheel |
| `--repo PATH` | `.` | Team repository root, for `init`, `sync`, `check`, `index` and `audit` |
| `--skip NAME` | none | Switch off a rule group, feature or gate stage for this run; repeatable. Added to `keystone.yaml`'s `skip` block. Used by `sync`, `check`, `index` and `audit` |
| `--reason TEXT` | `skip.reason` | Why the skips are needed; required when anything is skipped |
| `-h`, `--help` | | Help for the CLI or for a command (`keystone audit --help`) |

Environment: `KEYSTONE_SOURCE` (path to the central content).

## Exit codes

| Code | Meaning |
|---|---|
| `0` | Clean |
| `1` | Drift or violation |
| `2` | Configuration error (including command-line usage errors) |
| `3` | Internal error |

## Team repository commands

### `keystone init`

Detect the stack and create `keystone.yaml` and `.keystone/repo.md`.

```text
keystone init [--stacks STACKS] [--tools TOOLS]
```

| Option | Meaning |
|---|---|
| `--stacks` | Comma-separated stacks; detected from build files when omitted ([rules](../guides/monorepos.md)) |
| `--tools` | Comma-separated: `copilot`, `claude-code`, `cursor`, `codex`. When omitted and stdin is a terminal, `init` asks; otherwise it uses the organisation default (all four) |

Writes `keystone.yaml` with `keystone_version` set to the release's `major.minor`, the detected stacks, the chosen tools, the organisation's `scm`, `ci` and `gate_mode`, `default_branch: main`, placeholder `repo` and `commands`, empty `overrides`, and both `options` off. Refuses (exit 2) if either file exists.

```console
$ keystone init --tools claude-code
Stacks: .: python
Created keystone.yaml, .keystone/repo.md. Fill them in, then run keystone sync.
```

### `keystone sync`

Render every generated file and the docstring index; delete generated files no longer produced.

```console
$ keystone sync
53 written, 0 unchanged, 0 deleted.
```

Prints the active skips on a last line. Exit 1 if a file without a generated header blocked a write (`Not overwritten (no generated header): <path>. …` on stderr). Exit 2 on a configuration error or a cap (repo.md over 60 lines, an `AGENTS.md` of 220 lines or more). Deterministic: the same inputs give byte-identical files, and no timestamps.

### `keystone check`

Fail if generated files are missing, stale or hand-edited. Gate stage G1.

| Problem printed | Cause |
|---|---|
| `Keystone <v> is no longer supported. Merge the update PR.` | `keystone_version` older than the previous minor |
| `Missing: <path>. Run keystone sync.` | An expected file is absent (`Run keystone index.` for the index) |
| `Hand-edited: <path>. Edit .keystone/repo.md or raise a rule proposal instead.` | Header hash does not match the content |
| `Stale index. Run keystone index.` | The index does not match the source |
| `Stale: <path>. Run keystone sync.` | Content differs from what this version renders, or a generated file is no longer produced |
| `<file> refers to <ID>, which cannot be changed locally.` | `repo.md` or a hand-written nested `AGENTS.md` mentions a locked rule |
| `Unapproved skill: <path>.` | A skill folder that did not come from the central repository |
| `repo.md is <n> lines; the cap is <cap>.` / `… would be <n> lines; …` | A cap is exceeded |

Prints every problem, then the active skips (`Skipped: … (reason: …)`). Exit 0 when clean, 1 with problems, 2 on a configuration error.

### `keystone index`

Write `.keystone/index.md` from docstrings and public signatures.

```console
$ keystone index
Wrote: .keystone/index.md
```

Prints `Unchanged: …` when nothing changed and `Index skipped.` when the `index` feature is skipped. Exit 0. See [Docstring index](../guides/docstring-index.md).

### `keystone audit`

Fail on missing docstrings or on comments (CORE-025). Gate stage G13.

```text
keystone audit [--base BASE] [--all]
```

| Option | Meaning |
|---|---|
| `--base REF` | Audit only files added or changed since this git ref, including uncommitted changes |
| `--all` | Audit every source file (the default when `--base` is not given; wins over `--base`) |

Prints each finding in four lines, then `<n> finding(s).` Exit 0 clean, 1 with findings, 2 on configuration error. Runs without `keystone.yaml` too; with one, honours the `docstrings` skip and the `index` settings. See [Code audit](../guides/code-audit.md).

## Central repository commands

### `keystone lint`

Validate the central repository: rule schema, unique and never-reused IDs, caps, Must-rule enforcement, owners, `review_by` dates, rule-text length, skills, examples, rendered `AGENTS.md` size, and a scan for identifier-like values and secrets. Prints each problem; exit 0 or 1. See [Testing](../maintainers/testing.md).

### `keystone build`

Render every stack and tool combination (7 stacks × 4 tools) into a folder for inspection, using a sample configuration with every option on.

```text
keystone build [--out OUT]       # default: dist
```

```console
$ keystone build
java/claude-code/AGENTS.md: 121 lines
...
generic/cursor/AGENTS.md: 105 lines
```

### `keystone propose`

Open an update PR in every repository listed in `registry.yaml`.

```text
keystone propose [--since SINCE] [--dry-run]
```

| Option | Meaning |
|---|---|
| `--since REF` | git ref of the previous release; rules are compared with it for the PR body (without it, every rule counts as added) |
| `--dry-run` | Print `<repo>: would open 'keystone: update to v<version>'` for each repository and change nothing |

For each repository it clones with `gh repo clone … --depth 1`, creates branch `keystone/update-v<version>`, sets `keystone_version`, runs `sync`, commits `keystone: update to v<version>`, pushes and opens the PR with `gh pr create`. The PR body lists rules added, changed and retired with each rule's `why`, and says whether the gate may newly fail open PRs. Needs `git` and an authenticated `gh`; every call has a 120-second timeout.

### `keystone status`

Print the adoption report: one line per registered repository.

| Column | Source |
|---|---|
| `repository`, `team` | `registry.yaml` |
| `version` | `keystone_version` from the repository's `keystone.yaml` (via the GitHub API) |
| `behind_by` | minor releases newer than the pin, from the central repository's `v*` tags |
| `check` | state of the `keystone-check` commit status on the default branch, or `unknown` |
| `gate_mode` | `registry.yaml` entry |
| `open_waivers` | count of `waivers` in the registry entry, with the oldest `expires` |
| `disabled_rules` | count of `overrides.disabled_rules` |

Prints `No repositories registered.` when the list is empty.

```yaml title="registry.yaml"
repositories:
  - repo: example-org/loan-quote-service
    team: lending-platform
    gate_mode: warn
    waivers:
      - rule: CORE-016
        expires: 2027-01-20
```
