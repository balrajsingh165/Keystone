# keystone.yaml

<p class="lead">Every key, its default and its allowed values, derived from <code>schema/keystone-config.schema.json</code> and the code that reads it. Unknown keys are rejected.</p>

## A complete example

```yaml title="keystone.yaml"
keystone_version: "0.2"           # (1)!
stacks: [java]                    # (2)!
tools: [copilot, claude-code]     # (3)!
scm: github
ci: jenkins
gate_mode: observe                # (4)!
gate_modes: {G4: block}
default_branch: main

repo:
  name: loan-origination-service
  owner_team: lending-platform
  criticality: high
  critical_paths:
    - src/main/java/**/payment/**

commands:                         # (5)!
  build: ./mvnw -q -DskipTests package
  test: ./mvnw -q test
  lint: ./mvnw -q checkstyle:check

skills:                           # (6)!
  - review-my-code
  - write-spec
  - explain-change
  - debug-issue
  - create-java-api

overrides:
  disabled_rules:
    - id: JAVA-015
      reason: Legacy package layout, migration planned for Q2

options:
  copilot_legacy_instructions: false
  cursor_rule_file: false

skip:
  reason: ""
  rule_groups: []
  features: []
  gate_stages: []

index:
  include: ["**/*"]
  exclude: ["src/main/java/**/generated/*"]
  include_tests: false
```

1.  A **string** `major.minor`. Write it in quotes: an unquoted `0.2` is a YAML number and fails validation.
2.  Or `stacks_by_path` for a monorepo, never both.
3.  `[]` writes only `AGENTS.md` and no tool-specific files.
4.  `off` may be written bare or quoted. YAML reads a bare `off` as the boolean `false`; Keystone and both pipelines treat that as `"off"`.
5.  Copied into `AGENTS.md`. The gate runs `lint` as G3 and `test` as G6.
6.  Omit the key to receive every skill for your stacks.

## Top-level keys

| Key | Required | Type and allowed values | Default when omitted | Used by |
|---|---|---|---|---|
| `keystone_version` | **yes** | string matching `^[0-9]+\.[0-9]+$` | — | `check` (support window), `propose`, `status` |
| `stacks` | one of the two | list of `java`, `react`, `python`, `go`, `node`, `rust`, `generic`; at least one; unique | — | rule packs, skills, examples |
| `stacks_by_path` | one of the two | map of folder → stack list | — | nested `AGENTS.md` per folder |
| `tools` | no | list of `copilot`, `claude-code`, `cursor`, `codex`; unique | `[copilot, claude-code, cursor, codex]` | tool files and skill folders |
| `scm` | no | `github`, `gitlab`, `bitbucket`, `azure-repos`, `none` | `github` | PR template path |
| `ci` | no | `jenkins`, `github-actions`, `none` | `jenkins` | gate pipeline file |
| `gate_mode` | no | `observe`, `warn`, `block`, `"off"` | `observe` | every gate stage |
| `gate_modes` | no | map of `G3`–`G11` or `G13` → `observe`, `warn`, `block` | `{}` | per-stage mode |
| `default_branch` | **yes** | non-empty string | — | `keystone status` |
| `repo` | **yes** | object, below | — | `AGENTS.md` title |
| `commands` | **yes** | object, below | — | `AGENTS.md`, G3, G6 |
| `skills` | no | list of skill names (`^[a-z0-9-]+$`) | every skill whose stacks include yours | skill folders, `AGENTS.md` |
| `overrides` | no | object, below | none | rule selection |
| `options` | no | object, below | both `false` | optional tool files |
| `skip` | no | object, below | nothing skipped | skips |
| `index` | no | object, below | everything indexed except tests | `index`, `audit --all`, `check` |

The defaults for `tools`, `scm`, `ci` and `gate_mode` are the organisation defaults in `tools/keystone/catalogue.yaml` (`org.defaults`), merged in for any key you leave out.

## `stacks` and `stacks_by_path`

=== "Single project"

    ```yaml
    stacks: [python]
    ```

    One root `AGENTS.md` with the core pack and the Python pack. Several stacks are allowed: `stacks: [node, react]`.

