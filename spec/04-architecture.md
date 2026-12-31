# Keystone specification, section 4: Architecture

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

## 4. Architecture

### 4.1 Components

| # | Component | What it does | Owner |
|---|---|---|---|
| 1 | Central Keystone repository | Holds rules, skills, examples, templates, gate configs, evals | Platform team |
| 2 | Sync tool (`keystone` CLI) | Renders the right files into each team repository and opens update PRs | Platform team |
| 3 | Team repository files | `keystone.yaml`, `.keystone/repo.md`, generated instruction files and skill folders | Product team owns the first two; the rest are generated |
| 4 | AI coding tools | Read the instruction files at session start and load skills on demand | Each developer |
| 5 | Pipeline gate | Runs checks mapped to rule IDs on every PR | Platform team defines; product team runs |
| 6 | Evaluation set | Benchmark tasks that measure whether a rule changes AI output | Stack owners |
| 7 | Feedback loop | Review comments, gate failures and incidents become rule proposals | Champions and stack owners |

### 4.2 Flow

```mermaid
flowchart TD
    M[MASTER.md] -->|regenerate| R[Central Keystone repo]
    R -->|release vX.Y.Z| S[Sync tool]
    S -->|update PR| T[Team repositories]
    T -->|instruction files and skills| A[AI coding tools]
    A -->|code| P[Pull request]
    P --> G[Pipeline gate]
    G -->|pass| H[Human approval and merge]
    G -->|fail| A
    H --> F[Review comments, gate data, incidents]
    F -->|rule proposal| M
```

### 4.3 Central repository tree

```text
keystone/
├── MASTER.md                      # the handbook
├── spec/                          # the specification, one file per section
├── README.md
├── CHANGELOG.md
├── CODEOWNERS
├── VERSION
├── schema/
│   ├── rule.schema.json
│   └── keystone-config.schema.json
├── rules/
│   ├── core.yaml
│   ├── java.yaml
│   ├── react.yaml
│   ├── python.yaml
│   ├── go.yaml
│   ├── node.yaml
│   ├── rust.yaml
│   ├── kotlin.yaml
│   └── solidity.yaml
├── templates/
│   ├── AGENTS.md.tmpl
│   ├── CLAUDE.md.tmpl
│   ├── copilot-instructions.md.tmpl
│   ├── cursor-rule.mdc.tmpl
│   ├── SPEC.md
│   └── PULL_REQUEST_TEMPLATE.md
├── examples/
│   ├── java/
│   ├── react/
│   ├── python/
│   ├── go/
│   ├── node/
│   ├── rust/
│   ├── kotlin/
│   └── solidity/
├── skills/
│   ├── review-my-code/SKILL.md
│   ├── write-spec/SKILL.md
│   ├── explain-change/SKILL.md
│   ├── debug-issue/SKILL.md
│   ├── create-java-api/SKILL.md
│   ├── create-react-screen/SKILL.md
│   ├── create-python-service/SKILL.md
│   ├── create-go-service/SKILL.md
│   ├── create-node-api/SKILL.md
│   ├── create-rust-service/SKILL.md
│   ├── create-kotlin-service/SKILL.md
│   └── create-solidity-contract/SKILL.md
├── .github/workflows/
│   ├── ci.yml                     # every push: lint, tests, rule tests, docs build
│   └── release.yml                # tag vX.Y.Z: executables per platform, GitHub Release
├── LICENSE, NOTICE                # Apache License 2.0 and the copyright notice
├── install.sh, install.ps1        # one-line installers for the released executable
├── action.yml                     # GitHub Action that installs the executable
├── vercel.json                    # documentation site build on Vercel
├── mkdocs.yml                     # documentation site settings
├── website/                       # documentation site pages (hand-maintained)
├── overrides/                     # documentation theme override: the Fortiqo products bar
├── tools/
│   └── keystone/                  # the CLI, its tests, and release.py (executables, bill of materials, offline kit)
├── gate/
│   ├── semgrep/
│   ├── archunit/
│   ├── eslint/
│   ├── ruff/
│   ├── golangci/
│   ├── clippy/
│   ├── detekt/
│   ├── slither/
│   ├── solhint/
│   ├── scripts/
│   ├── pipeline/
│   └── allow-list.yaml
├── evals/
│   ├── tasks/{java,react,python,go,node,rust,kotlin,solidity}/
│   ├── fixtures/{java-service,react-app,python-service,go-service,node-service,rust-service,kotlin-service,solidity-contracts}/
│   ├── run.md
│   └── report.tmpl.md
└── docs/
    ├── governance.md
    ├── security.md
    ├── metrics.md
    ├── rollout.md
    └── risks.md
```

### 4.4 What lands in a team repository

| File | Written by | Purpose |
|---|---|---|
| `keystone.yaml` | Product team | States the stack, tools, rulebook version and commands |
| `.keystone/repo.md` | Product team | Up to `MAX_REPO_SECTION_LINES` lines of repo-specific rules and context |
| `AGENTS.md` | Sync tool | The assembled rules: core, stack pack, repo section |
| Tool-specific instruction files | Sync tool | See section 7.5 |
| Skill folders | Sync tool | A canonical copy in `.keystone/skills/` plus one copy per AI tool in use, see section 7.5 |
| `.keystone/examples/` | Sync tool | Golden examples for the repository's stack, section 8 |
| `.keystone/index.md` | `keystone index` | The docstring index the AI reads instead of the source, section 10.12 |
| `Jenkinsfile.keystone` or `.github/workflows/keystone-gate.yml` | Sync tool | The gate pipeline for the repository's `ci`, section 11 |
| `.github/PULL_REQUEST_TEMPLATE.md` or SCM equivalent | Sync tool | Section 13.2 |
| `docs/specs/` | Product team | One spec per non-trivial change, section 13.1 |
