# Quickstart in a team repository

<p class="lead">From a clean repository to Keystone in observe mode, in six steps.</p>

- [x] Python 3.11+ and `keystone-guardrails` installed ([Installation](installation.md))
- [x] You are at the root of the team repository, on a branch
- [ ] Steps 1–6 below

## 1. Initialise

```console
$ keystone init
Tools (copilot, claude-code, cursor, codex) [copilot, claude-code, cursor, codex]: claude-code, copilot
Stacks: .: python
Created keystone.yaml, .keystone/repo.md. Fill them in, then run keystone sync.
```

`init` detects the stack from build files ([detection rules](../guides/monorepos.md)), asks which AI tools you use, and writes two files. It refuses to run if either already exists.

| Flag | Effect |
|---|---|
| `--stacks java,react` | Skip detection and use these stacks for the whole repository |
| `--tools claude-code,copilot` | Skip the question; `copilot`, `claude-code`, `cursor`, `codex` |

!!! note "Non-interactive runs"
    `init` only asks for tools when standard input is a terminal and `--tools` is not given. Otherwise it uses the organisation defaults: all four tools.

## 2. Fill in `keystone.yaml`

`init` writes placeholders. Replace them:

```yaml title="keystone.yaml" hl_lines="11-12 16-18"
keystone_version: '0.2'
stacks:
- python
tools:
- claude-code
- copilot
scm: github
ci: jenkins
gate_mode: observe
default_branch: main
repo:
  name: loan-quote-service
  owner_team: <team>              # (1)!
  criticality: medium
  critical_paths: []
commands:
  build: python -m build
  test: pytest -q
  lint: ruff check .
overrides:
  disabled_rules: []
options:
  copilot_legacy_instructions: false
  cursor_rule_file: false
```

1.  Replace `<team>` with your team's name, for example `lending-platform`. `criticality` is `high`, `medium` or `low`.

The commands are copied into `AGENTS.md` so the AI runs the real build, tests and lint, and the gate runs `commands.lint` as G3 and `commands.test` as G6. Every key is described in [keystone.yaml](../guides/configuration.md).

## 3. Write `.keystone/repo.md`

This is the only place for repository-specific context and rules. It is copied verbatim into `AGENTS.md` under *About this repository*, and it must stay within **60 lines**.

```markdown title=".keystone/repo.md"
## What this service does
Returns loan quotes to the web and mobile apps from the pricing tables.

## Boundaries
- Systems this code may call: pricing-tables API, customer-profile API
- Systems this code must never call directly: the core banking ledger
- Data this service owns: quote requests and issued quotes

## Where things are
- Entry points: app/api/
- Shared code to reuse first: app/shared/money.py, app/shared/http.py
- Generated code, do not edit: app/generated/

## Local rules
- Quotes expire after 15 minutes; never cache them longer.

## Known traps
- Rates are stored in basis points on purpose; do not convert them to floats.
```

!!! warning "Do not mention locked rule IDs"
    If `repo.md` mentions the ID of any rule with `overridable: false` (for example `CORE-004`), `keystone check` fails with `.keystone/repo.md refers to CORE-004, which cannot be changed locally.` Describe the local situation without quoting the ID.

## 4. Sync

```console
$ keystone sync
53 written, 0 unchanged, 0 deleted.
```

`sync` renders every generated file, writes the docstring index and deletes generated files that are no longer needed. It is safe to run repeatedly: a second run reports everything unchanged. See [What gets generated](generated-files.md).

## 5. Commit

Commit **everything**: `keystone.yaml`, `.keystone/` (including `index.md`), `AGENTS.md`, the tool files and skill folders, the PR template and the gate pipeline.

```bash
git add -A
git commit -m "Adopt Keystone 0.2 in observe mode"
```

!!! tip "Protect the files with CODEOWNERS"
    Add `AGENTS.md`, `CLAUDE.md`, tool rule files, skill folders and `keystone.yaml` to your `CODEOWNERS` so a change needs your champion's review. This is part of the [security model](../guides/security-model.md).

## 6. Check in CI

```console
$ keystone check
$ echo $?
0
```

`check` is gate stage G1. The generated pipeline already runs it, along with the other stages, in **observe** mode: nothing blocks while you collect a baseline.

=== "Jenkins (default)"

    The sync wrote `Jenkinsfile.keystone`. Point a multibranch pipeline job at it. Full setup: [CI cookbook → Jenkins](../guides/ci-cookbook.md#jenkins).

=== "GitHub Actions"

    Set `ci: github-actions` in `keystone.yaml`, run `keystone sync`, and set the repository variable `KEYSTONE_PIP_SPEC`. Full setup: [CI cookbook → GitHub Actions](../guides/ci-cookbook.md#github-actions).

## Day-to-day loop

| When | Run |
|---|---|
| You changed a docstring or added a public unit | `keystone index` |
| You changed `keystone.yaml` or `repo.md` | `keystone sync` |
| Before pushing | `keystone check` and `keystone audit --base origin/main` |
| A Keystone update PR arrives | Review the rule changes listed in it and merge |

!!! success "Done"
    Your repository now gives every AI tool the same rules, skills and examples, and the gate is collecting a baseline. Next: read the [adoption guide](../rollout/adoption.md) for moving from observe to warn to block.