=== "Monorepo"

    ```yaml
    stacks_by_path:
      services/payments: [java]
      web/portal: [react]
      jobs/reconciliation: [python]
    ```

    The root `AGENTS.md` carries the core rules only; each folder gets a nested `AGENTS.md` with its stack pack. Folder names must not start with `/` or `.`, must not contain `\`, and must not end with `/`. At least one entry.

Setting both, or neither, fails with `Config error: (root): {…} is not valid under any of the given schemas`.

`generic` has no pack: a `generic` repository receives the core rules only, and every skill listed for all stacks.

## `repo`

| Key | Required | Values | Notes |
|---|---|---|---|
| `name` | **yes** | non-empty string | Appears as `# Working in <name>` in `AGENTS.md`; nested files add ` (<folder>)` |
| `owner_team` | **yes** | non-empty string | `init` writes the placeholder `<team>` |
| `criticality` | **yes** | `high`, `medium`, `low` | Informational; `init` writes `medium` |
| `critical_paths` | no | list of strings | Paths that need two approvals (G12). Informational for the CLI: configure the two approvals in CODEOWNERS and branch protection |

No other keys are allowed under `repo`.

## `commands`

| Key | Required | Used by |
|---|---|---|
| `build` | **yes** | `AGENTS.md` *Commands* block |
| `test` | **yes** | `AGENTS.md`; gate stage G6 |
| `lint` | **yes** | `AGENTS.md`; gate stage G3 |

Each is a string run by the shell in CI. `init` writes `<build command>`, `<test command>` and `<lint command>`: replace them, or G3 and G6 will fail.

## `skills`

Omit the key to receive every skill whose catalogue stacks include one of your stacks: the four all-stack skills (`review-my-code`, `write-spec`, `explain-change`, `debug-issue`) plus the `create-*` skill for each of your stacks. List names to choose exactly. An unknown name fails with `Config error: skills: unknown skill <name>`. A listed skill does not have to match your stack.

!!! warning "`skills: []` does not mean no skills"
    An empty list is treated the same as an omitted key, so you receive every skill for your stacks. To receive none, skip the feature: `skip.features: [skills]` with a reason.

## `overrides.disabled_rules`

Leave out individual **Should** rules, each with a reason:

```yaml
overrides:
  disabled_rules:
    - id: PY-011
      reason: Generated parsers exceed the function length; tracked in a ticket
```

| Condition | Result |
|---|---|
| Rule is Should and `overridable: true`, reason given | Left out of `AGENTS.md` |
| Rule is Must | `Config error: overrides/disabled_rules: <ID> is a Must or non-overridable rule and cannot be disabled` (exit 2) |
| Rule has `overridable: false` | same error |
| Unknown ID | `Config error: overrides/disabled_rules: unknown rule <ID>` |
| `reason` missing or empty | schema error naming `overrides/disabled_rules/<n>` |

The count of disabled rules appears in the adoption report.

## `options`

| Key | Default | Effect |
|---|---|---|
| `copilot_legacy_instructions` | `false` | With `copilot` in `tools`, also write `.github/copilot-instructions.md`, a pointer to `AGENTS.md` |
| `cursor_rule_file` | `false` | With `cursor` in `tools`, also write `.cursor/rules/keystone.mdc` (`alwaysApply: true`), a pointer to `AGENTS.md` |

## `skip`

```yaml
skip:
  reason: "Legacy module, migration planned for Q3"   # required when anything is skipped
  rule_groups: [standard]          # standard | docstrings | readability | performance
  features: [examples]         # index | examples | skills | pr_template | semgrep | pipeline
  gate_stages: [G7]            # G3–G11, G13
```

Every list is optional and unique. A name in the wrong list fails (`Config error: skip/features/0: 'standard' is not one of [...]`), and anything skipped without a reason fails with `Config error: skip/reason: every skip needs a reason`. The full rules: [Skip flags and gate modes](skips-and-modes.md).

## `gate_mode` and `gate_modes`

`gate_mode` sets every stage; `gate_modes` overrides single stages. Only `G3`–`G11` and `G13` may appear in `gate_modes`, with `observe`, `warn` or `block`. `G1`, `G2` and `G12` cannot be listed. See [Pipeline gate](pipeline-gate.md#modes).

## `index`

| Key | Default | Meaning |
|---|---|---|
| `include` | every file (`["**/*", "*"]`) | Patterns a path must match to be indexed |
| `exclude` | `[]` | Patterns that remove a path |
| `include_tests` | `false` | Index test files too |

Patterns are matched with Python's `fnmatch` against the repository-relative path with forward slashes, so `*` also matches `/`: `app/generated/*` excludes everything below `app/generated/`. The same settings choose the files `keystone audit --all` reads. See [Docstring index](docstring-index.md).

## Validation and exit codes

`keystone.yaml` is validated against `schema/keystone-config.schema.json` before any command that reads it. The first, most relevant error is printed as `Config error: <path>: <message>`, where `<path>` is the slash-separated location (`(root)` for the top level), and the command exits **2**. Common cases are listed in [Troubleshooting](troubleshooting.md#configuration-errors).
