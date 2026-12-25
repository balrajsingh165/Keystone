---
title: Keystone — AI Code Guardrails
description: One rulebook for every AI coding tool, every stack and every repository, enforced by a pipeline gate.
hide:
  - navigation
  - toc
---

<div class="ks-hero" markdown>
<div class="ks-hero__inner" markdown>
<img class="ks-hero__logo" src="assets/logo.svg" alt="Keystone logo: an arch held by an amber keystone">
<div class="ks-hero__text" markdown>
<span class="ks-hero__eyebrow">AI Code Guardrails · v0.2.0</span>

# The stone that holds every AI-written change in place

<p class="ks-hero__tagline">Keystone gives every AI coding tool in your organisation the same short, checkable rulebook. It renders the rules, skills and golden examples into each team repository, keeps them drift-proof with content hashes, and enforces what matters in a pipeline gate.</p>

[Get started :material-arrow-right:](getting-started/index.md){ .md-button .md-button--primary }
[View on GitHub :fontawesome-brands-github:](https://github.com/balrajsingh165/Keystone){ .md-button }
</div>
</div>
</div>

<div class="ks-stats" markdown>
<div class="ks-stat"><strong>115</strong><span>live rules in 7 packs</span></div>
<div class="ks-stat"><strong>10</strong><span>on-demand skills</span></div>
<div class="ks-stat"><strong>26</strong><span>golden examples</span></div>
<div class="ks-stat"><strong>13</strong><span>gate stages</span></div>
<div class="ks-stat"><strong>55</strong><span>Semgrep rules</span></div>
<div class="ks-stat"><strong>4</strong><span>AI tools supported</span></div>
</div>

## Why Keystone

Every team uses AI to write code, and no team controls what the AI writes. Output style differs per developer, the AI rebuilds what already exists, reads half the codebase and still guesses, and standards live in people's heads. Keystone turns those standards into files and checks.

<div class="grid cards" markdown>

-   :material-book-open-variant:{ .lg .middle } __One rulebook for all AI tools__

    ---

    Claude Code, GitHub Copilot, Codex and Cursor all read the same generated `AGENTS.md`. Only the sync tool knows about specific tools.

    [:octicons-arrow-right-24: AI tools](guides/ai-tools/index.md)

-   :material-rocket-launch-outline:{ .lg .middle } __Keystone standard rules__

    ---

    Small functions, nesting of 3 or less, no recursion, bounded loops and results, fail-fast checks, no shared mutable state, no metaprogramming, zero warnings.

    [:octicons-arrow-right-24: Core rules](reference/rules/core.md)

-   :material-map-search-outline:{ .lg .middle } __Docstring index__

    ---

    `keystone index` writes `.keystone/index.md`: every public unit with its docstring. The AI reads the map instead of the whole codebase.

    [:octicons-arrow-right-24: Docstring index](guides/docstring-index.md)

-   :material-shield-lock-outline:{ .lg .middle } __Drift-proof sync__

    ---

    Every generated file carries a SHA-256 content hash. `keystone check` fails on a missing, stale or hand-edited file, and on unapproved skills.

    [:octicons-arrow-right-24: Generated-file header](reference/header.md)

-   :material-pipe:{ .lg .middle } __Pipeline gate__

    ---

    Thirteen stages, from drift and secrets to Semgrep, architecture, dependencies, contracts and PR hygiene, for Jenkins or GitHub Actions.

    [:octicons-arrow-right-24: Pipeline gate](guides/pipeline-gate.md)

-   :material-toggle-switch-off-outline:{ .lg .middle } __Skippable, with a reason__

    ---

    Every feature has a skip flag, and every skip needs a stated reason that `check` prints. Security rules and stages G1, G2 and G12 can never be skipped.

    [:octicons-arrow-right-24: Skip flags](guides/skips-and-modes.md)

</div>

## How it flows

```mermaid
flowchart LR
    M[("MASTER.md<br/>single source of truth")] -->|regenerate| C["Central Keystone repo<br/>rules · skills · examples · gate"]
    C -->|"release vX.Y.Z<br/>wheel with bundled content"| K["keystone CLI"]
    K -->|"keystone sync"| T["Team repository<br/>AGENTS.md · CLAUDE.md · skills · index"]
    T -->|reads at session start| A["AI coding tools"]
    A -->|code| P["Pull request"]
    P --> G{"Pipeline gate<br/>G1–G13"}
    G -->|pass| H["Human approval (G12)<br/>and merge"]
    G -->|fail| A
    H -.->|"review comments, gate data,<br/>incidents → rule proposal"| M
```

## Supported stacks and AI tools

=== "Stacks"

    | Stack | Pack | Detected from | Live rules |
    |---|---|---|---|
    | :fontawesome-brands-java: Java | `java` | `pom.xml`, `build.gradle`, `build.gradle.kts` | core + 15 |
    | :fontawesome-brands-react: React | `react` | `package.json` that mentions `"react"` | core + 15 |
    | :fontawesome-brands-python: Python | `python` | `pyproject.toml`, `requirements.txt`, `setup.py` | core + 15 |
    | :fontawesome-brands-golang: Go | `go` | `go.mod` | core + 12 |
    | :fontawesome-brands-node-js: Node.js | `node` | any other `package.json` | core + 12 |
    | :fontawesome-brands-rust: Rust | `rust` | `Cargo.toml` | core + 12 |
    | :material-code-braces: Anything else | `generic` | none of the above | core only |

    [:octicons-arrow-right-24: Stack guides](guides/stacks/index.md)

=== "AI tools"

    | Tool key | What it gets |
    |---|---|
    | `claude-code` | `CLAUDE.md` importing `AGENTS.md`; skills in `.claude/skills/` |
    | `copilot` | `AGENTS.md`; optional `.github/copilot-instructions.md`; skills in `.github/skills/` |
    | `codex` | `AGENTS.md`; skills in `.agents/skills/` |
    | `cursor` | `AGENTS.md`; optional `.cursor/rules/keystone.mdc` |

    Every repository also gets the canonical skill copies in `.keystone/skills/`.

=== "SCM and CI"

    | Setting | Values |
    |---|---|
    | `scm` | `github`, `gitlab`, `bitbucket`, `azure-repos`, `none` |
    | `ci` | `jenkins`, `github-actions`, `none` |
    | `gate_mode` | `observe`, `warn`, `block`, `off` |

## A 30-second quickstart

```bash title="In a team repository"
pip install "keystone-guardrails==0.2.0" # (1)!
keystone init                            # (2)!
keystone sync                            # (3)!
git add -A && git commit -m "Adopt Keystone"
keystone check                           # (4)!
```

1.  Install from your internal package index, or from the GitHub Release wheel URL. **Never** `pip install keystone`: that name on public PyPI is OpenStack Identity.
2.  Detects the stack from build files and writes `keystone.yaml` and `.keystone/repo.md`. Fill both in.
3.  Renders `AGENTS.md`, the tool files, skills, examples, gate pipeline and the docstring index.
4.  Run in CI as gate stage G1. Exit 0 means no drift.

[:octicons-arrow-right-24: Full quickstart](getting-started/quickstart.md){ .md-button }
[:octicons-arrow-right-24: Adoption guide for teams](rollout/adoption.md){ .md-button }

## Where to go next

<div class="grid cards" markdown>

-   :material-account-group-outline:{ .lg .middle } __Adopting Keystone in a team repo__

    ---

    [Concepts](getting-started/concepts.md) · [Quickstart](getting-started/quickstart.md) · [keystone.yaml](guides/configuration.md) · [Adoption guide](rollout/adoption.md)

-   :material-wrench-outline:{ .lg .middle } __Maintaining the central repo__

    ---

    [Architecture](maintainers/architecture.md) · [Changing a rule](maintainers/rules.md) · [Testing](maintainers/testing.md) · [MASTER.md](maintainers/master-md.md)

-   :material-server-network:{ .lg .middle } __Releasing and deploying__

    ---

    [Release and distribution](maintainers/release.md) · [CI cookbook](guides/ci-cookbook.md) · [Deploying these docs](maintainers/docs-site.md)

-   :material-console:{ .lg .middle } __Looking something up__

    ---

    [CLI reference](reference/cli.md) · [Cheat sheet](reference/cheat-sheet.md) · [Rules catalogue](reference/rules/index.md) · [Troubleshooting](guides/troubleshooting.md)

</div>
