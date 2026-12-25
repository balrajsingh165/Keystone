# What gets generated

<p class="lead">Every path below comes from <code>tools/keystone/targets.yaml</code> and the sync algorithm. Files marked <em>you</em> are yours; everything else carries a generated header and is owned by the sync tool.</p>

## Always

| Path | Written by | What it is | Turned off by |
|---|---|---|---|
| `keystone.yaml` | **you** (`init`) | The repository's configuration | — |
| `.keystone/repo.md` | **you** (`init`) | Repository context and local rules, max 60 lines | — |
| `AGENTS.md` | sync | The assembled rules: core, stack pack, repo section, commands, skills | — (`tools: []` still writes it) |
| `<folder>/AGENTS.md` | sync | One per `stacks_by_path` folder, with that stack's pack | — |
| `.keystone/index.md` | sync, `keystone index` | The docstring index | `skip.features: [index]` |
| `.keystone/skills/<name>/` | sync | Canonical copy of each selected skill | `skip.features: [skills]` |
| `.keystone/examples/<stack>/` | sync | Golden examples for each stack in use | `skip.features: [examples]` |
| `.keystone/gate/semgrep/*.yaml` | sync | All 28 Semgrep config files | `skip.features: [semgrep]` |

## Per AI tool

=== "claude-code"

    | Path | Notes |
    |---|---|
    | `CLAUDE.md` | Two lines: the header and `@AGENTS.md`, which imports the rules |
    | `<folder>/CLAUDE.md` | One per `stacks_by_path` folder, also importing `@AGENTS.md` |
    | `.claude/skills/<name>/SKILL.md` | One copy of each selected skill |

=== "copilot"

    | Path | Notes |
    |---|---|
    | `.github/skills/<name>/SKILL.md` | One copy of each selected skill |
    | `.github/copilot-instructions.md` | Only when `options.copilot_legacy_instructions: true`; points at `AGENTS.md` |

=== "codex"

    | Path | Notes |
    |---|---|
    | `.agents/skills/<name>/SKILL.md` | One copy of each selected skill |

    Codex reads `AGENTS.md` directly; no extra rules file is written.

=== "cursor"

    | Path | Notes |
    |---|---|
    | `.cursor/rules/keystone.mdc` | Only when `options.cursor_rule_file: true`; `alwaysApply: true`, points at `AGENTS.md` |

    No Cursor skill folder is written (`skills_dir: null`): Cursor users rely on the canonical copy in `.keystone/skills/`, which `AGENTS.md` lists.

## Per SCM (`scm`)

| Value | PR template path |
|---|---|
| `github` | `.github/PULL_REQUEST_TEMPLATE.md` |
| `gitlab` | `.gitlab/merge_request_templates/Default.md` |
| `bitbucket` | `PULL_REQUEST_TEMPLATE.md` |
| `azure-repos` | `.azuredevops/pull_request_template.md` |
| `none` | nothing |

Turned off by `skip.features: [pr_template]`.

## Per CI (`ci`)

| Value | Pipeline file | Also written |
|---|---|---|
| `jenkins` | `Jenkinsfile.keystone` | `.keystone/gate/scripts/*.py` (5 scripts), `.keystone/allow-list.yaml` |
| `github-actions` | `.github/workflows/keystone-gate.yml` | same |
| `none` | nothing | nothing |

Turned off, all three together, by `skip.features: [pipeline]`.

## What lands where: a sample

A Python service with `tools: [claude-code]`, `scm: github`, `ci: jenkins` gets 53 generated files:

```text
.
├── AGENTS.md                      # rules for every AI tool
├── CLAUDE.md                      # @AGENTS.md
├── Jenkinsfile.keystone           # the gate
├── keystone.yaml                  # yours
├── .github/
│   └── PULL_REQUEST_TEMPLATE.md
├── .claude/skills/                # 5 skills for the python stack
│   ├── create-python-service/SKILL.md
│   ├── debug-issue/SKILL.md
│   ├── explain-change/SKILL.md
│   ├── review-my-code/SKILL.md
│   └── write-spec/SKILL.md
└── .keystone/
    ├── repo.md                    # yours
    ├── index.md                   # docstring index
    ├── allow-list.yaml            # approved dependencies (G8)
    ├── skills/                    # canonical copies of the same 5 skills
    ├── examples/python/           # 4 golden examples
    └── gate/
        ├── scripts/               # 5 gate scripts (G8–G11)
        └── semgrep/               # 28 Semgrep files (G4)
```

## Anatomy of `AGENTS.md`

The sync tool assembles it in this order. The whole file must stay under **220 lines**; `sync` fails with exit 2 if it would not.

1. Generated header
2. **How to work**: seven numbered steps (six when the `index` feature is skipped, which drops "Read `.keystone/index.md` first")
3. **Non-negotiable rules**: every rendered Must rule, core first, then the stack pack, each in ID order
4. **Strong defaults**: every rendered Should rule (and every trial rule), same order
5. **About this repository**: `.keystone/repo.md` verbatim (nested files say "See `AGENTS.md` at the repository root.")
6. **Commands**: `commands.build`, `commands.test`, `commands.lint`
7. **Skills**: one line per selected skill with its description (omitted when no skill is selected)
8. **Examples**: pointer to `.keystone/examples/` (omitted when `examples` is skipped)
9. **When you are unsure**: stop and ask

Rule text is rendered with thresholds filled in: `MAX_FUNCTION_LINES` appears as `40`.

!!! example "Rendered sizes in v0.2.0"
    `keystone build` renders every stack with `claude-code`: Java, React and Python `AGENTS.md` are 121 lines; Go, Node.js and Rust 118; generic 105. All under the 220-line cap.

## What sync deletes

After writing, `sync` deletes every file in a location it manages that it no longer produces, **but only if that file carries a generated header**. Examples: you remove `copilot` from `tools` and `.github/skills/` disappears; you skip `examples` and `.keystone/examples/` goes. Empty parent folders are removed too. A file without a header is never touched; if one sits where sync wants to write, sync prints:

```text
Not overwritten (no generated header): AGENTS.md. Move it aside and run sync again.
```

and exits 1.

## What sync never generates

The linter configurations in `gate/` (ESLint, Ruff, golangci-lint, Clippy, ArchUnit, dependency-cruiser) are **not** copied by sync. Each team adopts the one for its stack by hand: see [Linters per stack](../guides/linters.md).
