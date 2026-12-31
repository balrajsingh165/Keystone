---
title: Keystone
description: One set of rules for every AI coding tool, every stack and every repository, checked in CI.
hide:
  - navigation
  - toc
---

<div class="ks-hero" markdown>
<div class="ks-hero__inner" markdown>
<img class="ks-hero__logo" src="assets/logo.svg" alt="Keystone logo">
<div class="ks-hero__text" markdown>
<span class="ks-hero__eyebrow">AI Code Guardrails · v0.6.0</span>

# One rulebook for every AI coding tool

<p class="ks-hero__tagline">Keystone writes the same short rules into every repository, for every AI tool your teams use, and checks them in CI.</p>

[Get started](install.md){ .md-button .md-button--primary }
[GitHub](https://github.com/balrajsingh165/Keystone){ .md-button }
</div>
</div>
</div>

## What it does

- **One source.** All rules live in one central place: `MASTER.md`, a short handbook, and the full specification in `spec/`. Keystone renders them into each repository as `AGENTS.md`, `CLAUDE.md`, skill folders and tool rule files for Claude Code, GitHub Copilot, Codex and Cursor.
- **No drift.** Every generated file carries a content hash. `keystone check` fails in CI if a file is missing, stale or edited by hand.
- **The Keystone standard.** Small functions, shallow nesting, no recursion, bounded loops, fail-fast checks, no shared mutable state, zero warnings.
- **Docstrings, not comments.** `keystone index` writes `.keystone/index.md`, a map of every public unit and its docstring, so the AI reads the map instead of the whole codebase.
- **A pipeline gate.** CI stages for lint, patterns, tests, dependencies and more. New repositories start in observe mode, so nothing blocks on day one.
- **Stacks:** Java, React, Python, Go, Node.js, Rust, Kotlin, Solidity, and a generic pack for anything else. `init` and `audit` name any code no pack checks.

## Quick start

=== "Windows (PowerShell)"

    ```powershell
    irm https://github.com/balrajsingh165/Keystone/releases/latest/download/install.ps1 | iex
    ```

=== "macOS and Linux"

    ```bash
    curl -fsSL https://github.com/balrajsingh165/Keystone/releases/latest/download/install.sh | sh
    ```

Then, in your repository:

```bash
keystone init    # detects your stack, writes keystone.yaml
keystone sync    # writes AGENTS.md, tool files, skills, gate
```

Commit the result and add `keystone check` to CI. Details: [Install and quick start](install.md).
