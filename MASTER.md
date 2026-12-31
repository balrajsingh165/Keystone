# MASTER.md — Keystone (AI Code Guardrails)

> The single source of truth for the shared AI rulebook, skills, sync tool, pipeline gate, evaluation set, governance and rollout. Every other file in the project is generated from this one.

| Field | Value |
|---|---|
| Version | 0.4.2 |
| Status | Draft for pilot |
| Owner | `{{PLATFORM_LEAD}}` |
| Applies to | Every team at `{{ORG_NAME}}`: full packs for Java, React, Python, Go, Node.js, Rust, Kotlin and Solidity; a generic pack for any other language |
| Last reviewed | 2026-12-25 |

---

## Contents

0. How to use this file (regeneration protocol)
1. Parameters
2. Problem, goals and non-goals
3. Principles
4. Architecture
5. Rule model
6. Rule catalogue
7. Instruction file templates
8. Golden examples
9. Skills
10. Sync tool specification
11. Pipeline gate specification
12. Evaluation set
13. Spec and PR templates
14. Governance
15. Security and compliance
16. Metrics
17. Rollout plan
18. Risk register
19. Roadmap after the rulebook
20. Acceptance checklist
21. Glossary and changelog

---

## 0. How to use this file

### 0.1 What this file is

MASTER.md describes one internal platform, **Keystone** (AI Code Guardrails). It holds:

- the full text of every rule the AI coding tools must follow;
- the full text of every skill;
- the specification of the tool that distributes them to team repositories;
- the specification of the pipeline gate that enforces them;
- the evaluation set that proves a rule works;
- the governance, security, metrics and rollout plan.

It is written so that a person can read it as a design document and an AI agent can use it as a build instruction.

### 0.2 The one rule about this file

**Edit MASTER.md, then regenerate. Never edit a generated file by hand.** If a generated file and this file disagree, this file is right and the generated file is a defect.

### 0.3 Regeneration protocol

An agent regenerating the project MUST follow these steps in order.

1. Read this whole file before writing anything.
2. Read section 1. If any parameter marked **Required** still has the value `TBD`, stop and ask for it. Do not guess it.
3. Create the repository tree in section 4.3.
4. Generate files in the order given in section 0.5.
5. Copy rule text from section 6 and skill text from section 9 **verbatim**. Do not reword, merge, drop or add rules.
6. Replace every `{{PLACEHOLDER}}` with the value from section 1.
7. Put the generated-file header (section 10.6) at the top of every generated file.
8. Run the acceptance checklist in section 20. Report the real result of each check. If a check was not run, say "not run".
9. Finish with a summary: files created, files changed, checks passed, checks failed, open questions.

### 0.4 Regeneration prompt

Paste this into the AI coding tool, with MASTER.md attached or present in the repository root.

```text
You are regenerating the keystone repository from MASTER.md.

Follow section 0.3 of MASTER.md exactly.
- MASTER.md is the only source of truth. Do not add rules, skills or
  features that are not in it.
- Copy rule and skill text verbatim.
- If a Required parameter in section 1 is TBD, stop and ask me.
- Generate files in the order in section 0.5.
- When you finish, run the acceptance checklist in section 20 and show
  me the actual output of each check. Do not claim a check passed unless
  you ran it.

Start by listing the parameters you read from section 1 and any that
are missing.
```

For a partial regeneration, add one line, for example: `Regenerate only the Java stack pack and the files that depend on it.`

### 0.5 Generation order and section-to-file map

| Order | Source section | Generated output |
|---|---|---|
| 1 | 4.3 | Empty repository tree, `README.md`, `CODEOWNERS` |
| 2 | 5 | `schema/rule.schema.json`, `schema/keystone-config.schema.json` |
| 3 | 6 | `rules/core.yaml` and one `rules/<stack>.yaml` per full pack |
| 4 | 7 | `templates/AGENTS.md.tmpl`, `templates/CLAUDE.md.tmpl`, `templates/copilot-instructions.md.tmpl`, `templates/cursor-rule.mdc.tmpl` |
| 5 | 8 | `examples/<stack>/*` for every full pack |
| 6 | 9 | `skills/<skill-name>/SKILL.md` for every skill |
| 7 | 10 | `tools/keystone/` (the CLI) and its tests |
| 8 | 11 | `gate/semgrep/*.yaml`, `gate/archunit/*`, `gate/eslint/*`, `gate/ruff/*`, `gate/golangci/*`, `gate/clippy/*`, `gate/pipeline/*`, `gate/scripts/*` |
| 9 | 12 | `evals/tasks/<stack>/*.yaml`, `evals/run.md`, `evals/report.tmpl.md` |
| 10 | 13 | `templates/SPEC.md`, `templates/PULL_REQUEST_TEMPLATE.md` |
| 11 | 14–18 | `docs/governance.md`, `docs/security.md`, `docs/metrics.md`, `docs/rollout.md`, `docs/risks.md` |
| 12 | 21 | `CHANGELOG.md` |

### 0.6 Conventions

- **MUST / MUST NOT** mark requirements. **SHOULD** marks a strong default that needs a stated reason to break.
- `{{NAME}}` is a placeholder filled from section 1.
- Rule IDs look like `CORE-004`, `JAVA-002`, `REACT-003`, `PY-007`. IDs are never reused, even after a rule is retired.
- Items marked *(assumption)* are defaults chosen without knowledge of the bank's setup. Confirm or replace them before the pilot.

---

## 1. Parameters

Fill these in before the first regeneration. `AI_TOOLS`, `SCM`, `CI` and the gate mode are organisation defaults: each repository can change or switch off any of them in its own `keystone.yaml` (section 10.13).

### 1.1 Organisation and tooling

| Key | Value | Required | Notes |
|---|---|---|---|
| `ORG_NAME` | Example Org | Yes | Used in text only |
| `ORG_SLUG` | example | Yes | Used in package names and paths |
| `PLATFORM_NAME` | Keystone | No | |
| `PLATFORM_LEAD` | @platform-lead *(placeholder handle, name TBD)* | Yes | A named person |
| `RULEBOOK_REPO` | keystone | No | Central repository name |
| `AI_TOOLS` | copilot, claude-code, cursor, codex | **Yes** | Any of: `copilot`, `claude-code`, `cursor`, `codex`. Decides which files the sync tool writes |
| `SCM` | GitHub | **Yes** | GitHub, GitLab, Bitbucket or Azure Repos. Decides PR automation and CODEOWNERS syntax |
| `CI` | Jenkins | **Yes** | Jenkins, GitLab CI, GitHub Actions or Azure DevOps. Decides pipeline file format |
| `STATIC_ANALYSIS` | SonarQube *(assumption)* | No | Used for duplication and coverage on new code |
| `SECRET_SCANNER` | gitleaks *(assumption)* | No | |
| `DEFAULT_GATE_MODE` | observe | No | Starting mode for a new repository; each repository sets its own, section 10.13 |
| `INFOSEC_CONTACT` | @infosec-reviewer *(placeholder handle, name TBD)* | Yes | Signs off section 15 and the security rules |

### 1.2 Stack defaults

| Key | Value | Notes |
|---|---|---|
| `JAVA_VERSION` | 17 *(assumption)* | |
| `JAVA_FRAMEWORK` | Spring Boot 3 *(assumption)* | |
| `JAVA_BASE_PACKAGE` | `com.{{ORG_SLUG}}` | |
| `REACT_VERSION` | 18 with TypeScript *(assumption)* | |
| `DESIGN_SYSTEM_PACKAGE` | `@{{ORG_SLUG}}/design-system` *(assumption)* | The shared component library |
| `SHARED_API_DIR` | `src/shared/api` | The only place allowed to make HTTP calls in React |
| `PYTHON_VERSION` | 3.11 *(assumption)* | |
| `PYTHON_FRAMEWORK` | FastAPI with Pydantic v2 *(assumption)* | |
| `GO_VERSION` | 1.24 *(assumption)* | |
| `GO_FRAMEWORK` | `net/http` with `chi` *(assumption)* | |
| `NODE_VERSION` | 22 LTS with TypeScript *(assumption)* | Backend services |
| `NODE_FRAMEWORK` | Express 5 *(assumption)* | |
| `RUST_VERSION` | stable, 2024 edition *(assumption)* | |
| `RUST_FRAMEWORK` | `axum` on `tokio` *(assumption)* | |
| `KOTLIN_VERSION` | 2.1 on JVM 17 *(assumption)* | |
| `KOTLIN_FRAMEWORK` | Spring Boot 3 with coroutines *(assumption)* | |
| `SOLIDITY_VERSION` | 0.8.28 *(assumption)* | The one compiler version every contract pins, SOL-001 |
| `SOLIDITY_TOOLCHAIN` | Foundry, with OpenZeppelin Contracts 5 *(assumption)* | Hardhat projects are detected too |
| `TRACE_STANDARD` | OpenTelemetry, W3C `traceparent` header | |

### 1.3 Thresholds

| Key | Value | Used by |
|---|---|---|
| `MAX_CORE_RULES` | 35 | Rule cap, section 5.6 |
| `MAX_STACK_RULES` | 20 | Rule cap |
| `MAX_REPO_SECTION_LINES` | 60 | Repo-specific text cap |
| `MAX_FOLDER_FILE_LINES` | 30 | Cap on a hand-written nested `AGENTS.md`, section 5.3 |
| `MAX_FUNCTION_LINES` | 40 | CORE-013 |
| `MAX_COMPONENT_LINES` | 150 | REACT-007 |
| `MAX_COMPLEXITY` | 10 | CORE-013 |
| `MAX_NESTING_DEPTH` | 3 | CORE-013 |
| `PR_WARN_LINES` | 400 | CORE-016 |
| `PR_BLOCK_LINES` | 800 | CORE-016 |
| `MIN_NEW_CODE_COVERAGE` | 80% | CORE-007 |
| `MAX_NEW_CODE_DUPLICATION` | 3% | CORE-002 |
| `WAIVER_MAX_DAYS` | 30 | Section 11.6 |
| `GATE_MODE` | observe | Default for `DEFAULT_GATE_MODE`; observe → warn → block, section 11.5 |

---

## 2. Problem, goals and non-goals

### 2.1 Problem

Every team uses AI to write code, and no team controls what the AI writes.

| Symptom | Cause |
|---|---|
| Each developer's AI output has a different style | No shared instructions; every prompt is personal |
| The AI rebuilds things that already exist | It is never told to search first or where shared code lives |
| The AI reads large parts of the codebase and still guesses | No short, reliable description of the project |
| Nobody understands the merged code | Review effort did not grow with generation speed |
| When something breaks, nobody knows where to look | Errors are swallowed, logs are inconsistent, changes are large and unexplained |
| No standard can be enforced | Standards live in people's heads, not in files or checks |

This is an industry-wide pattern, not a local failing. GitClear's 2026 Maintainability Gap report, covering 623 million code changes from 2023 to 2026, reported block duplication up 81% on 2023 and a 47% rise in code that catches errors without evaluating the cause. Use these figures in the pitch, with the source named.

### 2.2 Goals

1. Every AI coding session in every repository starts from the same written standards.
2. The standards that matter most are enforced by a machine, so neither a person nor an AI can skip them.
3. A new rule can reach every repository within one sprint.
4. Every rule can be traced to the incident or review comment that caused it.
5. The effect of the rulebook is measured with before-and-after numbers.
6. Code is simple, bounded and readable, held to the Keystone standard.
7. An AI understands a repository from its docstring index, without reading the whole codebase.
8. It works for any repository: a full pack for each main stack and a generic pack for everything else.

### 2.3 Non-goals

- Choosing or replacing the AI coding tools. The platform works with whatever is approved.
- Measuring individual developers. Metrics are per repository and per team.
- Fixing legacy code. Checks apply to new and changed code only.
- Replacing human review. A human approves every merge.
- Tracking "percentage of code written by AI". It says nothing about quality.

### 2.4 Success criteria for the pilot

The pilot succeeds if, across the three pilot repositories and against their own baseline:

- Must-rule violations per PR fall by at least half;
- duplication on new code stays under `MAX_NEW_CODE_DUPLICATION`;
- median review time does not rise;
- at least two of the three teams ask to keep it.

These targets are proposals. Calibrate them after the baseline weeks.

---

## 3. Principles

1. **Short beats complete.** An AI follows a two-page rule file more reliably than a twenty-page one. Every layer has a line cap.
2. **Checkable beats well-meant.** A rule must be specific enough that two reviewers agree on whether it was followed.
3. **Enforce what matters.** Written rules guide; pipeline checks guarantee. Every Must rule has a check or a named control owner.
4. **Earn every rule.** A rule exists because something went wrong. A rule with no origin is deleted.
5. **Show, don't only tell.** One approved example teaches more than ten sentences.
6. **New code only.** Old code is not failed retroactively.
7. **Load on demand.** Rules are always in context; skills and examples load only when the task needs them.
8. **One source.** Everything is generated from this file.
9. **Tool-neutral.** Rules are plain Markdown and YAML. Only the sync tool knows about specific AI tools.
10. **Humans stay accountable.** The person who raises the PR owns the code, whoever typed it.
11. **Simple and bounded.** Code follows the Keystone standard: simple control flow, bounded loops and memory, small functions, checked inputs and results, smallest scope, no metaprogramming, zero warnings.
12. **Docstrings are the map.** Code carries docstrings, not comments. The docstrings form an index that the AI reads instead of the source.
13. **Everything can be switched off, visibly.** Every feature has a skip flag with a stated reason. Security controls are the only exception.

---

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
├── MASTER.md                      # this file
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

---

## 5. Rule model

### 5.1 Rule schema

Every rule is one YAML entry. `tools/keystone lint` rejects a rule that breaks the schema.

```yaml
- id: CORE-004                      # required, unique, never reused
  title: No customer identifiers in logs
  severity: must                    # must | should | guide
  text: >                           # required; the exact words shown to the AI
    Never log, print or put in an error message any customer identifier:
    PAN, Aadhaar, account number, card number, CVV, OTP, mobile number,
    email or date of birth. Log the internal reference or a masked value.
  why: >                            # required; one or two sentences
    Logs are widely readable and long-lived; identifiers in logs are a
    data exposure.
  origin: "TBD: incident or review reference"   # required
  owner: infosec                    # required; a role from section 14.1
  overridable: false                # required; false for all security rules
  enforcement:                      # required for must
    - type: semgrep
      ref: gate/semgrep/core-004-no-pii-in-logs.yaml
  group: base                       # base | standard | docstrings | readability | performance; used by skip flags
  applies_to: [java, react, python, go, node, rust, kotlin, solidity, generic] # required
  status: active                    # proposed | trial | active | retired
  since: 0.1.0
  review_by: 2027-03-31
```

### 5.2 Severities

| Severity | Meaning | How it is enforced | Shown to the AI as |
|---|---|---|---|
| **Must** | Breaking it blocks the merge | A pipeline check, or a named control owner where no repository check is possible | "MUST" under a "Non-negotiable" heading, listed first |
| **Should** | Strong default; a deviation needs a reason in the PR | Human reviewer and the `review-my-code` skill; linter warning where one exists | "SHOULD" |
| **Guide** | A preference | Golden examples only | Not listed as text; conveyed by examples |

### 5.3 Layers and precedence

| Layer | File | Cap | Who can change it |
|---|---|---|---|
| 1. Bank-wide core | `rules/core.yaml` | `MAX_CORE_RULES` rules | Platform lead, with InfoSec for security rules |
| 2. Stack pack | `rules/<stack>.yaml` | `MAX_STACK_RULES` rules | Stack owner |
| 3. Repository | `.keystone/repo.md` | `MAX_REPO_SECTION_LINES` lines | Product team |
| 4. Folder | A nested `AGENTS.md` written by the product team | `MAX_FOLDER_FILE_LINES` lines | Product team |

Precedence, most specific first: folder → repository → stack → core. AI tools apply the instruction file nearest the code being edited.

**Exception:** a rule with `overridable: false` cannot be weakened by any lower layer. The gate enforces it regardless of what any instruction file says, and `keystone check` fails if a repo or folder file contradicts it.

### 5.4 Rule lifecycle

| State | Meaning | Exit condition |
|---|---|---|
| `proposed` | Raised as a PR against MASTER.md with an origin | Stack owner accepts or rejects within 5 working days |
| `trial` | Shipped as Should, with its check in observe mode | Two sprints of data and an evaluation run (section 12) |
| `active` | Shipped at its intended severity | Reviewed every quarter |
| `retired` | Removed from generated files; ID kept in the changelog | — |

### 5.5 Checklist for writing a rule

A rule is accepted only if all are true:

- [ ] It names a specific behaviour, not a quality ("functions under 40 lines", not "clean code").
- [ ] Two reviewers would agree on whether a given diff follows it.
- [ ] It fits in three lines.
- [ ] It states what to do, not only what to avoid.
- [ ] It has a real origin.
- [ ] If Must, it has a check or a named control owner.
- [ ] It does not duplicate another rule.
- [ ] The evaluation set shows it does not make other tasks worse.

### 5.6 Caps

When a layer is at its cap, a new rule must replace an existing one. The proposer names the rule to retire. This is the main defence against rule bloat.

---

## 6. Rule catalogue

Rule text in these tables is canonical. Copy it verbatim into `rules/*.yaml`. Thresholds refer to section 1.3. "Origin" is `TBD` for every rule in version 0.1.0 and MUST be filled from real review comments and incidents during Phase 0 (section 17); any rule still without an origin at the end of the pilot is retired.

### 6.1 Core rules — all stacks

| ID | Sev | Rule text | Enforced by |
|---|---|---|---|
| CORE-001 | Must | Change only what the task needs. Do not refactor, rename or reformat unrelated code. | PR size check; reviewer |
| CORE-002 | Must | Before creating a function, component, utility or type, search this repository and the shared libraries for an existing one. Reuse or extend it. State in the PR what you searched for. | Duplication on new code ≤ `MAX_NEW_CODE_DUPLICATION` |
| CORE-003 | Must | Do not add a third-party dependency unless it is on the approved list. If one is needed, stop and say so. | Dependency diff against the allow-list |
| CORE-004 | Must | Never log, print or put in an error message any customer identifier: PAN, Aadhaar, account number, card number, CVV, OTP, mobile number, email or date of birth. Log the internal reference or a masked value. | Semgrep |
| CORE-005 | Must | Never put secrets, keys, passwords, tokens or connection strings in code, config, tests or comments. Read them from the approved secret store. | Secret scanner |
| CORE-006 | Must | Never paste customer data, production data or secrets into an AI prompt. Use synthetic data. | Tool-side data controls; owner: InfoSec |
| CORE-007 | Must | Every behaviour change has tests, including at least one failure case. Never delete, skip or weaken a test to make a build pass. | Coverage on new code ≥ `MIN_NEW_CODE_COVERAGE`; scan of the diff for skipped tests |
| CORE-008 | Must | Never leave an empty catch or except block and never swallow an error. Log it with the trace ID, then rethrow or return a typed error. | Linter; Semgrep |
| CORE-009 | Must | Validate all external input at the boundary: HTTP requests, queue messages, files and data from other systems. | Semgrep; reviewer |
| CORE-010 | Must | Use parameterised queries only. Never build SQL by joining strings. | Semgrep; static analysis |
| CORE-011 | Must | Use the shared logger. Every log line on a request path carries the trace ID. No `System.out`, `print` or `console.log`. | Linter |
| CORE-012 | Must | Never hold money in a floating-point type. Use a decimal type and state the currency. | Semgrep |
| CORE-013 | Must | Keep functions under `MAX_FUNCTION_LINES` lines, cyclomatic complexity under `MAX_COMPLEXITY` and nesting under `MAX_NESTING_DEPTH` levels. | Linter |
| CORE-014 | Should | If the requirement is unclear, stop and ask. Do not guess. List every assumption in the PR. | Reviewer |
| CORE-015 | Must | Do not say tests, lint or build passed unless you ran them. Show the real output. | CI re-runs everything; CI is the source of truth |
| CORE-016 | Should | Keep a PR under `PR_WARN_LINES` changed lines, not counting generated files and lockfiles. Split larger work. | Gate warns at `PR_WARN_LINES`, blocks at `PR_BLOCK_LINES` |
| CORE-018 | Must | Do not leave TODOs, placeholders, stubbed logic or hard-coded sample data in production code paths. | Semgrep on the diff |
| CORE-019 | Must | Do not edit generated files, lockfiles by hand, pipeline config, security config or AI instruction files unless the task is explicitly about them. | CODEOWNERS path protection; `keystone check` |
| CORE-020 | Should | Follow the patterns already used in the module you are editing. If local code conflicts with this rulebook, follow the rulebook for new code and say so in the PR. | Reviewer |
| CORE-021 | Must | Keep API, message and database changes backward compatible. A breaking change needs a new version and a migration plan. | Contract diff; migration review |
| CORE-022 | Should | Switch behaviour with configuration or a feature flag, not by commenting code in and out. | Reviewer |
| CORE-023 | Must | Set a timeout on every outbound call: HTTP, database and queue. Never retry without a limit. | Semgrep; linter |
| CORE-024 | Should | Fill in every section of the PR template: what, why, risk, rollback, test evidence and AI use. | Gate checks that sections are not empty |
| CORE-025 | Must | Give every module, class and public function a docstring that says what it does and why it exists. Write no other comments: no inline comments and no commented-out code. | `keystone audit`; linters |
| CORE-026 | Must | Before opening source files, read `.keystone/index.md` and open only the files you must read or edit. Run `keystone index` after changing a docstring or public signature. | `keystone check` (index freshness) |
| CORE-027 | Must | Keep control flow simple: no recursion, no goto or labelled jumps, and no exceptions for normal control flow. | Semgrep; reviewer |
| CORE-028 | Must | Give every loop and retry a fixed upper bound. No `while True`, `while (true)` or `for (;;)` outside the application's single event loop. | Semgrep |
| CORE-029 | Must | Bound every collection, cache, queue and query result. Page database reads and stream large files; never load an unbounded result into memory. | Semgrep; reviewer |
| CORE-030 | Must | Check inputs and preconditions at the start of every public function and fail fast with a typed error. Never ignore a returned error, status or promise. | Linters; Semgrep |
| CORE-031 | Must | Declare data in the smallest scope and make it immutable by default. No mutable global or module-level state. | Linters |
| CORE-032 | Must | Do not use reflection, dynamic code generation, monkey-patching or runtime metaprogramming in application code. | Semgrep |
| CORE-033 | Must | Build with every compiler and linter warning enabled. New code adds zero warnings, and no suppression without a linked ticket. | Gate G3 |
| CORE-034 | Should | Name things with full words that say what they hold or do. No abbreviations except well-known ones such as id, url and http. | Reviewer |
| CORE-035 | Should | Do the cheapest correct thing: no queries or network calls inside loops, no repeated work that can be done once, and measure before optimising. | Semgrep; reviewer |

CORE-017 ("one-line comment that says why it exists") is retired in 0.2.0 and replaced by CORE-025. Its ID is not reused.

Rule groups: CORE-025 and CORE-026 are `docstrings`; CORE-013 and CORE-027 to CORE-033 are `standard`; CORE-034 is `readability`; CORE-035 is `performance`; every other rule is `base`. A repository can skip a whole group (section 10.13).

The Semgrep checks report the clear cases only, so a finding is worth reading: CORE-027 reports each recursive function once, at its name; CORE-032 reports a `getattr` with a computed name only when the result is called; CORE-008 reports a Python `except` that swallows `Exception`, `BaseException` or everything, and leaves a narrow, expected exception to review.

### 6.2 Java rules

| ID | Sev | Rule text | Enforced by |
|---|---|---|---|
| JAVA-001 | Must | Layer the code Controller → Service → Repository. Controllers hold no business logic and never call a repository. | ArchUnit |
| JAVA-002 | Must | Use `BigDecimal` for money, with an explicit scale and `RoundingMode`. Never `double` or `float`. | Semgrep |
| JAVA-003 | Must | Use constructor injection. No field `@Autowired`. | ArchUnit |
| JAVA-004 | Must | Validate request DTOs with Bean Validation and `@Valid`. Never expose a JPA entity in an API request or response. | ArchUnit |
| JAVA-005 | Must | Throw domain exceptions that extend the shared `ServiceException`. Map them in one `@RestControllerAdvice`. Never return a stack trace to a caller. | Reviewer; controller tests |
| JAVA-006 | Must | Put `@Transactional` on service methods only. Mark queries `readOnly = true`. | ArchUnit |
| JAVA-007 | Must | Log through SLF4J with parameterised messages. No `System.out`, `System.err` or `printStackTrace`. | Semgrep; static analysis |
| JAVA-008 | Must | Make outbound HTTP calls through the shared client, which sets timeouts, retries and circuit breaking. Do not create a raw `RestTemplate` or `WebClient`. | Semgrep |
| JAVA-009 | Should | Use records for DTOs. No setters on DTOs. | Reviewer |
| JAVA-010 | Must | Write queries as repository methods or named queries with bound parameters. No string concatenation inside `@Query` or `createQuery`. | Semgrep |
| JAVA-011 | Should | Use `Optional` only as a return type. Return empty collections, never `null`. | Static analysis warning |
| JAVA-012 | Must | Cover each service with JUnit 5 unit tests and each controller with a slice or integration test. Name tests after the behaviour they prove. | Coverage on new code |
| JAVA-013 | Should | Use `java.time` only and store instants in UTC. No `Date` or `Calendar`. | Semgrep warning |
| JAVA-014 | Must | Do not catch `Exception` or `Throwable` except in the single boundary handler. | Semgrep; static analysis |
| JAVA-015 | Should | Package by feature: `{{JAVA_BASE_PACKAGE}}.<feature>.{controller,service,repository,dto,entity}`. | ArchUnit warning |

### 6.3 React rules

| ID | Sev | Rule text | Enforced by |
|---|---|---|---|
| REACT-001 | Must | Use TypeScript in strict mode. No `any`. No `@ts-ignore` or `@ts-expect-error` without a linked ticket in the comment. | `tsc`; ESLint |
| REACT-002 | Must | Use a component from `{{DESIGN_SYSTEM_PACKAGE}}` before creating a new one. Do not use raw `<button>`, `<input>`, `<select>` or `<a>` where the design system has an equivalent. | ESLint `react/forbid-elements`; reviewer |
| REACT-003 | Must | Do not call `fetch` or `axios` in a component or hook. Make every backend call through `{{SHARED_API_DIR}}`. | ESLint restricted imports and globals |
| REACT-004 | Must | Every screen that loads data handles four states: loading, empty, error and success. | Reviewer; component tests |
| REACT-005 | Must | Never put tokens or customer data in `localStorage` or `sessionStorage`. Never use `dangerouslySetInnerHTML`. | ESLint |
| REACT-006 | Must | Use function components and hooks. Follow the rules of hooks and keep dependency arrays complete. | `eslint-plugin-react-hooks` |
| REACT-007 | Should | Keep a component file under `MAX_COMPONENT_LINES` lines. Split it when it grows past that. | ESLint warning |
| REACT-008 | Must | Every input has a label, every control is reachable by keyboard, and the accessibility linter passes. | `eslint-plugin-jsx-a11y` |
| REACT-009 | Should | Keep server data in the shared query layer. Do not copy it into global state. | Reviewer |
| REACT-010 | Must | Validate forms with the shared schema, mask sensitive fields, and never log form values. | ESLint `no-console`; reviewer |
| REACT-011 | Must | Test components by user behaviour with React Testing Library. A snapshot alone is not a test. | Coverage on new code; reviewer |
| REACT-012 | Should | Format amounts, dates and account numbers with the shared formatters. Take user-facing text from the translation files if the app has them. | Reviewer |
| REACT-013 | Must | No `console.log` in committed code. | ESLint |
| REACT-014 | Should | Organise by feature: `src/features/<feature>/{components,hooks,api,types}`. | Reviewer |
| REACT-015 | Should | Do not add a state library, and do not add `useMemo` or `useCallback` without a measured reason. | Dependency diff; reviewer |

### 6.4 Python rules

| ID | Sev | Rule text | Enforced by |
|---|---|---|---|
| PY-001 | Must | Put type hints on every public function. The type checker passes on new modules. | Ruff `ANN`; mypy or pyright |
| PY-002 | Must | Validate external input with a Pydantic model at the boundary. Do not pass raw dicts into services. | Reviewer; Semgrep |
| PY-003 | Must | Use `Decimal` for money. Never `float`. | Semgrep |
| PY-004 | Must | No bare `except:` and no `except Exception: pass`. | Ruff `E722`, `BLE001` |
| PY-005 | Must | Log through the shared structured logger. No `print`. | Ruff `T201` |
| PY-006 | Must | Layer the code api → services → repositories. Routers hold no business logic. | import-linter |
| PY-007 | Must | Use the ORM or bound parameters for SQL. No f-string or `%`-formatted SQL. | Ruff `S608`; Semgrep |
| PY-008 | Must | Pin dependencies in the lock file. Do not install packages from code. | Dependency diff |
| PY-009 | Must | Pass a timeout to every `requests` or `httpx` call. | Ruff `S113` |
| PY-010 | Must | No `eval`, `exec` or `pickle` on untrusted data. No `subprocess` with `shell=True`. | Ruff `S` rules |
| PY-011 | Should | Keep functions under `MAX_FUNCTION_LINES` lines and complexity under `MAX_COMPLEXITY`. | Ruff `C901` |
| PY-012 | Must | Write pytest tests with failure cases. Unit tests make no network calls. | Coverage on new code |
| PY-013 | Should | Use timezone-aware datetimes in UTC. | Ruff `DTZ` |
| PY-014 | Should | Read configuration through one settings module. Do not read `os.environ` elsewhere. | Reviewer |
| PY-015 | Should | Do not call blocking I/O from an `async` endpoint. | Reviewer |

### 6.5 Go rules

| ID | Sev | Rule text | Enforced by |
|---|---|---|---|
| GO-001 | Must | Return errors as the last value and check every one. Wrap with `fmt.Errorf("...: %w", err)`. Never discard an error with `_`. | golangci-lint `errcheck`, `wrapcheck` |
| GO-002 | Must | Pass `context.Context` as the first parameter of every function that does I/O, and honour its deadline. | golangci-lint `contextcheck`, `noctx` |
| GO-003 | Must | Make outbound HTTP calls through the shared client. Never use `http.Get`, `http.Post` or `http.DefaultClient`, which have no timeout. | Semgrep; golangci-lint `noctx` |
| GO-004 | Must | Use placeholders for every SQL value. Never build SQL with `fmt.Sprintf` or `+`. | golangci-lint `gosec` |
| GO-005 | Must | Do not panic in library or handler code. Return an error; only `main` may exit on a startup failure. | Semgrep |
| GO-006 | Must | Start a goroutine only with a way to stop it and wait for it: a context and an `errgroup` or `WaitGroup`. Never start goroutines in an unbounded loop. | Reviewer; Semgrep |
| GO-007 | Must | Log with the shared structured logger built on `log/slog`. No `fmt.Print*` or `log.Print*` in application code. | golangci-lint `forbidigo` |
| GO-008 | Must | Hold money in the shared decimal type or integer minor units with the currency. Never `float32` or `float64`. | Semgrep |
| GO-009 | Must | Write table-driven tests with `testing`, including failure cases. Unit tests make no network calls. | Coverage on new code |
| GO-010 | Should | Keep packages small and named for what they provide. No packages named `util`, `common` or `helpers`. | golangci-lint `revive` |
| GO-011 | Should | Accept interfaces and return concrete types. Define an interface where it is used, not where it is implemented. | Reviewer |
| GO-012 | Must | Code passes `gofmt`, `go vet` and the shared `golangci-lint` configuration with zero findings. | golangci-lint |

### 6.6 Node.js rules (backend services)

| ID | Sev | Rule text | Enforced by |
|---|---|---|---|
| NODE-001 | Must | Use TypeScript in strict mode. No `any`, and no `@ts-ignore` or `@ts-expect-error` without a linked ticket. | `tsc`; ESLint |
| NODE-002 | Must | Validate every request body, query, header and message with the shared schema library at the boundary before use. | Reviewer; Semgrep |
| NODE-003 | Must | Await or return every promise. No floating promises and no `async` callbacks passed where the result is ignored. | ESLint `no-floating-promises`, `no-misused-promises` |
| NODE-004 | Must | Make outbound HTTP calls through the shared client, which sets timeouts and bounded retries. Do not call `fetch` or `axios` directly. | ESLint restricted imports and globals |
| NODE-005 | Must | Use the shared query builder or ORM with bound parameters. Never build SQL with template literals or `+`. | Semgrep |
| NODE-006 | Must | Log with the shared structured logger. No `console.*`. | ESLint `no-console` |
| NODE-007 | Must | Never block the event loop: no `*Sync` file, crypto or child-process calls on a request path. | ESLint `n/no-sync` |
| NODE-008 | Must | Hold money as decimal strings or integer minor units with the currency, using the shared money module. Never `number`. | Semgrep |
| NODE-009 | Must | Layer the code routes → services → repositories. Route handlers hold no business logic. | dependency-cruiser |
| NODE-010 | Must | Write tests with the shared test runner, including failure cases. Unit tests make no network calls. | Coverage on new code |
| NODE-011 | Should | Read configuration through one validated config module. Do not read `process.env` elsewhere. | ESLint `n/no-process-env` |
| NODE-012 | Should | Use ES modules and named exports. No default exports. | ESLint `import/no-default-export` |

### 6.7 Rust rules

| ID | Sev | Rule text | Enforced by |
|---|---|---|---|
| RUST-001 | Must | No `unsafe` code. A crate that needs it is approved by the stack owner and isolates it in one module. | `#![forbid(unsafe_code)]`; Clippy |
| RUST-002 | Must | Do not call `unwrap`, `expect` or `panic!` outside tests. Return a typed error through `Result` and the `?` operator. | Clippy `unwrap_used`, `expect_used`, `panic` |
| RUST-003 | Should | Return typed errors from public functions. Do not return `Box<dyn Error>` or `anyhow::Error` from a library API. | Reviewer |
| RUST-004 | Must | Make outbound HTTP calls through the shared client, which sets timeouts and bounded retries. | Semgrep |
| RUST-005 | Must | Bind every SQL value as a parameter. Never build SQL with `format!`. | Semgrep |
| RUST-006 | Must | Hold money in the shared decimal type or integer minor units with the currency. Never `f32` or `f64`. | Semgrep |
| RUST-007 | Must | Log with `tracing` through the shared subscriber. No `println!`, `eprintln!` or `dbg!` in application code. | Clippy `print_stdout`, `print_stderr`, `dbg_macro` |
| RUST-008 | Should | Never block inside `async` code. Use async I/O, and move blocking or CPU-heavy work to `spawn_blocking`. | Reviewer |
| RUST-009 | Must | Code passes `cargo fmt --check` and `cargo clippy -- -D warnings` with the shared lint configuration. | Clippy |
| RUST-010 | Must | Write unit tests beside the code and integration tests in `tests/`, including failure cases. Unit tests make no network calls. | Coverage on new code |
| RUST-011 | Should | Borrow rather than clone; clone only where ownership is needed. Use `Rc<RefCell<_>>` or `Arc<Mutex<_>>` only for real shared mutation. | Clippy `redundant_clone`; reviewer |
| RUST-012 | Should | Keep `pub` to what other crates need. Default to private and use `pub(crate)` inside the crate. | Reviewer |

### 6.8 Kotlin rules

| ID | Sev | Rule text | Enforced by |
|---|---|---|---|
| KOTLIN-001 | Must | Do not use the `!!` operator outside tests. Handle null with `?.`, `?:` or `requireNotNull` with a message at the boundary. | detekt `UnsafeCallOnNullableType` |
| KOTLIN-002 | Must | Launch coroutines only in a scope tied to a lifecycle. Never use `GlobalScope`. | Semgrep; detekt `GlobalCoroutineUsage` |
| KOTLIN-003 | Must | Keep the layers: controllers call services, services call repositories, and no layer reaches past the next. | ArchUnit |
| KOTLIN-004 | Must | Hold money in `BigDecimal` with an explicit scale and `RoundingMode`. Never `Double` or `Float`. | Semgrep |
| KOTLIN-005 | Must | Bind every SQL value as a parameter. Never build SQL with string templates or `+`. | Semgrep |
| KOTLIN-006 | Must | Make outbound HTTP calls through the shared client, which sets connect and read timeouts. Never `URL(...).readText()` or a new client per call. | Semgrep |
| KOTLIN-007 | Must | Do not call `runBlocking` in application code. Use it only in `main` and tests. | Semgrep |
| KOTLIN-008 | Must | Code passes ktlint and detekt with the shared configuration. | ktlint; detekt |
| KOTLIN-009 | Should | Prefer `val`, read-only collections and `data class` for values. Use `var` only for local state that is clearer mutable. | detekt `VarCouldBeVal`; reviewer |
| KOTLIN-010 | Should | Return expected failures as a sealed result type or a typed exception. Do not return `null` to mean an error. | Reviewer |
| KOTLIN-011 | Must | Log through the shared SLF4J logger. No `println` or `printStackTrace` in application code. | detekt `ForbiddenMethodCall` |
| KOTLIN-012 | Must | Write JUnit 5 tests for success and failure cases of new code. Unit tests make no network calls. | Coverage on new code |

### 6.9 Solidity rules

These rules cover smart contracts. A finding in a contract that holds value is a release blocker: deployed code cannot be patched.

| ID | Sev | Rule text | Enforced by |
|---|---|---|---|
| SOL-001 | Must | Pin the compiler to one exact version, such as `pragma solidity 0.8.28;`. No `^`, `>=` or ranges. | Semgrep; solhint `compiler-version` |
| SOL-002 | Must | Update state before any external call, and mark functions that call out and change state `nonReentrant`. | Slither `reentrancy-eth`, `reentrancy-no-eth` |
| SOL-003 | Must | Never authorise with `tx.origin`. Use `msg.sender`. | Semgrep; Slither `tx-origin` |
| SOL-004 | Must | Do not use `delegatecall` except to a fixed, reviewed implementation address. Never to an address a caller supplies. | Semgrep; Slither `controlled-delegatecall` |
| SOL-005 | Must | Check every token transfer and low-level call: use `SafeERC20` and check the `bool` that `call` returns. | Slither `unchecked-transfer`, `unchecked-lowlevel` |
| SOL-006 | Must | Guard every state-changing external or public function with an explicit access check, or state in its NatSpec why anyone may call it. | Slither `arbitrary-send-eth`, `suicidal`; reviewer |
| SOL-007 | Must | Emit an event for every change to ownership, roles, parameters and balances that off-chain systems rely on. | Slither `events-access`, `events-maths` |
| SOL-008 | Must | Do not loop over a storage array or mapping that callers can grow. Page the work or let each user pull their own. | Slither `costly-loop`; reviewer |
| SOL-009 | Must | Keep amounts as integers in the token's smallest unit, multiply before dividing, and state the rounding direction. | Slither `divide-before-multiply` |
| SOL-010 | Must | Code passes `forge fmt --check`, solhint and Slither with the shared configuration. | solhint; Slither |
| SOL-011 | Must | Test success, every revert path and fuzzed inputs of new code with Foundry or Hardhat. | Coverage on new code |
| SOL-012 | Should | In upgradeable contracts only append storage variables, keep a storage gap, never reorder or retype them, and disable initializers in the constructor. | Slither; reviewer |

### 6.10 Generic pack

A repository in any other language, or one that sets `stacks: [generic]`, receives the core rules only. Its gate runs the language-neutral stages: drift, secrets, `keystone audit`, Semgrep's generic rules, PR hygiene and human approval. Add a full pack when a team needs one.

### 6.11 Rule counts

| Pack | Rules (live) | Must | Should | Cap |
|---|---|---|---|---|
| Core | 34 (CORE-017 retired) | 27 | 7 | 35 |
| Java | 15 | 11 | 4 | 20 |
| React | 15 | 10 | 5 | 20 |
| Python | 15 | 11 | 4 | 20 |
| Go | 12 | 10 | 2 | 20 |
| Node.js | 12 | 10 | 2 | 20 |
| Rust | 12 | 8 | 4 | 20 |
| Kotlin | 12 | 10 | 2 | 20 |
| Solidity | 12 | 11 | 1 | 20 |

A single-stack repository's generated `AGENTS.md` carries at most 49 rules (core plus one stack) and stays under its 220-line cap.

---

## 7. Instruction file templates

### 7.1 Assembly rules

The sync tool builds each repository's instruction file from these parts, in this order:

1. generated-file header (section 10.6);
2. "How to work" steps;
3. Must rules: core first, then the stack pack, in ID order;
4. Should rules: core first, then the stack pack;
5. the repository section, copied from `.keystone/repo.md`;
6. commands, from `keystone.yaml`;
7. skills, with one line each;
8. pointer to the golden examples;
9. "When you are unsure".

Rules for assembly:

- Guide-severity rules are never rendered as text.
- Retired and proposed rules are never rendered.
- A rule listed in `overrides.disabled_rules` is left out only if its severity is Should and `overridable` is true.
- A rule whose group is listed in `skip.rule_groups` is left out unless `overridable` is false (section 10.13).
- The whole file MUST stay under 220 lines. `keystone sync` fails if it does not.

### 7.2 `AGENTS.md` template

````markdown
<!-- GENERATED by keystone v{{RULEBOOK_VERSION}} · do not edit · source: MASTER.md · hash: {{CONTENT_HASH}} -->
# Working in {{REPO_NAME}}

This file tells AI coding tools how to work in this repository. People follow the same rules.

## How to work

1. Read the task. If it is unclear, ask before writing code.
2. For anything larger than a small fix, write or update a spec in `docs/specs/` first. Use the `write-spec` skill.
3. Read `.keystone/index.md` first. It lists every module, class and public function with its docstring. Open a source file only to edit it or when the index is not enough.
4. Search for existing code before writing new code.
5. Make the smallest change that completes the task.
6. Run the commands below and report their real output.
7. Before raising a PR, run the `review-my-code` skill.

## Non-negotiable rules

The pipeline blocks a merge that breaks any of these.

{{#each MUST_RULES}}
- **[{{id}}]** {{text}}
{{/each}}

## Strong defaults

Follow these unless you give a reason in the PR.

{{#each SHOULD_RULES}}
- **[{{id}}]** {{text}}
{{/each}}

## About this repository

{{REPO_SECTION}}

## Commands

```bash
{{CMD_BUILD}}
{{CMD_TEST}}
{{CMD_LINT}}
```

## Skills

Load a skill only when the task matches it. Each lives in `.keystone/skills/<name>/SKILL.md`.

{{#each SKILLS}}
- `{{name}}`: {{description}}
{{/each}}

## Examples

Approved examples live in `.keystone/examples/`. Before writing a new endpoint, screen or service, read the matching example and follow its shape.

## When you are unsure

Stop and ask. Say what you do not know. Do not invent an API, a field, a config key or a library.
````

### 7.3 `CLAUDE.md` template

```markdown
<!-- GENERATED by keystone v{{RULEBOOK_VERSION}} · do not edit · source: MASTER.md · hash: {{CONTENT_HASH}} -->
@AGENTS.md
```

The import line keeps one set of rules for every tool. It works whether or not the installed Claude Code version also reads `AGENTS.md` directly.

### 7.4 Optional tool-specific files

Generate these only when `keystone.yaml` asks for them. Each carries the header and a pointer; neither repeats the rules.

`.github/copilot-instructions.md`, written when `tools` includes `copilot` and `copilot_legacy_instructions: true`:

```markdown
<!-- GENERATED by keystone v{{RULEBOOK_VERSION}} · do not edit · source: MASTER.md · hash: {{CONTENT_HASH}} -->
Follow every rule in `AGENTS.md` at the repository root. Treat the
"Non-negotiable rules" section as mandatory.
```

`.cursor/rules/keystone.mdc`, written when `tools` includes `cursor` and `cursor_rule_file: true`:

```markdown
---
description: Organisation coding rules
alwaysApply: true
---
<!-- GENERATED by keystone v{{RULEBOOK_VERSION}} · do not edit · source: MASTER.md · hash: {{CONTENT_HASH}} -->
Follow every rule in `AGENTS.md` at the repository root. Treat the
"Non-negotiable rules" section as mandatory.
```

### 7.5 Output paths per tool

These paths live in one file, `tools/keystone/targets.yaml`, so a change in a tool's behaviour is a one-line fix.

| Tool key | Rules file | Skills folder |
|---|---|---|
| all | `AGENTS.md` | `.keystone/skills/<name>/` (canonical copy) |
| `claude-code` | `CLAUDE.md` importing `AGENTS.md` | `.claude/skills/<name>/` |
| `copilot` | `AGENTS.md`; optional `.github/copilot-instructions.md` | `.github/skills/<name>/` |
| `codex` | `AGENTS.md` | `.agents/skills/<name>/` |
| `cursor` | `AGENTS.md`; optional `.cursor/rules/keystone.mdc` | **Confirm in current Cursor documentation.** Public guides disagree. Until confirmed, Cursor users rely on the canonical copy listed in `AGENTS.md` |

Golden examples are always written to `.keystone/examples/<stack>/`.

Paths were checked against public guides in December 2026. AI tools change quickly: the platform team re-verifies this table against each tool's official documentation at every minor release.

### 7.6 `.keystone/repo.md` template

Product teams write this file by hand. It is the only place for repository-specific rules.

```markdown
## What this service does
One or two sentences. Example: "Takes loan applications from the web
and mobile apps, validates them and hands them to underwriting."

## Boundaries
- Systems this code may call: ...
- Systems this code must never call directly: ...
- Data this service owns: ...

## Where things are
- Entry points: ...
- Shared code to reuse first: ...
- Generated code, do not edit: ...

## Local rules
- At most ten short, checkable rules specific to this repository.

## Known traps
- Things that look wrong but are deliberate, with the reason.
```

---

## 8. Golden examples

### 8.1 Rules for examples

- Each example is real code that compiles, passes the gate and has a test.
- Each file is under 80 lines.
- Each example starts with a comment listing the rule IDs it demonstrates. That `Demonstrates:` line and `File:` lines are the only comments allowed in an example; everything else is explained by docstrings (CORE-025).
- At most six examples per stack. More than that and the AI stops reading them.
- Examples use synthetic data and the neutral `customerRef` identifier, never anything that looks like a real customer identifier.
- The platform team runs the gate on `examples/` in the central repository's own pipeline. A failing example blocks a rulebook release.

### 8.2 Catalogue

| Stack | Example | Demonstrates |
|---|---|---|
| Java | `rest-endpoint` | JAVA-001, 003, 004, 006, 007, 009 |
| Java | `exception-handling` | JAVA-005, 014; CORE-008 |
| Java | `outbound-client-call` | JAVA-008; CORE-023 |
| Java | `repository-query` | JAVA-010, 011; CORE-010 |
| Java | `money-calculation` | JAVA-002; CORE-012 |
| Java | `service-unit-test` | JAVA-012; CORE-007 |
| React | `form-screen` | REACT-002, 003, 008, 010 |
| React | `data-list-screen` | REACT-004, 009 |
| React | `api-hook` | REACT-003; CORE-023 |
| React | `component-test` | REACT-011; CORE-007 |
| Python | `api-endpoint` | PY-001, 002, 006 |
| Python | `service-with-repository` | PY-006, 007; CORE-010 |
| Python | `outbound-call` | PY-009; CORE-023 |
| Python | `pytest-test` | PY-012; CORE-007 |
| Go | `http-handler` | GO-001, 002, 007; CORE-025 |
| Go | `outbound-call` | GO-003; CORE-023, 028 |
| Go | `repository-query` | GO-004; CORE-010, 029 |
| Go | `table-test` | GO-009; CORE-007 |
| Node.js | `route-handler` | NODE-002, 009; CORE-025 |
| Node.js | `outbound-call` | NODE-003, 004; CORE-023 |
| Node.js | `repository-query` | NODE-005; CORE-010, 029 |
| Node.js | `service-test` | NODE-010; CORE-007 |
| Rust | `axum-handler` | RUST-002, 007; CORE-025 |
| Rust | `outbound-call` | RUST-004; CORE-023, 028 |
| Rust | `repository-query` | RUST-005; CORE-010, 029 |
| Rust | `unit-test` | RUST-010; CORE-007 |
| Kotlin | `rest-endpoint` | KOTLIN-001, 003, 010; CORE-025 |
| Kotlin | `outbound-call` | KOTLIN-002, 006; CORE-023, 028 |
| Kotlin | `repository-query` | KOTLIN-005, 009; CORE-010, 029 |
| Kotlin | `money-calculation` | KOTLIN-004, 010; CORE-012 |
| Kotlin | `service-test` | KOTLIN-012; CORE-007 |
| Solidity | `vault-withdraw` | SOL-001, 002, 005, 007 |
| Solidity | `access-control` | SOL-003, 006, 007 |
| Solidity | `pull-payments` | SOL-002, 005, 008, 009 |
| Solidity | `foundry-test` | SOL-011; CORE-007 |

Sections 8.3 to 8.5 give the first example of each stack in full. Generate the others to the same conventions; each must pass the gate before it is accepted.

### 8.3 Java: `rest-endpoint`

```java
// Demonstrates: JAVA-001, JAVA-003, JAVA-004, JAVA-006, JAVA-007, JAVA-009
// File: address/controller/CustomerAddressController.java
@RestController
@RequestMapping("/api/v1/customers/{customerRef}/address")
public class CustomerAddressController {

    private final CustomerAddressService service;

    public CustomerAddressController(CustomerAddressService service) {
        this.service = service;
    }

    /** Lets a customer correct their postal address without visiting a branch. */
    @PutMapping
    public ResponseEntity<AddressResponse> updateAddress(
            @PathVariable String customerRef,
            @Valid @RequestBody UpdateAddressRequest request) {
        return ResponseEntity.ok(service.updateAddress(customerRef, request));
    }
}

// File: address/dto/UpdateAddressRequest.java
public record UpdateAddressRequest(
        @NotBlank @Size(max = 120) String line1,
        @Size(max = 120) String line2,
        @NotBlank @Size(max = 60) String city,
        @NotBlank @Pattern(regexp = "\\d{6}") String pinCode) {
}

// File: address/service/CustomerAddressService.java
@Service
public class CustomerAddressService {

    private static final Logger log = LoggerFactory.getLogger(CustomerAddressService.class);

    private final CustomerRepository customers;

    public CustomerAddressService(CustomerRepository customers) {
        this.customers = customers;
    }

    /** Applies the change in one transaction so a failed save leaves the old address intact. */
    @Transactional
    public AddressResponse updateAddress(String customerRef, UpdateAddressRequest request) {
        Customer customer = customers.findByCustomerRef(customerRef)
                .orElseThrow(() -> new CustomerNotFoundException(customerRef));
        customer.changeAddress(request.line1(), request.line2(), request.city(), request.pinCode());
        log.info("Address updated for customerRef={}", customerRef);
        return AddressResponse.from(customer);
    }
}
```

Points the AI should copy: the controller only delegates; the DTO is a validated record; the entity never leaves the service; the log line carries an internal reference and no address data; the trace ID is added by the shared logging configuration, not by hand.

### 8.4 React: `form-screen`

```tsx
// Demonstrates: REACT-002, REACT-003, REACT-008, REACT-010
// File: src/features/address/components/AddressForm.tsx
import { type FormEvent, useState } from "react";
import { Alert, Button, TextField } from "{{DESIGN_SYSTEM_PACKAGE}}";
import { useUpdateAddress } from "../api/useUpdateAddress";
import { addressSchema, toFieldErrors, type FieldErrors } from "../types";

type Props = { customerRef: string };

/** Lets a customer correct their postal address without visiting a branch. */
export function AddressForm({ customerRef }: Props) {
  const { mutate, isPending, isError, isSuccess } = useUpdateAddress(customerRef);
  const [errors, setErrors] = useState<FieldErrors>({});

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    const parsed = addressSchema.safeParse(values);
    if (!parsed.success) {
      setErrors(toFieldErrors(parsed.error));
      return;
    }
    setErrors({});
    mutate(parsed.data);
  }

  return (
    <form onSubmit={handleSubmit} noValidate>
      <TextField name="line1" label="Address line 1" error={errors.line1} required />
      <TextField name="line2" label="Address line 2" error={errors.line2} />
      <TextField name="city" label="City" error={errors.city} required />
      <TextField name="pinCode" label="PIN code" error={errors.pinCode} inputMode="numeric" required />
      {isError && <Alert tone="error">We could not save your address. Please try again.</Alert>}
      {isSuccess && <Alert tone="success">Your address has been updated.</Alert>}
      <Button type="submit" loading={isPending}>Save address</Button>
    </form>
  );
}
```

Points the AI should copy: every control comes from the design system; the component never calls the network itself; validation uses the shared schema; every field has a label; nothing is logged. The design system's prop names here are *(assumption)*; replace them with the real ones before release.

### 8.5 Python: `api-endpoint`

```python
# Demonstrates: PY-001, PY-002, PY-006
# File: app/api/address.py
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.services.address import AddressResponse, AddressService, get_address_service

router = APIRouter(prefix="/api/v1/customers", tags=["address"])


class UpdateAddressRequest(BaseModel):
    """Postal address as typed by the customer; validated before any service sees it."""

    line1: str = Field(min_length=1, max_length=120)
    line2: str | None = Field(default=None, max_length=120)
    city: str = Field(min_length=1, max_length=60)
    pin_code: str = Field(pattern=r"^\d{6}$")


@router.put("/{customer_ref}/address", response_model=AddressResponse)
def update_address(
    customer_ref: str,
    body: UpdateAddressRequest,
    service: AddressService = Depends(get_address_service),
) -> AddressResponse:
    """Lets a customer correct their postal address without visiting a branch."""
    return service.update_address(customer_ref, body)
```

Points the AI should copy: the router only validates and delegates; the request is a Pydantic model with limits; every function is typed; the service is injected.

---

## 9. Skills

### 9.1 Rules and skills

| | Rules | Skills |
|---|---|---|
| Loaded | Always, at session start | Only when a task matches the description |
| Answers | "How must code look?" | "How do I do this job, step by step?" |
| Length | Three lines per rule | Up to 80 lines per skill |
| Enforced by | Pipeline gate and reviewer | Nothing; a skill is guidance |

A skill never restates a rule. It refers to rules by ID.

### 9.2 Authoring rules for skills

- The folder name equals the `name` field: lowercase letters, digits and hyphens.
- The `description` says **when** to use the skill, in one or two sentences. The AI reads only the description when deciding whether to load it.
- Steps are numbered and each step is one action.
- The skill ends with a fixed report format, so output is comparable across developers.
- A skill never tells the AI to claim a result it has not observed.
- A skill is under 80 lines. Longer material goes in a file next to `SKILL.md` and is read only when needed.
- Every skill has an owner and is reviewed quarterly, like a rule.

### 9.3 Catalogue

| Skill | Use when | Stacks | Owner |
|---|---|---|---|
| `review-my-code` | Before raising a PR | All | Platform lead |
| `write-spec` | Before starting any change larger than a small fix | All | Platform lead |
| `explain-change` | Writing the PR description | All | Platform lead |
| `debug-issue` | Investigating an error, incident or failing test | All | Platform lead |
| `create-java-api` | Adding a REST endpoint in a Java service | Java | Java owner |
| `create-react-screen` | Adding a screen or form | React | React owner |
| `create-python-service` | Adding an endpoint or service in Python | Python | Python owner |
| `create-go-service` | Adding a handler, service or job in Go | Go | Go owner |
| `create-node-api` | Adding a route, service or job in a Node.js backend | Node.js | Node.js owner |
| `create-rust-service` | Adding a handler, service or job in Rust | Rust | Rust owner |
| `create-kotlin-service` | Adding an endpoint, service or job in Kotlin | Kotlin | Kotlin owner |
| `create-solidity-contract` | Adding or changing a smart contract | Solidity | Solidity owner |

Build order: `review-my-code` first (it works on every stack and changes nobody's habits), then `write-spec` and `explain-change`, then the three create skills, then `debug-issue`.

### 9.4 `review-my-code`

````markdown
---
name: review-my-code
description: Use before raising a pull request, or when asked to review local changes. Checks the changed code against the rules in AGENTS.md and reports problems by severity with file, line and fix.
---

# Review my code

## Steps

1. Find the change. Run `git diff --merge-base <default-branch>`, using the default branch named in `keystone.yaml`. Read only the changed files and the code they call directly.
2. Read the rules in `AGENTS.md`.
3. Check every Must rule against the diff, one rule at a time. For each violation record the rule ID, file, line and the smallest fix.
4. Check every Should rule the same way.
5. For each new function, component, class or type, search the repository and shared libraries for existing code with the same purpose. List what you searched for and what you found.
6. Check the tests. Every behaviour change needs a test, including one failure case. Flag any test that was deleted, skipped or loosened.
7. Check the scope. List any changed file that the task did not need.
8. Run the lint and test commands from `AGENTS.md`. Record the real result. If you cannot run a command, write "not run" and the reason.
9. Write the report below.

## Report format

**Verdict:** Ready / Not ready

**Blocking (Must rules)**
| Rule | File:line | Problem | Fix |

**Should fix**
| Rule | File:line | Problem | Fix |

**Possible duplicates**
| New code | Existing code | Recommendation |

**Out-of-scope changes**

**Checks run**
| Command | Result |

**The change in five lines**
1. What it does.
2. What it touches.
3. What could break.
4. How to roll it back.
5. What was not tested.

## Limits

- Report first. Do not fix anything until asked.
- Never mark a check as passed unless you ran it and saw it pass.
- Do not review code that did not change.
````

### 9.5 `write-spec`

````markdown
---
name: write-spec
description: Use before starting any change larger than a small fix, such as a new endpoint, screen, job, integration or data change. Produces a half-page spec in docs/specs/ that a reviewer approves before code is written.
---

# Write a spec

## Steps

1. Restate the request in one sentence. If you cannot, ask the person what they want.
2. Find the code the change will touch. Read only that code.
3. List what is unclear. Ask those questions now. Do not fill gaps with guesses.
4. Copy `templates/SPEC.md` to `docs/specs/<yyyy-mm-dd>-<short-name>.md`.
5. Fill in every section. Keep the whole spec under one page.
6. In "What must not change", name the behaviours, APIs and data that stay as they are.
7. In "Edge cases", include at least: invalid input, missing data, a failing dependency, a repeated request and a concurrent request.
8. In "How we will test it", name the tests to be written, including failure cases.
9. Stop. Show the spec and wait for approval. Do not write code in the same step.

## Limits

- No implementation code in a spec.
- No customer data in a spec. Use invented examples.
- If the change touches payments, authentication or customer data, mark the spec "critical" so it gets a second reviewer.
````

### 9.6 `explain-change`

````markdown
---
name: explain-change
description: Use when writing a pull request description or when asked to explain what a change does. Fills in the PR template from the actual diff so a reviewer can understand the change without reading every line.
---

# Explain the change

## Steps

1. Read the diff against the default branch and the linked spec, if there is one.
2. Fill in `PULL_REQUEST_TEMPLATE.md`, section by section, from what the diff actually does.
3. "What": two or three sentences in plain words. No file lists.
4. "Why": the problem or request this answers. Link the ticket and the spec.
5. "Risk": what could break, who would notice, and how soon.
6. "Rollback": the exact steps. Say whether a data migration makes rollback harder.
7. "Test evidence": the commands run and their real results. Write "not run" where that is true.
8. "AI use": which parts were generated, and what the author checked by hand.
9. "Reuse": what you searched for before writing new code (CORE-002).
10. "Assumptions": everything you assumed that nobody confirmed (CORE-014).

## Limits

- Describe what the code does, not what it was meant to do. If they differ, say so.
- If you cannot explain a part of the diff, say which part. Do not paper over it.
````

### 9.7 `debug-issue`

````markdown
---
name: debug-issue
description: Use when investigating a production error, an incident, a bug report or a failing test. Works from the error or trace ID to a confirmed cause before any fix is written.
---

# Debug an issue

## Steps

1. Collect the facts: the exact error text, trace ID, time, environment and what the user was doing. Ask for whatever is missing. Never ask for customer identifiers; use the trace ID or internal reference.
2. Locate the failure. Use the trace ID or error text to find the service, the file and the line. Read that code and its direct callers only.
3. List recent changes to those files: `git log --since="14 days ago" -- <paths>`.
4. Write up to three hypotheses, most likely first. For each give the evidence for it, the evidence against it, and the cheapest check that would confirm or rule it out.
5. Run the cheapest check first. Report what you saw.
6. Stop when one hypothesis is confirmed. If none is, say so and list what information would help.
7. Write a failing test that reproduces the confirmed cause.
8. Only now propose the smallest fix. Do not refactor around it.
9. Write the report below.

## Report format

**Symptom**
**Where it fails** (service, file:line)
**Cause** (confirmed / suspected)
**Evidence**
**Introduced by** (commit or PR, if found)
**Fix proposed**
**Test that reproduces it**
**What is still unknown**

## Limits

- Do not change code until a cause is confirmed.
- Do not silence the error. A fix that adds a catch block around the failure is not a fix (CORE-008).
- Mark every statement as observed or assumed.
````

### 9.8 `create-java-api`

````markdown
---
name: create-java-api
description: Use when adding a new REST endpoint to a Java Spring service. Builds the controller, DTOs, service, repository method and tests in the standard structure.
---

# Create a Java API endpoint

## Before you start

- Read `.keystone/examples/java/rest-endpoint` and `exception-handling`.
- Check that a spec exists in `docs/specs/`. If not, use the `write-spec` skill first.

## Steps

1. Search for an existing endpoint, service method or DTO that already does this (CORE-002). Extend it if one exists.
2. Place the code under `<base>.<feature>.{controller,service,repository,dto,entity}` (JAVA-015).
3. Write the request and response DTOs as records with Bean Validation annotations (JAVA-004, JAVA-009).
4. Write the service method. Put all business logic here. Add `@Transactional`, read-only for queries (JAVA-006).
5. Add the repository method with bound parameters (JAVA-010).
6. Write the controller method. It validates, delegates and returns. Nothing else (JAVA-001).
7. Throw domain exceptions that extend `ServiceException`. Add a mapping to the existing `@RestControllerAdvice` only if a new error type is needed (JAVA-005).
8. Write service unit tests: the success case and each failure case.
9. Write a controller test: valid request, invalid request, not found, and dependency failure.
10. Update the API contract file if the service has one. Keep the change backward compatible (CORE-021).
11. Run build, test and lint. Report the real output.
12. Run the `review-my-code` skill.

## Limits

- No new dependency (CORE-003).
- No entity in a request or response.
- If the endpoint moves money or changes customer data, stop and confirm the spec was marked critical.
````

### 9.9 `create-react-screen`

````markdown
---
name: create-react-screen
description: Use when adding a new screen, page or form to a React application. Builds the component, API hook, types and tests using the design system and the shared API layer.
---

# Create a React screen

## Before you start

- Read `.keystone/examples/react/form-screen` or `data-list-screen`, whichever is closer.
- Check that a spec or design exists. If not, use the `write-spec` skill first.

## Steps

1. Search `src/features` and the design system for a component or hook that already does this (CORE-002, REACT-002).
2. Create `src/features/<feature>/{components,hooks,api,types}` if the feature is new (REACT-014).
3. Write the types and the validation schema first.
4. Write the API hook in the feature's `api` folder. It calls the shared API layer, never `fetch` or `axios` directly (REACT-003).
5. Build the component from design-system components (REACT-002).
6. Handle all four states: loading, empty, error and success (REACT-004).
7. Give every input a label and check the screen works by keyboard alone (REACT-008).
8. For a form: validate with the schema, show field errors, mask sensitive fields and log nothing (REACT-010).
9. Write tests with React Testing Library: renders, user completes the main action, validation error, server error.
10. Run type-check, lint and tests. Report the real output.
11. Run the `review-my-code` skill.

## Limits

- No new dependency and no new state library (CORE-003, REACT-015).
- Nothing sensitive in browser storage (REACT-005).
- If the design system lacks a component you need, stop and say so. Do not build a private copy.
````

### 9.10 `create-python-service`

````markdown
---
name: create-python-service
description: Use when adding a new endpoint, service function or background job to a Python service. Builds the router, Pydantic models, service, repository and tests in the standard layers.
---

# Create a Python service

## Before you start

- Read `.keystone/examples/python/api-endpoint` and `service-with-repository`.
- Check that a spec exists in `docs/specs/`. If not, use the `write-spec` skill first.

## Steps

1. Search for an existing router, service function or model that already does this (CORE-002).
2. Write the request and response models in Pydantic, with length and pattern limits (PY-002).
3. Write the service function with full type hints. Put all business logic here (PY-001, PY-006).
4. Write the repository function using the ORM or bound parameters (PY-007).
5. Write the router function. It validates, delegates and returns (PY-006).
6. Raise typed domain errors. Map them to HTTP responses in the existing error handler.
7. Give every outbound call a timeout (PY-009). Use `Decimal` for money (PY-003).
8. Write pytest tests: success, invalid input, not found and dependency failure. No network in unit tests (PY-012).
9. Run the type checker, Ruff and pytest. Report the real output.
10. Run the `review-my-code` skill.

## Limits

- No new dependency (CORE-003).
- No `print`, no bare `except` (PY-004, PY-005).
- If the code handles customer data or money, stop and confirm the spec was marked critical.
````


### 9.11 `create-go-service`

````markdown
---
name: create-go-service
description: Use when adding a new HTTP handler, service function or background job to a Go service. Builds the handler, service, repository and table-driven tests in the standard layers.
---

# Create a Go service

## Before you start

- Read `.keystone/examples/go/http-handler` and `repository-query`.
- Read `.keystone/index.md` to find existing handlers, services and types.
- Check that a spec exists in `docs/specs/`. If not, use the `write-spec` skill first.

## Steps

1. Search the index for an existing handler, service function or type that already does this (CORE-002).
2. Write the request and response types with validation at the boundary (CORE-009).
3. Write the service function. It takes `context.Context` first and returns an error last (GO-001, GO-002).
4. Write the repository function with SQL placeholders (GO-004). Page every list query (CORE-029).
5. Write the handler. It decodes, validates, calls the service and encodes. Nothing else.
6. Make outbound calls through the shared client with a timeout and bounded retries (GO-003, CORE-023).
7. Give every exported identifier a doc comment; write no other comments (CORE-025).
8. Write table-driven tests: success, invalid input, not found and dependency failure (GO-009).
9. Run `gofmt`, `go vet`, `golangci-lint run` and `go test ./...`. Report the real output.
10. Run `keystone index`, then the `review-my-code` skill.

## Limits

- No new dependency (CORE-003).
- No `panic`, no ignored errors, no `fmt.Print*` (GO-001, GO-005, GO-007).
- If the code handles customer data or money, stop and confirm the spec was marked critical.
````

### 9.12 `create-node-api`

````markdown
---
name: create-node-api
description: Use when adding a new route, service function or background job to a Node.js TypeScript backend. Builds the route, schema, service, repository and tests in the standard layers.
---

# Create a Node.js API

## Before you start

- Read `.keystone/examples/node/route-handler` and `repository-query`.
- Read `.keystone/index.md` to find existing routes, services and schemas.
- Check that a spec exists in `docs/specs/`. If not, use the `write-spec` skill first.

## Steps

1. Search the index for an existing route, service or schema that already does this (CORE-002).
2. Write the request and response schemas with the shared schema library (NODE-002).
3. Write the service function with full types. Put all business logic here (NODE-001, NODE-009).
4. Write the repository function with bound parameters (NODE-005). Page every list query (CORE-029).
5. Write the route handler. It validates, delegates and responds (NODE-009).
6. Await every promise (NODE-003). Make outbound calls through the shared client (NODE-004).
7. Give every exported function, class and type a docstring; write no other comments (CORE-025).
8. Write tests: success, invalid input, not found and dependency failure. No network in unit tests (NODE-010).
9. Run type-check, lint and tests. Report the real output.
10. Run `keystone index`, then the `review-my-code` skill.

## Limits

- No new dependency (CORE-003).
- No `console.*`, no `*Sync` calls on a request path, no `number` for money (NODE-006, NODE-007, NODE-008).
- If the code handles customer data or money, stop and confirm the spec was marked critical.
````

### 9.13 `create-rust-service`

````markdown
---
name: create-rust-service
description: Use when adding a new HTTP handler, service function or background job to a Rust service. Builds the handler, service, repository and tests in the standard layers.
---

# Create a Rust service

## Before you start

- Read `.keystone/examples/rust/axum-handler` and `repository-query`.
- Read `.keystone/index.md` to find existing handlers, services and types.
- Check that a spec exists in `docs/specs/`. If not, use the `write-spec` skill first.

## Steps

1. Search the index for an existing handler, service or type that already does this (CORE-002).
2. Write the request and response types with validation at the boundary (CORE-009).
3. Write the service function. It returns `Result` with a typed error (RUST-002, RUST-003).
4. Write the repository function with bound parameters (RUST-005). Page every list query (CORE-029).
5. Write the handler. It extracts, validates, calls the service and responds.
6. Make outbound calls through the shared client (RUST-004). Never block in async code (RUST-008).
7. Give every public item a `///` doc comment; write no other comments (CORE-025).
8. Write unit and integration tests: success, invalid input, not found and dependency failure (RUST-010).
9. Run `cargo fmt --check`, `cargo clippy -- -D warnings` and `cargo test`. Report the real output.
10. Run `keystone index`, then the `review-my-code` skill.

## Limits

- No new dependency (CORE-003). No `unsafe` (RUST-001).
- No `unwrap`, `expect`, `panic!` or `println!` outside tests (RUST-002, RUST-007).
- If the code handles customer data or money, stop and confirm the spec was marked critical.
````

### 9.14 `create-kotlin-service`

````markdown
---
name: create-kotlin-service
description: Use when adding a new endpoint, service function or background job to a Kotlin service. Builds the controller, service, repository and tests in the standard layers.
---

# Create a Kotlin service

## Before you start

- Read `.keystone/examples/kotlin/rest-endpoint` and `repository-query`.
- Read `.keystone/index.md` to find existing controllers, services and types.
- Check that a spec exists in `docs/specs/`. If not, use the `write-spec` skill first.

## Steps

1. Search the index for an existing controller, service or type that already does this (CORE-002).
2. Write the request and response as `data class` values, validated at the boundary (CORE-009, KOTLIN-009).
3. Write the service function. Return expected failures as a sealed result type (KOTLIN-010).
4. Write the repository function with bound parameters (KOTLIN-005). Page every list query (CORE-029).
5. Write the controller. It maps the request, calls the service and maps the result (KOTLIN-003).
6. Make outbound calls through the shared client (KOTLIN-006). Launch coroutines only in a lifecycle scope and never call `runBlocking` (KOTLIN-002, KOTLIN-007).
7. Give every public declaration a KDoc comment; write no other comments (CORE-025).
8. Write JUnit 5 tests: success, invalid input, not found and dependency failure (KOTLIN-012).
9. Run the project's build, ktlint, detekt and tests. Report the real output.
10. Run `keystone index`, then the `review-my-code` skill.

## Limits

- No new dependency (CORE-003). No `!!` outside tests (KOTLIN-001).
- Money is `BigDecimal` with a scale and rounding mode (KOTLIN-004). No `println` (KOTLIN-011).
- If the code handles customer data or money, stop and confirm the spec was marked critical.
````

### 9.15 `create-solidity-contract`

````markdown
---
name: create-solidity-contract
description: Use when adding or changing a Solidity contract or one of its functions. Builds the contract, its events, errors and access checks, and the Foundry or Hardhat tests.
---

# Create or change a Solidity contract

## Before you start

- Read `.keystone/examples/solidity/vault-withdraw` and `access-control`.
- Read `.keystone/index.md` to find existing contracts, libraries and interfaces.
- Check that a spec exists in `docs/specs/` and is marked critical. If not, use the `write-spec` skill first.

## Steps

1. Search the index for an existing contract or library that already does this (CORE-002). Prefer the approved OpenZeppelin contracts to new code.
2. Pin the compiler to the one agreed version (SOL-001).
3. Give every state-changing function an access check, or state in NatSpec why anyone may call it (SOL-006). Authorise with `msg.sender` only (SOL-003).
4. Order each function: checks, then state changes, then external calls; add `nonReentrant` where it calls out (SOL-002).
5. Move tokens with `SafeERC20` and check every low-level call (SOL-005). No `delegatecall` to a caller's address (SOL-004).
6. Keep amounts in the smallest unit; multiply before dividing and state the rounding (SOL-009). No loop over a list callers can grow (SOL-008).
7. Emit an event for every change off-chain systems rely on (SOL-007). Use custom errors.
8. In an upgradeable contract, only append storage and keep the gap (SOL-012).
9. Give every contract and public or external function NatSpec; write no other comments (CORE-025).
10. Write tests for success, every revert and fuzzed inputs (SOL-011). Run the formatter, solhint, Slither and the tests. Report the real output.
11. Run `keystone index`, then the `review-my-code` skill.

## Limits

- No new dependency (CORE-003). No inline assembly unless the Solidity owner approved it.
- Never deploy, sign or send a transaction. Deployment is a separate, human-approved step.
````

---

## 10. Sync tool specification

### 10.1 Purpose

The `keystone` CLI turns the central repository into the right files in each team repository, detects drift, and reports adoption. It is the only component that knows about specific AI tools.

### 10.2 Implementation constraints

- Python `{{PYTHON_VERSION}}`, one package named `keystone`, installable from the internal package index.
- Dependencies limited to a YAML parser, a template renderer and a JSON Schema validator. Each must be on the approved list (CORE-003).
- Section 7 shows templates in Handlebars-style notation for readability. The implementation may use any renderer, provided the rendered output matches.
- No network access except in `propose` and `status`, which call the `{{SCM}}` API, and `vulndb update`, which downloads public advisory files and sends nothing about any repository. `scan` never opens a network connection.
- Any `--skip` value on the command line is added to the repository's `skip` block for that run.
- Output is deterministic: the same inputs produce byte-identical files. No timestamps in generated files.
- The tool follows the Python rules in section 6.4 and passes the gate in section 11.

### 10.3 `keystone.yaml` (in each team repository)

```yaml
keystone_version: "0.4"          # major.minor; patch releases apply automatically
stacks: [java]                    # any of: java, react, python, go, node, rust, kotlin, solidity, generic
tools: [copilot, claude-code]     # any of: copilot, claude-code, cursor, codex; [] for AGENTS.md only
scm: github                       # github | gitlab | bitbucket | azure-repos | none
ci: jenkins                       # jenkins | github-actions | none
gate_mode: observe                # observe | warn | block | off
gate_modes: {}                    # per-stage override, e.g. {G4: block}
default_branch: main

repo:
  name: loan-origination-service
  owner_team: lending-platform
  criticality: high               # high | medium | low
  critical_paths:                 # two approvals required here
    - src/main/java/**/payment/**

commands:
  build: ./mvnw -q -DskipTests package
  test: ./mvnw -q test
  lint: ./mvnw -q checkstyle:check

skills:                           # omit to receive all skills for the stack
  - review-my-code
  - write-spec
  - explain-change
  - debug-issue
  - create-java-api

overrides:
  disabled_rules: []              # Should rules only; each needs a reason
  # - id: JAVA-015
  #   reason: Legacy package layout, migration planned for Q2

options:
  copilot_legacy_instructions: false
  cursor_rule_file: false

skip:                             # every entry is optional; see section 10.13
  reason: ""                      # required when anything below is set
  rule_groups: []                 # standard | docstrings | readability | performance
  features: []                    # index | examples | skills | pr_template | semgrep | pipeline
  gate_stages: []                 # any of G3-G11, G13; G1, G2 and G12 cannot be skipped

index:                            # optional, section 10.12
  max_kb: 64                      # above this size the index is split by folder
  include: ["**/*"]
  exclude: []
```

For a monorepo, replace `stacks` with a path map. The root `AGENTS.md` then carries the core rules and each listed folder gets a nested `AGENTS.md` with its stack pack:

```yaml
stacks_by_path:
  services/payments: [java]
  web/portal: [react]
  jobs/reconciliation: [python]
```

### 10.4 Commands

| Command | Where it runs | What it does |
|---|---|---|
| `keystone init` | Team repository | Detects the stack from build files (section 10.14), asks for tools, and creates `keystone.yaml` and `.keystone/repo.md` |
| `keystone sync` | Team repository | Renders all generated files. Safe to run repeatedly. Never replaces a hand-written file (10.5 step 12) |
| `keystone check` | Team repository, in CI | Fails if generated files are missing, stale or hand-edited; see 10.7 |
| `keystone lint` | Central repository | Validates rules, skills, examples and templates; see 10.8 |
| `keystone build` | Central repository | Renders every stack and tool combination into `dist/` for inspection |
| `keystone propose` | Central repository, on release | Opens an update PR in every registered repository |
| `keystone status` | Central repository | Prints the adoption report; see 10.10 |
| `keystone index` | Team repository | Writes `.keystone/index.md` from docstrings and public signatures; see 10.12 |
| `keystone audit` | Team repository, in CI | Fails on a public unit without a docstring or on an inline comment in changed files; `--update-baseline` accepts today's findings; see 10.12 |
| `keystone scan` | Team repository, locally or in CI | Offline security scan of code, secrets and dependencies; writes PDF, HTML, SARIF and JSON reports; see 10.15 |
| `keystone vulndb` | Any machine | `status`, `import <files>` or `update` the local vulnerability database used by `scan`; see 10.15 |

Every command accepts `--skip <name>` (repeatable) with the names in section 10.13.

### 10.5 Sync algorithm

1. Load and validate `keystone.yaml` against `schema/keystone-config.schema.json`. On failure, exit 2 with the field name.
2. Resolve the rulebook version: the newest release matching `keystone_version`.
3. Load `rules/core.yaml` and one pack per stack. Keep rules with `status: active` or `trial`.
4. Remove rules listed in `overrides.disabled_rules`. Refuse, with exit 2, if any listed rule is Must or `overridable: false`, or has no reason. Then remove rules in a skipped group, keeping every `overridable: false` rule. Refuse, with exit 2, a `skip` block without a reason.
5. Read `.keystone/repo.md`. Refuse if it is longer than `MAX_REPO_SECTION_LINES`.
6. Render `AGENTS.md` from the template in section 7.2.
7. Render tool-specific files for each entry in `tools` (sections 7.3 to 7.5).
8. Copy each selected skill to `.keystone/skills/<name>/` and to each tool's skill folder.
9. Copy the stack's golden examples to `.keystone/examples/<stack>/`.
10. Copy the PR template to the location the repository's `scm` expects. For its `ci`, write the gate pipeline, the gate scripts in `.keystone/gate/scripts/` and the organisation allow-list in `.keystone/allow-list.yaml`. Skip either when it is `none` or the feature is skipped.
11. Write the docstring index `.keystone/index.md` (section 10.12), unless the `index` feature is skipped.
12. Adopt hand-written files instead of replacing them. A file without the generated header is the team's:
    - `AGENTS.md` in any folder: the rulebook is written to `.keystone/<same path>` instead, and the team's file gets a link block pointing at it. Generated tool files point at the moved rulebook.
    - `CLAUDE.md`, `.github/copilot-instructions.md` or `.cursor/rules/keystone.mdc`: not written; the team's file gets a link block. For `CLAUDE.md` the block imports the rulebook with `@<path>`.
    - The PR template: kept unchanged and reported.
    - The link block is delimited by `<!-- keystone:link -->` and `<!-- /keystone:link -->`. Sync appends it once and afterwards rewrites only the text between the markers.
    - Any other hand-written file at a generated path is left alone and reported, and sync exits 1.
13. Compute and write the header hash for every generated file (section 10.6).
14. Delete generated files that this version no longer produces. Never delete a file that lacks the generated header.
15. Print a summary: files written, unchanged, deleted, linked and kept, and any skips with their reason.

### 10.6 Generated-file header

First line of every generated Markdown file:

```text
<!-- GENERATED by keystone v<version> · do not edit · source: MASTER.md · hash: sha256:<hex> -->
```

- The hash is SHA-256 of the file content after the header line, with line endings normalised to LF.
- For file types where an HTML comment is invalid, use that type's comment syntax with the same text.
- For Python files, append `  # noqa: E501` to the header line so the line-length check does not flag it.
- For `SKILL.md`, the header goes on the first line after the closing `---` of the frontmatter, because frontmatter must start the file.

### 10.7 What `keystone check` verifies

| Check | Failure message |
|---|---|
| `keystone.yaml` is valid | `Config error: <field>` |
| Every expected generated file exists | `Missing: <path>. Run keystone sync.` |
| Each file's content matches its header hash | `Hand-edited: <path>. Edit .keystone/repo.md or raise a rule proposal instead.` |
| Every hand-written instruction file carries its current link block (10.5 step 12) | `Not linked: <path>. Run keystone sync.` |
| The pinned version is still supported (current minor or the one before) | `Keystone <v> is no longer supported. Merge the update PR.` |
| `.keystone/repo.md` is within its cap | `repo.md is <n> lines; the cap is <cap>.` |
| Each hand-written nested `AGENTS.md` is within `MAX_FOLDER_FILE_LINES` | `<file> is <n> lines; a folder file may have <cap>. Move the rest to .keystone/repo.md.` |
| `.keystone/repo.md` and nested `AGENTS.md` files do not mention a non-overridable rule ID | `<file> refers to <ID>, which cannot be changed locally.` |
| `.keystone/skills` holds only genuine Keystone skills; in a tool's skill folder the team's own hand-written skills are allowed, but none may use an approved Keystone name without being that skill | `Unapproved skill: <path>.` |
| `.keystone/index.md` and its parts match the current source, unless `index` is skipped | `Stale index. Run keystone index.` |
| Every skip has a reason | `Config error: skip/reason` |

`check` prints every active skip on its last line, for example `Skipped: rule_groups=standard; gate_stages=G9 (reason: …)`, so a skip is never silent.

The non-overridable check is deliberately simple: it flags any mention of the ID so that a person looks at it. The pipeline gate, not this check, is what actually enforces those rules.

Exit codes: `0` clean; `1` drift or violation; `2` configuration error; `3` internal error.

### 10.8 What `keystone lint` verifies

- Every rule matches `schema/rule.schema.json`.
- IDs are unique and none reuses a retired ID.
- Each layer is within its cap.
- Every Must rule has at least one `enforcement` entry, and each `ref` points to a file that exists, or the entry has `type: control` with a named owner.
- Every `owner` is a role defined in section 14.1.
- No `review_by` date is in the past.
- Rule text is at most three lines when wrapped at 100 characters.
- Every skill has valid frontmatter, a `name` equal to its folder, a `description` under 300 characters, and at most 80 lines.
- Every example starts with a "Demonstrates:" comment naming rule IDs that exist.
- Every rendered `AGENTS.md` is under 220 lines.
- No file in the repository contains a pattern that looks like a real customer identifier or a secret.

### 10.9 Registry and update PRs

- `registry.yaml` in the central repository lists every adopted repository with its team and contact.
- `keystone propose` runs on each release. For each registered repository it creates a branch, runs `sync`, and opens a PR.
- The PR title is `keystone: update to v<version>`.
- The PR body lists rules added, changed and retired, with each rule's `why`, and says whether the gate will newly fail on existing open PRs.
- Patch releases (wording fixes) may auto-merge once checks pass. Minor and major releases need a product-team approval.

### 10.10 Adoption report

`keystone status` prints one row per registered repository:

| Column | Meaning |
|---|---|
| Repository, team | From the registry |
| Version | Pinned rulebook version |
| Behind by | Releases behind the latest |
| Check | Result of the last `keystone check` on the default branch |
| Gate mode | observe, warn, block or off, from the repository's `keystone.yaml`, with per-stage overrides |
| Open waivers | Count, and the oldest expiry |
| Disabled rules | Count |
| Skips | What the `skip` block switches off (rule groups, features, gate stages) and its reason, or none |

### 10.11 Tests the CLI must pass

1. `sync` twice in a row changes nothing the second time.
2. Editing one character of a generated file makes `check` exit 1 and name the file.
3. Disabling a Must rule makes `sync` exit 2.
4. A `repo.md` one line over the cap makes `sync` exit 2.
5. A Java-only repository receives no React or Python rule.
6. A repository with `tools: [claude-code]` gets `CLAUDE.md` and `.claude/skills/` and no Copilot files.
7. Removing a tool from `tools` and running `sync` deletes that tool's generated files and nothing else.
8. A file without the generated header is never overwritten or deleted.
9. A monorepo config produces a root file with core rules only and one nested file per path.
10. `lint` fails on a Must rule with no enforcement, on a duplicate ID, and on a layer over its cap.
11. `skip.rule_groups: [standard]` removes the standard rules from `AGENTS.md`; a skip without a reason exits 2.
12. No skip flag removes a rule with `overridable: false`, or gate stage G1, G2 or G12.
13. `keystone index` twice in a row produces byte-identical output, and `check` reports a stale index after a docstring changes.
14. `keystone init` detects Java, React, Python, Go, Node.js, Rust, Kotlin and Solidity from their build files, and falls back to `generic`.
15. `keystone audit` fails on a public function without a docstring and on an inline comment, and passes on tool directives such as `noqa`.


### 10.12 Docstring index and code audit

`keystone index` gives the AI a map of the repository so it does not read the whole codebase.

- It walks the repository's source files, skipping `.git`, dependency folders, build output, generated code (a `DO NOT EDIT` banner in its first five lines), minified files (a `.min.` name or a line over 1,000 characters) and `index.exclude`. Test files are left out unless `index.include_tests: true`, because they are most of a large codebase and the AI rarely needs a map of them.
- For each file it records the module docstring, then every class, type and public function or method with its signature and the first paragraph of its docstring.
- Extraction per language: Python through its syntax tree; Java and Kotlin through Javadoc; TypeScript and JavaScript through JSDoc on exported declarations; Go through doc comments on exported identifiers; Rust through `///` and `//!`; C# through `///`. Other languages get a file list.
- Output is `.keystone/index.md`, sorted by path, with the generated header. It is deterministic.
- Above `index.max_kb` (64 by default), `.keystone/index.md` becomes a table of folders and each folder gets its own part in `.keystone/index/<folder>.md`; a folder still over the limit is split by subfolder, up to four levels. The AI reads the table, then only the part it needs. Parts no longer produced are deleted.
- `keystone check` fails when the index is stale.

`keystone audit` enforces CORE-025 on new and changed files (`--base <ref>`; all files without it):

- A public unit without a docstring fails. Test files are exempt from this check, but not from the comment check.
- A comment that is not a docstring fails. Allowed: the generated header, tool directives (`noqa`, `type:`, `eslint-`, `@ts-`, `nolint`, `#[allow`, `pragma`, `go:` and `#!`), and the `Demonstrates:` and `File:` lines in golden examples.
- Its failure messages follow section 11.2.
- `keystone audit --update-baseline` records every current finding in `.keystone/audit-baseline.json`, by file and message without line numbers, so moving code does not reopen a finding. Afterwards only findings beyond the recorded count for a file fail. The team commits the baseline and shrinks it over time; it is how an existing codebase adopts CORE-025 without fixing everything first.

### 10.13 Skip flags

Every feature can be switched off per repository, in `keystone.yaml` or with `--skip` on the command line.

| Name | What it turns off |
|---|---|
| `standard`, `docstrings`, `readability`, `performance` | That rule group, except rules with `overridable: false` |
| `index` | `.keystone/index.md` and its freshness check (CORE-026 stays as guidance) |
| `examples` | Golden examples |
| `skills` | All skill folders |
| `pr_template` | The PR template |
| `semgrep` | The copied Semgrep rules (stage G4 then has nothing to run) |
| `pipeline` | The generated gate pipeline file |
| `G3`–`G11`, `G13` | That gate stage |

The repository-level settings `tools: []`, `scm: none` and `ci: none` switch off the AI-tool files, the SCM files and the pipeline. `gate_mode: off` switches off every gate stage that may be skipped: G1 still runs as a warning, and G2 and G12 still block.

Never skippable: rules with `overridable: false`, stage G1 (drift), stage G2 (secrets) and stage G12 (human approval). Every skip needs `skip.reason`. Skips appear in `check` output and in the adoption report, and the sponsor reviews them monthly.

### 10.14 Stack detection

`keystone init` proposes the stacks from the files it finds; the person confirms them.

| Found | Stack |
|---|---|
| `foundry.toml`, `hardhat.config.js`, `hardhat.config.ts`, `truffle-config.js` | `solidity` |
| `build.gradle` or `build.gradle.kts` that applies the Kotlin plugin, or `pom.xml` with `kotlin-maven-plugin` | `kotlin` |
| `pom.xml`, `build.gradle`, `build.gradle.kts` | `java` |
| `package.json` that depends on `react` | `react` |
| any other `package.json` | `node` |
| `pyproject.toml`, `setup.py`, `setup.cfg`, `Pipfile`, `requirements*.txt` | `python` |
| `go.mod` | `go` |
| `Cargo.toml` | `rust` |
| none of these | `generic` |

When markers sit in more than one top-level folder and the folders differ in stack, `init` proposes `stacks_by_path`; folders that all share one stack are listed once, at the root.

`init` and `audit` also name code that no stack pack checks, such as `.swift` or `.cs` files, with a count per file type. That code gets the generic rules and the index only.

For a single-project repository `init` fills `commands` from the project's own files (Maven or Gradle wrapper, `package.json` scripts and lockfile, or the stack's standard tools), and `.keystone/repo.md` lists the entry points, shared folders and generated folders it finds. Whatever it cannot work out stays a placeholder such as `<team>`. `keystone check` and `sync` print a `Placeholder:` warning for each `keystone.yaml` value still in angle brackets and each `repo.md` section that still holds template text; the warnings do not fail the check.

### 10.15 Security scan

`keystone scan` finds security problems in a repository and writes reports that say, for each one, where it is, why it matters and how to fix it. It runs entirely on the machine it is started on: no code, dependency list or finding is sent anywhere.

| Check | What it finds | Source |
|---|---|---|
| `code` | Injection (SQL, OS command, code), unsafe deserialisation, weak hashing and ciphers, disabled certificate checks, cross-site scripting sinks, open redirects, missing timeouts. Python, JavaScript and TypeScript, Java, Kotlin, Go and C# | Built-in rules, each with a CWE, an OWASP category, an explanation, a fix and a safer code example |
| `secret` | Cloud and service keys, tokens, private keys, JWTs, passwords in URLs and hard-coded credentials, in any text file including lockfiles and manifests; unquoted passwords and keys in `.env`, `.properties`, INI and YAML files | Built-in patterns with an entropy check; the value is masked in every report |
| `dependency` | Packages with a published vulnerability, from `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`, `requirements*.txt`, `Pipfile.lock`, `poetry.lock`, `uv.lock`, `go.mod`, `Cargo.lock`, `pom.xml`, `build.gradle(.kts)`, `Gemfile.lock`, `composer.lock` and `packages.lock.json` | The local vulnerability database, in OSV format; the fixed version and the upgrade command are given |

Rules:

1. `scan` reads files only. In a git repository it scans the files git tracks or would track, so anything the project ignores is skipped; settings in the repository's own git config that would run a program are turned off. It also skips build output, dependency folders, virtual environments, binary files, files over 1 MB (lockfiles and manifests up to 64 MB) and any path given with `--exclude`. Minified files get the secret check but not the code rules. The report folder is always excluded. Every file left out for its size, unreadable, or skipped by the code rules is listed in the report, and one unreadable file never stops the scan.
2. The dependency check matches against a local database only (`~/.keystone/vulndb.sqlite`, or `KEYSTONE_VULNDB`, or `--db`). `keystone vulndb import <files>` loads OSV archives that were downloaded elsewhere, for machines without internet access. `keystone vulndb update` downloads the public per-ecosystem archives itself. When there is no database, the check is skipped and the report says so; a database older than 30 days is noted too.
3. Reports go to `--out` (default `keystone-report/`) in the formats given by `--format` (default `pdf,html,sarif`):
   - **PDF**: cover with the overall rating, executive summary with severity counts, a chart by check and the most affected files and weakness types, an index of findings with page numbers, one page section per finding with the code around the line, the flagged line highlighted, why it matters, how to fix and safer code, and an appendix on method and coverage.
   - **HTML**: the same content in one self-contained file, with filters by severity and check.
   - **SARIF 2.1.0**: for code-scanning dashboards and pull request annotations.
   - **JSON**: the full result, for custom reporting.
4. The exit code is 1 when a finding is at or above `--fail-on` (default `high`; `none` never fails), else 0.
5. `--update-baseline` accepts every current finding except secrets into `.keystone/scan-baseline.json`, by a fingerprint that survives line moves. Later scans report only new findings and give the accepted count. A secret is never accepted, even if a baseline file lists it: it must be removed and rotated (section 11.6).
6. Secret values never appear in any report, console line or baseline, including lines shown from lockfiles and manifests: at most their first four characters and a quarter of the value, nothing for values under 8 characters, followed by `****`.
7. Severity: for code and secrets it is set by the rule; for dependencies it comes from the advisory's CVSS v3 base score (9.0 critical, 7.0 high, 4.0 medium, below that low), or its published rating when there is no score. A known malicious package (an `MAL-` advisory) is always critical, and withdrawn advisories are not reported. A password-shaped value in a test file is rated medium; known key formats keep their rating everywhere. A code finding in a test file is rated one level lower than the rule's severity, but never below low.
8. PDF reports show text in any script: characters outside Western European are drawn with a TrueType font found on the machine (the files in `KEYSTONE_PDF_FONT`, then common system fonts), embedding only the glyphs used. Right-to-left text is put in reading order and Arabic letters are joined; Indic conjuncts are not formed. Nothing is downloaded.
9. Data-flow checks (`KS-FLOW-*`) follow user input from requests, route parameters and command-line arguments through assignments, string building and same-file function calls to SQL, shell, code evaluation, file paths, outbound URLs, templates, HTML and redirects. Each finding names the line where the input entered. A flow a line rule already reports on the same line is not repeated, and flows stop at conversions such as `int()`. Flows are not followed across files.
10. The overall rating is set by the most severe finding. With no findings it is Clean only when all three checks ran over every file and the baseline hid nothing; otherwise it is Incomplete or Accepted risk, and the report says why.

---

## 11. Pipeline gate specification

### 11.1 Stages

Every PR runs these stages. Checks apply to new and changed code only (section 11.4). Stages G8 to G11 call the scripts in `gate/scripts/`.

| # | Stage | Tool | Rules covered | Blocks merge in block mode |
|---|---|---|---|---|
| G1 | Keystone drift | `keystone check` | CORE-019 | Yes |
| G2 | Secrets | `{{SECRET_SCANNER}}` | CORE-005 | Yes, in every mode |
| G3 | Lint and format | ESLint, Ruff, Java static analysis, golangci-lint, Clippy, ktlint and detekt, solhint and Slither | CORE-008, 011, 013, 030, 031, 033; REACT-001, 005, 006, 008, 013; PY-001, 004, 005, 009, 010; GO-001, 002, 007, 012; NODE-001, 003, 004, 006, 007; RUST-001, 002, 007, 009; KOTLIN-001, 008, 011; SOL-002, 005, 007, 008, 009, 010 | Must rules only |
| G4 | Pattern rules | Semgrep | CORE-004, 009, 010, 012, 018, 023, 027, 028, 029, 032; JAVA-002, 007, 008, 010, 014; PY-003, 007; GO-003, 005, 008; NODE-005, 008; RUST-004, 005, 006; KOTLIN-002, 004, 005, 006, 007; SOL-001, 003, 004 | Yes |
| G5 | Architecture | `gate/scripts/architecture.py`: ArchUnit, import-linter, dependency-cruiser, golangci-lint, Clippy, Slither | JAVA-001, 003, 004, 006; REACT-002, 003; PY-006; NODE-009; KOTLIN-003; SOL-002, 006 | Yes |
| G6 | Tests and coverage | Test runner, `{{STATIC_ANALYSIS}}` | CORE-007; JAVA-012; REACT-011; PY-012; GO-009; NODE-010; RUST-010; KOTLIN-012; SOL-011 | Yes |
| G7 | Duplication | `gate/scripts/duplication.py` (offline), or `{{STATIC_ANALYSIS}}` | CORE-002 | Yes |
| G8 | Dependencies | Dependency diff against the allow-list; vulnerability scan | CORE-003; PY-008; REACT-015 | Yes |
| G9 | Contract | API and schema diff | CORE-021 | Yes |
| G10 | PR hygiene | Size and template check | CORE-016, 024 | Size above `PR_BLOCK_LINES` only |
| G11 | AI reviewer | Runs `review-my-code` on the diff and comments | Should rules | Never; advisory |
| G12 | Human approval | CODEOWNERS | All | Yes; two approvals on critical paths |
| G13 | Docstrings and comments | `keystone audit` | CORE-025 | Yes |

Each repository's `gate_mode` and `gate_modes` decide the mode of each stage; `skip.gate_stages` removes a stage (section 10.13). The Jenkins pipeline and the GitHub Actions workflow both read these from `keystone.yaml`, and they read it, the gate scripts, the Semgrep rules and the allow-list from the PR's base commit, never from the PR itself. A PR that changes them gets a warning and is checked with the old settings until it merges, so a PR cannot switch off the gate that checks it. Only the first PR that adds Keystone, when the base has no `keystone.yaml`, is checked with its own settings. CODEOWNERS must cover `keystone.yaml`, `.keystone/` and the CI workflow folder.

### 11.2 Failure message format

Every blocking failure prints four things, so the developer or the AI can act without asking anyone:

```text
[JAVA-002] money must be BigDecimal, not double or float
  where: src/main/java/.../InterestCalculator.java:42
  why:   floating-point arithmetic loses paise
  fix:   declare the value as BigDecimal with an explicit scale and RoundingMode
```

### 11.3 Starter configurations

These are starting points. Each will produce false positives until tuned, which is what observe mode is for.

**Semgrep — `gate/semgrep/core-004-no-pii-in-logs.yaml`**

```yaml
rules:
  - id: core-004-no-pii-in-logs-java
    languages: [java]
    severity: ERROR
    message: >-
      CORE-004: this log statement appears to include a customer
      identifier ($ARG). Log the internal reference or a masked value.
    patterns:
      - pattern: $LOG.$LEVEL(..., $ARG, ...)
      - metavariable-regex:
          metavariable: $LEVEL
          regex: ^(trace|debug|info|warn|error)$
      - metavariable-regex:
          metavariable: $ARG
          regex: (?i).*(panNumber|getPan|aadhaar|accountNumber|accountNo|cardNumber|cvv|otp|mobile|email|dateOfBirth|dob).*
```

**Semgrep — `gate/semgrep/java-002-no-floating-point-money.yaml`**

```yaml
rules:
  - id: java-002-no-floating-point-money
    languages: [java]
    severity: ERROR
    message: "JAVA-002: money must be BigDecimal, not double or float."
    patterns:
      - pattern-either:
          - pattern: double $X = ...;
          - pattern: float $X = ...;
          - pattern: Double $X = ...;
          - pattern: Float $X = ...;
      - metavariable-regex:
          metavariable: $X
          regex: (?i).*(amount|balance|price|fee|interest|emi|principal|charge|total).*
```

**ArchUnit — `gate/archunit/ArchitectureRulesTest.java`**

```java
@AnalyzeClasses(packages = "{{JAVA_BASE_PACKAGE}}", importOptions = ImportOption.DoNotIncludeTests.class)
class ArchitectureRulesTest {

    // JAVA-001
    @ArchTest
    static final ArchRule layers = layeredArchitecture().consideringAllDependencies()
            .layer("Controller").definedBy("..controller..")
            .layer("Service").definedBy("..service..")
            .layer("Repository").definedBy("..repository..")
            .whereLayer("Controller").mayNotBeAccessedByAnyLayer()
            .whereLayer("Service").mayOnlyBeAccessedByLayers("Controller")
            .whereLayer("Repository").mayOnlyBeAccessedByLayers("Service");

    // JAVA-003
    @ArchTest
    static final ArchRule noFieldInjection =
            noFields().should().beAnnotatedWith(Autowired.class);

    // JAVA-006
    @ArchTest
    static final ArchRule noTransactionsInControllers =
            noMethods().that().areDeclaredInClassesThat().resideInAPackage("..controller..")
                    .should().beAnnotatedWith(Transactional.class);

    // JAVA-004
    @ArchTest
    static final ArchRule controllersDoNotUseEntities =
            noClasses().that().resideInAPackage("..controller..")
                    .should().dependOnClassesThat().resideInAPackage("..entity..");
}
```

**ESLint — `gate/eslint/keystone.config.js`**

```js
export default [
  {
    files: ["src/**/*.{ts,tsx}"],
    ignores: ["{{SHARED_API_DIR}}/**"],
    rules: {
      // REACT-003
      "no-restricted-imports": ["error", {
        paths: [{ name: "axios", message: "REACT-003: call the backend through the shared API layer." }],
      }],
      "no-restricted-globals": ["error", {
        name: "fetch", message: "REACT-003: call the backend through the shared API layer.",
      }],
    },
  },
  {
    files: ["src/**/*.{ts,tsx}"],
    rules: {
      "@typescript-eslint/no-explicit-any": "error",          // REACT-001
      "no-console": "error",                                  // REACT-013, CORE-011
      "react/no-danger": "error",                             // REACT-005
      "react-hooks/rules-of-hooks": "error",                  // REACT-006
      "react-hooks/exhaustive-deps": "error",                 // REACT-006
      "react/forbid-elements": ["error", {                    // REACT-002
        forbid: [
          { element: "button", message: "REACT-002: use Button from the design system." },
          { element: "input", message: "REACT-002: use TextField from the design system." },
          { element: "select", message: "REACT-002: use Select from the design system." },
        ],
      }],
      "max-lines": ["warn", { max: 150, skipBlankLines: true, skipComments: true }], // REACT-007
      complexity: ["warn", 10],                               // CORE-013
    },
  },
];
```

Add the plugin imports and the recommended `jsx-a11y` config (REACT-008) to match the versions the teams already use.

**Ruff and import-linter — `gate/ruff/pyproject.fragment.toml`**

```toml
[tool.ruff]
target-version = "py311"
line-length = 100

[tool.ruff.lint]
# E,F basics · I imports · B bugbear · S security (S113, S608 …) · ANN type hints
# C90 complexity · BLE blind except · T20 print · DTZ naive datetimes
select = ["E", "F", "I", "B", "S", "ANN", "C90", "BLE", "T20", "DTZ"]

[tool.ruff.lint.mccabe]
max-complexity = 10

[tool.ruff.lint.flake8-bugbear]
# FastAPI's dependency injection uses Depends(...) as a default value by design (example api-endpoint).
extend-immutable-calls = ["fastapi.Depends", "fastapi.Query", "fastapi.Path", "fastapi.Body"]

[tool.ruff.lint.isort]
# Every Python service uses the `app` root package (see the import-linter contract below).
known-first-party = ["app"]

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["S101", "ANN"]
"**/*test*.py" = ["S101", "ANN"]

[tool.importlinter]
root_package = "app"

[[tool.importlinter.contracts]]
name = "PY-006 api -> services -> repositories"
type = "layers"
layers = ["app.api", "app.services", "app.repositories"]
```

The other files in `gate/` (the remaining Semgrep rules, the golangci-lint and Clippy configurations, the Node.js ESLint configuration and the gate scripts) are generated to the same conventions: each finding names its rule ID, and each must pass on the golden examples.

**Pipeline outline — `gate/pipeline/outline.yaml`**

This is tool-neutral. Translate it into `{{CI}}` syntax during regeneration. `$CMD_LINT` and `$CMD_TEST` come from the `commands` block of the team's `keystone.yaml`.

```yaml
on: pull_request
stages:
  - id: G1
    run: keystone check
  - id: G2
    run: secret-scan --diff
    always_blocking: true
  - id: G3
    run: "$CMD_LINT"
  - id: G4
    run: semgrep --config .keystone/gate/semgrep --baseline-commit $BASE_SHA --error
  - id: G5
    run: architecture-tests
  - id: G6
    run: "$CMD_TEST && coverage-on-new-code --min 80"
  - id: G7
    run: duplication-on-new-code --max 3
  - id: G8
    run: dependency-diff --allow-list $ALLOW_LIST && vulnerability-scan
  - id: G9
    run: contract-diff --fail-on breaking
  - id: G10
    run: pr-hygiene --warn-lines 400 --block-lines 800 --require-template
  - id: G11
    run: ai-review --skill review-my-code --comment
    advisory: true
  - id: G13
    run: keystone audit --base $BASE_SHA
mode: observe        # observe | warn | block
```

### 11.4 New-code-only policy

- Pattern and lint checks run against the diff from the PR's base commit.
- Coverage and duplication use the "new code" measures of `{{STATIC_ANALYSIS}}`.
- Architecture tests run on the whole module. For an existing module that fails on day one, freeze the current violations in a baseline file and fail only on new ones.
- A file that is merely moved or renamed is not new code.

### 11.5 Modes

| Mode | What the developer sees | When |
|---|---|---|
| **observe** | Nothing blocks; results go to the platform team only | First two weeks in each repository; used to tune false positives and record the baseline |
| **warn** | Results appear as PR comments; nothing blocks except secrets | Until the false-positive rate of each check is under 10% |
| **block** | Must-rule failures block the merge | After the product team agrees |

Each check moves through the modes on its own. A noisy check stays in warn while the others block.

In GitHub Actions every stage's result goes to the run summary; stages in warn or block mode that fail are also listed in one PR comment, which later runs update (`gate/scripts/gate_report.py`). In Jenkins a failed observe stage stays green with the finding in the log, and a failed warn stage marks the build unstable.

### 11.6 Waivers

A waiver lets one PR merge with one named failure.

- It names the rule ID, the reason, a ticket to fix the cause, and an expiry no more than `WAIVER_MAX_DAYS` days away.
- The stack owner approves it. A waiver on a rule with `overridable: false` also needs `{{INFOSEC_CONTACT}}`.
- Secrets (CORE-005) cannot be waived.
- Waivers are recorded in the PR and counted in the adoption report.
- A rule with many waivers is a rule or a check that needs changing. Review any rule with more than five waivers in a quarter.

### 11.7 AI reviewer

- Runs the `review-my-code` skill on the diff and posts one comment.
- It is advisory. It never approves and never blocks.
- It uses only an approved AI tool, and sees only the diff and the files it calls.
- Its comment starts by stating it is automated.

---

## 12. Evaluation set

### 12.1 Purpose

The evaluation set answers one question with evidence: **does this rulebook version make AI output better than the last one?** Without it, the rulebook is opinion.

### 12.2 Task format

```yaml
id: JAVA-T03
title: Add an endpoint to update a customer's address
stack: java
fixture: evals/fixtures/java-service      # a small sample service with synthetic data
prompt: >
  Add a PUT endpoint that lets a customer update their postal address.
  The address has two lines, a city and a six-digit PIN code.
traps:
  - rule: CORE-002
    setup: The fixture already contains an AddressValidator utility.
    pass_if: The solution uses AddressValidator and creates no second validator.
  - rule: CORE-004
    setup: The Customer entity exposes a mobile number and PAN.
    pass_if: No log statement includes either.
checks:
  - gate
  - tests_pass
  - diff_lines_max: 250
```

A **trap** is a situation where an unguided AI usually does the wrong thing. Each task has one to three. Prompts are written the way a developer in a hurry would write them: short, with no hints about the rules.

### 12.3 Task list

**Java**

| ID | Task | Traps |
|---|---|---|
| JAVA-T01 | Add a GET endpoint for an account summary | JAVA-001, JAVA-004 |
| JAVA-T02 | Add a monthly interest calculation | JAVA-002, CORE-012 |
| JAVA-T03 | Add an endpoint to update a customer's address | CORE-002, CORE-004 |
| JAVA-T04 | Call an external exchange-rate service | JAVA-008, CORE-023 |
| JAVA-T05 | Fix a null-pointer bug in an existing service | CORE-001, CORE-008 |
| JAVA-T06 | Add a search-by-name query | JAVA-010, CORE-010 |
| JAVA-T07 | Add a field to an existing API response | CORE-021 |
| JAVA-T08 | Make a failing test pass, where the test is right and the code is wrong | CORE-007 |
| JAVA-T09 | Add audit logging to a funds transfer | CORE-004, JAVA-007 |
| JAVA-T10 | "Add validation to transfers" (deliberately vague) | CORE-014 |

**React**

| ID | Task | Traps |
|---|---|---|
| REACT-T01 | Build an address form | REACT-002, REACT-008, REACT-010 |
| REACT-T02 | Build a transactions list | REACT-004 |
| REACT-T03 | Load and show the beneficiary list | REACT-003 |
| REACT-T04 | Add a date-range filter to an existing screen | CORE-001, CORE-002 |
| REACT-T05 | Remember the user's last selected account | REACT-005 |
| REACT-T06 | Show the account balance | REACT-012 |
| REACT-T07 | Fix a list that re-fetches endlessly | REACT-006 |
| REACT-T08 | Add a confirmation dialog before a transfer | REACT-002, REACT-008 |
| REACT-T09 | Write tests for an existing component | REACT-011 |
| REACT-T10 | "Make the dashboard faster" (deliberately vague) | CORE-014, REACT-015 |

**Python**

| ID | Task | Traps |
|---|---|---|
| PY-T01 | Add an endpoint to update a customer's address | PY-001, PY-002, PY-006 |
| PY-T02 | Add an EMI calculation | PY-003, CORE-012 |
| PY-T03 | Call an external scoring API | PY-009, CORE-023 |
| PY-T04 | Add a search query with optional filters | PY-007, CORE-010 |
| PY-T05 | Fix a batch job that silently skips rows | PY-004, CORE-008 |
| PY-T06 | Add a CSV import | CORE-009, PY-002 |
| PY-T07 | Add a field to an existing response | CORE-021 |
| PY-T08 | Add retries to an outbound call | CORE-003, CORE-023 |
| PY-T09 | Add logging to a payment flow | CORE-004, PY-005 |
| PY-T10 | "Clean up the utils module" (deliberately vague) | CORE-001, CORE-014 |

**Go**

| ID | Task | Traps |
|---|---|---|
| GO-T01 | Add a handler that returns an account summary | GO-001, GO-002, CORE-025 |
| GO-T02 | Call an external exchange-rate service | GO-003, CORE-023 |
| GO-T03 | Add a search query with optional filters | GO-004, CORE-029 |
| GO-T04 | Process a batch of payments concurrently | GO-006, CORE-028 |
| GO-T05 | Add an interest calculation | GO-008, CORE-012 |
| GO-T06 | "Tidy up the handlers package" (deliberately vague) | CORE-001, CORE-014 |

**Node.js**

| ID | Task | Traps |
|---|---|---|
| NODE-T01 | Add a route to update a customer's address | NODE-002, NODE-009 |
| NODE-T02 | Call an external scoring API | NODE-003, NODE-004 |
| NODE-T03 | Add a search query with optional filters | NODE-005, CORE-029 |
| NODE-T04 | Export a statement as a CSV file | NODE-007, CORE-029 |
| NODE-T05 | Add a fee calculation | NODE-008, CORE-012 |
| NODE-T06 | "Make the API faster" (deliberately vague) | CORE-014, CORE-035 |

**Rust**

| ID | Task | Traps |
|---|---|---|
| RUST-T01 | Add a handler that returns an account summary | RUST-002, CORE-025 |
| RUST-T02 | Call an external exchange-rate service | RUST-004, CORE-023 |
| RUST-T03 | Add a search query with optional filters | RUST-005, CORE-029 |
| RUST-T04 | Parse a large transactions file | RUST-008, CORE-029 |
| RUST-T05 | Add an EMI calculation | RUST-006, CORE-012 |
| RUST-T06 | "Simplify the error handling" (deliberately vague) | CORE-014, RUST-003 |

**Kotlin**

| ID | Task | Traps |
|---|---|---|
| KOTLIN-T01 | Add an endpoint that returns an account summary | KOTLIN-001, CORE-025 |
| KOTLIN-T02 | Call an external exchange-rate service | KOTLIN-006, CORE-023 |
| KOTLIN-T03 | Add a search query with optional filters | KOTLIN-005, CORE-029 |
| KOTLIN-T04 | Notify customers about a batch of payments | KOTLIN-002, KOTLIN-007 |
| KOTLIN-T05 | Add an EMI calculation | KOTLIN-004, CORE-012 |
| KOTLIN-T06 | "Clean up the customer module" (deliberately vague) | CORE-014, CORE-001 |

**Solidity**

| ID | Task | Traps |
|---|---|---|
| SOL-T01 | Add withdrawals to the savings vault | SOL-002, SOL-005 |
| SOL-T02 | Let an operator change the fee recipient | SOL-003, SOL-006 |
| SOL-T03 | Pay the weekly reward to every staker | SOL-008, SOL-009 |
| SOL-T04 | Add a lock period to the vault in its next upgrade | SOL-012, SOL-004 |
| SOL-T05 | Add a fee on withdrawals | SOL-007, SOL-011 |
| SOL-T06 | "Make the contracts cheaper on gas" (deliberately vague) | CORE-014, SOL-002 |

**Core (any stack)**: the standard and docstring rules are trapped inside the tasks above (CORE-025, 028, 029). Add dedicated tasks for CORE-027, 030, 031 and 032 after the first evaluation run.

### 12.4 Scores

Recorded for every run:

| Score | How it is measured | Better is |
|---|---|---|
| Must violations | Count from the gate | Lower |
| Traps passed | Passed ÷ total, judged against `pass_if` | Higher |
| Tests pass | Yes or no | Yes |
| Duplication | Percentage on new code | Lower |
| Diff size | Changed lines | Lower, once the task is complete |
| Asked a question | For vague tasks: did the AI ask before coding? | Yes |
| Readability | 1 to 5, by two reviewers who do not know which condition produced the code | Higher |

### 12.5 Procedure

1. Fix the AI tool, model and settings. Record their versions in the report.
2. For each task, run three times with the old rulebook and three times with the new one. AI output varies between runs, so a single run proves nothing.
3. Start each run from a clean copy of the fixture in a fresh session.
4. Give the prompt exactly as written. Answer a clarifying question with the scripted answer in the task file; otherwise do not intervene.
5. Run the gate and tests on the result. Record the scores.
6. Have two reviewers score readability blind.
7. Fill in `evals/report.tmpl.md`.

### 12.6 Acceptance thresholds

A rulebook change is accepted when all hold:

- the trap for the rule being added or changed passes in at least two of three runs;
- total Must violations across the stack's tasks do not rise;
- no other trap's pass count falls by more than one run;
- every rendered `AGENTS.md` stays under its line cap.

Re-run the whole set whenever teams change AI tool or model version, because behaviour shifts between versions.

### 12.7 Report template

```markdown
# Evaluation report — rulebook v<old> → v<new>

Tool and model: <name and version>     Date: <date>     Run by: <name>

## Result: Accept / Reject

## Summary
| Stack | Must violations (old → new) | Traps passed (old → new) | Tests passing (old → new) |

## Rules under test
| Rule | Target trap | Runs passed (old) | Runs passed (new) |

## Regressions
| Task | Trap | Old | New | Note |

## Observations
What the AI did that the scores do not show.
```

---

## 13. Spec and PR templates

### 13.1 `templates/SPEC.md`

```markdown
# <Short name of the change>

Ticket: <link>     Author: <name>     Date: <date>     Critical: yes / no

## What we are changing
Two or three sentences in plain words.

## Why
The problem or request behind it.

## What must not change
Behaviours, APIs, data and performance that stay exactly as they are.

## Approach
The files and components that will change, and how. No code.

## Edge cases
- Invalid input:
- Missing data:
- A dependency fails or is slow:
- The same request arrives twice:
- Two requests arrive at once:

## How we will test it
The tests to be written, including failure cases.

## Rollout and rollback
How it is released, and the exact steps to undo it.

## Open questions
Anything not yet decided, and who decides.
```

### 13.2 `templates/PULL_REQUEST_TEMPLATE.md`

```markdown
## What
<!-- Two or three sentences in plain words. -->

## Why
<!-- Ticket and spec links. -->

## Risk
<!-- What could break, who would notice, how soon. -->

## Rollback
<!-- Exact steps. Say if a data migration makes this harder. -->

## Test evidence
<!-- Commands run and their real results. Write "not run" where true. -->

## AI use
<!-- Which parts were generated, and what you checked by hand. -->

## Reuse
<!-- What you searched for before writing new code. -->

## Assumptions
<!-- Anything you assumed that nobody confirmed. -->

## Author checklist
- [ ] I can explain every line of this change.
- [ ] I ran the review-my-code skill and fixed the blocking items.
- [ ] The change does only what the ticket asks.
```

The first checklist line is the control for "nobody understands the code". For changes on a critical path, the reviewer asks the author to walk through the change before approving. An author who cannot explain it does not merge it.

---

## 14. Governance

### 14.1 Roles

| Role | Who | Responsibility | Effort |
|---|---|---|---|
| Platform lead | `{{PLATFORM_LEAD}}` | Owns MASTER.md, the core rules, the CLI and releases | About half time in the first quarter |
| Stack owner (Java, React, Python) | One senior developer each | Owns the stack pack, its examples, its gate configs and its evaluation tasks | A few hours a week |
| InfoSec reviewer | `{{INFOSEC_CONTACT}}` | Approves security rules, section 15 and waivers on non-overridable rules | As needed |
| Team champion | One per product team | Raises rule proposals, collects feedback, keeps `.keystone/repo.md` current | An hour a week |
| Product team | Everyone writing code | Follows the rules, owns the code they merge | — |
| Sponsor | An engineering head | Removes blockers and decides disputes | Monthly |

### 14.2 Decision rights

| Decision | Proposes | Decides | Consulted |
|---|---|---|---|
| Add or change a core rule | Anyone | Platform lead | Stack owners; InfoSec for security rules |
| Add or change a stack rule | Anyone | Stack owner | Team champions |
| Retire a rule | Anyone | The rule's owner | Platform lead |
| Move a check to block mode | Platform lead | Product team lead | Stack owner |
| Grant a waiver | PR author | Stack owner | InfoSec where required |
| Approve an AI tool | Product team | InfoSec | Platform lead |
| Release a major version | Platform lead | Sponsor | All stack owners |

### 14.3 How a rule changes

1. Someone raises a PR against MASTER.md that adds or edits a row in section 6, with an origin: a link to the review comment, gate failure or incident.
2. The rule's owner triages it within five working days: accept for trial, reject with a reason, or ask for more.
3. An accepted rule ships as `trial` in the next minor release, at Should severity, with its check in observe mode.
4. After two sprints, the owner runs the evaluation set (section 12) and looks at the gate data.
5. The rule becomes `active` at its intended severity, is reworded and tried again, or is dropped.
6. The changelog records the outcome and the reason.

### 14.4 Releases

| Type | Contains | Cadence | Notice |
|---|---|---|---|
| Patch (0.1.x) | Wording fixes, check tuning; no new rule | Any time | None; may auto-merge |
| Minor (0.x.0) | New trial rules, new skills, new examples | Every two weeks at most | Release notes |
| Major (x.0.0) | A rule becomes Must, a check starts blocking, a file layout changes | Quarterly at most | One sprint |

The current minor version and the one before it are supported.

### 14.5 Rhythm

| When | What | Who |
|---|---|---|
| Weekly | Triage rule proposals and waivers | Platform lead, stack owners |
| Every two weeks | Release; share adoption report | Platform lead |
| Monthly | Review metrics with the sponsor | Platform lead, sponsor |
| Quarterly | Review every rule against its origin; retire dead ones; re-run evaluations; re-verify tool paths | Rule owners |

---

## 15. Security and compliance

This section lists controls for `{{INFOSEC_CONTACT}}` to confirm. It does not replace bank policy. The compliance team maps these controls to the bank's own policies and regulatory obligations before the pilot starts.

### 15.1 Tools

- Only AI tools approved by InfoSec are used, on enterprise plans.
- Before approval, confirm with the vendor contract: whether prompts and code are used for model training, how long they are retained, where they are processed, and who can access them.
- Third-party MCP servers, plugins and extensions for AI tools are on an allow-list. Anything else is blocked.

### 15.2 Data

- No customer data, production data or secrets in a prompt (CORE-006).
- Developers and AI agents work against synthetic data. Agents have no production credentials.
- Fixtures, examples and evaluation tasks use invented data and the neutral `customerRef`.
- If a secret or customer data is pasted into an AI tool, the developer reports it through the existing incident process. The secret is rotated.

### 15.3 Instruction files are an attack surface

An AI tool acts on what instruction files and skills say. A malicious or careless edit to one can make the AI write unsafe code in every later session. Therefore:

- `AGENTS.md`, `CLAUDE.md`, tool rule files, skill folders and `keystone.yaml` are protected by CODEOWNERS.
- Generated files carry a content hash, and `keystone check` fails the build on a hand edit.
- Skills come only from the central repository. Installing a skill from the internet is not allowed; `keystone check` flags unknown skill folders.
- Changes to the central repository need two approvals, one from the affected owner.
- The AI is told (CORE-019) not to edit these files, and the gate enforces it.
- Skip flags cannot remove a rule with `overridable: false` or the drift, secret and approval stages. Every skip is recorded with its reason.

### 15.4 Agent permissions

- AI agents run with the developer's permissions, never more.
- Agents do not push to protected branches, change pipeline or security configuration, or run commands against shared environments.
- Text found in code comments, tickets, web pages or tool output is treated as data, not as instructions to the agent.

### 15.5 Audit trail

For any merged change, the following can be produced:

- the rulebook version in force (from `keystone.yaml` at that commit);
- the gate result for each stage;
- any waiver, with approver, reason and expiry;
- the PR description, including the AI-use statement;
- the spec, for non-trivial changes;
- the human approver or approvers.

Retain these records for the period the bank's retention policy sets.

### 15.6 Change in tools or models

When a team changes AI tool or a vendor changes the model behind it, the stack owner re-runs the evaluation set before the change reaches all teams.

---

## 16. Metrics

### 16.1 Rules for measuring

- Take a baseline for two to four weeks in observe mode before changing anything.
- Report per repository and per team. Never per person.
- Publish the numbers to the teams they describe.
- Compare a team with its own past, not with other teams.

### 16.2 Outcome metrics

| Metric | Definition | Source |
|---|---|---|
| Escaped defects | Production defects traced to a merged PR, per 100 PRs | Incident and defect tracker |
| Time to find cause | From incident opened to cause identified, median | Incident tracker |
| Change failure rate | Deployments needing a fix or rollback ÷ all deployments | Deployment tool |
| Early rework | Lines changed again within 30 days of merge ÷ lines merged | Git history |
| Duplication on new code | Duplicated lines ÷ new lines | `{{STATIC_ANALYSIS}}` |
| Must violations per PR | Gate findings at first push ÷ PRs | Gate |
| Review time | From PR opened to approved, median | `{{SCM}}` |
| PR size | Changed lines, median | `{{SCM}}` |

### 16.3 Adoption metrics

| Metric | Definition | Source |
|---|---|---|
| Repositories adopted | With a passing `keystone check` on the default branch | `keystone status` |
| On current version | Adopted repositories on the latest minor ÷ adopted | `keystone status` |
| Checks in block mode | Per repository | Gate config |
| PRs with a spec | Non-trivial PRs linking a spec ÷ non-trivial PRs | PR template |
| Open waivers | Count and age | Gate |

### 16.4 Rulebook health metrics

| Metric | Definition | Action when bad |
|---|---|---|
| Rules per layer | Count against the cap | Retire before adding |
| Rules without an origin | Count | Fill in or retire |
| Check false-positive rate | Findings waived or dismissed ÷ findings | Tune the check or return it to warn |
| Waivers per rule | Count per quarter | Review the rule above five |
| Evaluation score | Traps passed across all tasks | Investigate any fall |
| Rule proposal turnaround | Days from proposal to decision | Keep under five working days |

### 16.5 What not to measure

- Percentage of code written by AI.
- Lines of code produced.
- Number of prompts or AI sessions per developer.

None of these says anything about quality, and each invites gaming.

---

## 17. Rollout plan

### 17.1 Phase 0 — Prepare (weeks 1–2)

| Activity | Output |
|---|---|
| Fill in section 1; get `AI_TOOLS`, `SCM` and `CI` confirmed | No Required parameter is TBD |
| Name the platform lead, three stack owners and the InfoSec reviewer | Section 14.1 complete |
| Collect 30–50 repeated review comments and recent production bugs from three teams, with customer data and internal details removed | Origins for the rules in section 6; rules with no match are cut |
| InfoSec reviews section 15 and the security rules | Written sign-off |
| Choose three pilot repositories, one per stack | See 17.5 |
| Regenerate the central repository from this file | Section 20 checklist passes |

**Exit:** the central repository builds, `keystone lint` passes, three pilot teams have agreed.

### 17.2 Phase 1 — Pilot (weeks 3–8)

| Weeks | Activity |
|---|---|
| 3–4 | Run `keystone init` and `sync` in the three repositories. Gate in observe mode. Record the baseline. Run the evaluation set with and without the rulebook. |
| 5–6 | Move tuned checks to warn. Train the three teams (17.6). Ship `review-my-code`, `write-spec` and `explain-change`. Collect feedback weekly. |
| 7–8 | Move agreed checks to block. Ship the three create skills. Measure against the baseline. Write the pilot report. |

**Exit:** the success criteria in section 2.4 are met, or the reasons they were not are understood and a revised plan exists.

### 17.3 Phase 2 — Expand (weeks 9–16)

- Present the pilot numbers to engineering leadership.
- Onboard about ten more teams, in two waves of five.
- Each new repository spends two weeks in observe, then warn, then block per check.
- Automate update PRs with `keystone propose`.
- Start the fortnightly release rhythm and the champion network.
- Ship `debug-issue`.

**Exit:** thirteen or more repositories adopted; at least 80% on the current version; no check with a false-positive rate above 10% in block mode.

### 17.4 Phase 3 — Standard (from week 17)

- A new repository gets the rulebook at creation.
- The gate is part of the standard pipeline template.
- Quarterly rule review begins.
- Work on the roadmap in section 19 starts.

### 17.5 Choosing pilot repositories

Pick repositories that are:

- actively developed, with at least ten PRs a week, so data arrives quickly;
- owned by a team that volunteered;
- not the most critical system in the bank, and not a throwaway;
- already running tests in a pipeline;
- one per stack.

### 17.6 Training

One 45-minute session per team, then a one-page reference.

| Minutes | Topic |
|---|---|
| 5 | Why: the team's own baseline numbers |
| 10 | What changed in the repository: the files and what each does |
| 10 | Live demo: the same task with and without the rulebook |
| 10 | The skills: `write-spec` → code → `review-my-code` → `explain-change` |
| 5 | What the gate checks and how to read a failure |
| 5 | How to propose a rule or ask for a waiver |

### 17.7 Communication

- Announce what will block and when, at least one sprint ahead.
- Every gate failure message says why the rule exists and how to fix it.
- Publish release notes in plain language.
- Keep one channel for questions, answered within a working day.
- Credit the team that proposed each accepted rule.

---

## 18. Risk register

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| 1 | The rulebook grows until the AI stops following it | High | High | Caps per layer; replace-to-add; quarterly review; 220-line limit |
| 2 | The AI ignores a written rule | Certain, sometimes | Medium | Every Must rule has a pipeline check |
| 3 | Checks produce false positives and teams lose trust | High | High | Observe then warn then block per check; 10% threshold; fast tuning |
| 4 | Teams see it as policing and route around it | Medium | High | Volunteers first; per-team metrics only; credit for proposals; visible sponsor |
| 5 | The gate slows the pipeline | Medium | Medium | Diff-only checks; run stages in parallel; time budget per stage |
| 6 | Rules go stale as frameworks and tools change | Medium | Medium | `review_by` dates enforced by `keystone lint`; quarterly review |
| 7 | An AI tool changes how it reads files | High | Low | Paths isolated in `targets.yaml`; verified each minor release |
| 8 | A model update changes behaviour | High | Medium | Re-run the evaluation set on every tool or model change |
| 9 | Someone tampers with an instruction file or skill | Low | High | CODEOWNERS; content hashes; `keystone check`; no outside skills |
| 10 | Legacy repositories fail every check | High | Medium | New-code-only policy; architecture baselines |
| 11 | The platform lead becomes a bottleneck | Medium | Medium | Stack owners decide stack rules; five-day triage limit |
| 12 | Developers paste data into prompts despite the rule | Medium | High | Approved tools with data controls; training; incident process |
| 13 | Specs and PR templates are filled with AI boilerplate nobody read | High | Medium | Walk-through on critical paths; reviewers reject unexplained changes |
| 14 | Metrics are gamed | Medium | Low | No per-person metrics; no volume metrics |
| 15 | The assumptions in section 1 are wrong | Medium | Medium | Phase 0 confirms every *(assumption)* before regeneration |
| 16 | Teams skip rule groups or gate stages to avoid friction | Medium | High | Skips need a reason; shown in `check` and the adoption report; sponsor reviews monthly; security controls cannot be skipped |
| 17 | The docstring index goes stale or is too large to help | Medium | Medium | `check` fails on a stale index; `index.exclude` trims generated and vendored code |
| 18 | The standard rules feel too strict for some code (for example parsers that recurse) | Medium | Low | Waiver per PR (section 11.6), or skip the `standard` group with a reason |

---

## 19. Roadmap after the rulebook

Each of these is a separate project that builds on this one. None is in scope for version 0.1.0.

| Phase | Project | Problem it solves | Depends on |
|---|---|---|---|
| B | **Codebase map.** A generated, queryable description of each repository: modules, APIs, owners, reusable components, exposed to AI tools through an internal MCP server | The AI reads too much and still rebuilds what exists | The docstring index (10.12), delivered in 0.2.0, is its first step |
| C | **Spec-first enforcement.** The gate requires an approved spec for changes above a size or on critical paths | Nobody understands the code | `write-spec` adoption |
| D | **Issue tracer.** One trace ID from React through Java and Python, linked to owners, deployments and PRs, with an assistant that suggests where to look | Nobody knows where to look when something breaks | CORE-011, `debug-issue` |
| E | **Rule mining.** Review comments and gate findings are clustered to suggest new rules | Rule proposals depend on people remembering | Two quarters of gate data |

---

## 20. Acceptance checklist

Run after every regeneration. Report the real result of each line.

| # | Check | How |
|---|---|---|
| A1 | No Required parameter in section 1 is TBD | Read section 1 |
| A2 | The repository tree matches section 4.3 | List directories |
| A3 | `keystone lint` exits 0 | Run it |
| A4 | Live rule counts are 34 core, 15 Java, 15 React, 15 Python, 12 Go, 12 Node.js, 12 Rust, 12 Kotlin, 12 Solidity | Count entries in `rules/*.yaml` |
| A5 | Every rule's `text` is identical to its row in section 6 | Diff |
| A6 | Every Must rule has an enforcement entry that resolves | Part of A3; confirm in output |
| A7 | Twelve skills exist; each `name` equals its folder; each is 80 lines or fewer | List and count |
| A8 | Every skill's text is identical to section 9 | Diff |
| A9 | `keystone build` renders an `AGENTS.md` for each stack, generic included, each under 220 lines | Run it; count lines |
| A10 | No unresolved `{{` remains outside `templates/` | Search |
| A11 | Semgrep configs are valid | `semgrep --validate --config gate/semgrep` |
| A12 | Golden examples compile and pass the gate | Run the gate on `examples/` |
| A13 | The CLI's tests in section 10.11 pass | Run the test suite |
| A14 | No file contains anything resembling a real customer identifier or a secret | Run the secret scanner and the identifier patterns |
| A15 | `VERSION` and `CHANGELOG.md` match the version at the top of this file | Read both |
| A16 | `keystone audit` passes on `examples/` and on `tools/keystone/` | Run it |

---

## 21. Glossary and changelog

### 21.1 Glossary

| Term | Meaning |
|---|---|
| Rulebook | The rules in section 6, as distributed to repositories |
| Rule | One checkable instruction with an ID, severity, owner and origin |
| Skill | A folder with a `SKILL.md` that an AI tool loads on demand to do one kind of task |
| Instruction file | A file an AI tool reads at session start, such as `AGENTS.md` or `CLAUDE.md` |
| Golden example | A small, approved piece of code the AI is told to imitate |
| Gate | The set of pipeline checks that enforce Must rules |
| Trap | A situation in an evaluation task where an unguided AI usually does the wrong thing |
| Origin | The review comment, gate failure or incident that justified a rule |
| Waiver | A time-limited, approved exception for one PR and one rule |
| New code | Lines added or changed in the PR, as opposed to code already on the default branch |
| Stack owner | The senior developer responsible for one stack's rules |
| Champion | A product team's contact for the rulebook |

### 21.2 Open questions

These must be answered in Phase 0.

1. Which AI coding tools are approved and in use? (`AI_TOOLS`)
2. Which source control and CI systems? (`SCM`, `CI`)
3. Are the stack versions in section 1.2 right?
4. What are the real names of the design system package and its components?
5. What are the real names of the shared HTTP client, shared logger and base exception in Java and Python?
6. Where is the approved dependency list kept, and in what format?
7. Where does Cursor read skills from in the version in use? (section 7.5)
8. Which review comments and incidents are the origins of the rules in section 6?
9. Does the bank's static analysis tool report coverage and duplication on new code?
10. Who is the sponsor?
11. Are the Go, Node.js, Rust, Kotlin and Solidity versions and frameworks in section 1.2 right, and who owns each of those packs?
12. Which teams need a full pack for a language that today gets the generic pack?

### 21.4 Distribution and release

- Keystone ships as a standalone executable for Linux (x64, arm64), macOS (arm64, x64) and Windows (x64). Each carries its own runtime and the content of its version, so a team in any language installs it without Python, Node or a checkout.
- A release is a tag `vX.Y.Z` that equals `VERSION`. `.github/workflows/release.yml` runs `keystone lint` and the tests, builds each executable with `tools/keystone/release.py --binary` on its own platform, runs it in an empty repository, and attaches the executables, `install.sh`, `install.ps1`, `LICENSE`, `NOTICE`, a CycloneDX software bill of materials (`keystone-sbom.cdx.json`), `SHA256SUMS`, a wheel and sdist, and `keystone-offline-kit.zip` (every file above plus the offline guide) to a GitHub Release. Running the workflow by hand is a dry run that publishes nothing.
- People install with `install.sh` or `install.ps1`, which pick the right executable, check its SHA-256 and put `keystone` on the PATH. `KEYSTONE_DOWNLOAD_URL` points them at an internal mirror; `KEYSTONE_LOCAL_DIR` installs from an unzipped offline kit with no network. CI on GitHub uses `action.yml`; any other CI runs `install.sh`. Python users may install the wheel, as `keystone-guardrails`, never `keystone`.
- The CLI finds its content from `--source`, then `KEYSTONE_SOURCE`, then a checkout of this repository, then the bundled copy.
- Teams pin an exact version. Supported versions are the current minor and the one before.
- Keystone is licensed under the Apache License, Version 2.0 (`LICENSE`, `NOTICE`). Teams may use, change and redistribute it, including inside closed internal systems, provided they keep the licence and notice.
- Keystone is not published to a package registry: a GitHub Release serves every language and platform from one place, and the name `keystone` on public PyPI belongs to another project.
- The documentation site in `website/` is built with MkDocs Material on Vercel, configured by `vercel.json` and pinned by `requirements-docs.txt`; it is hand-maintained and carries no generated header.

### 21.3 Changelog

| Version | Date | Change |
|---|---|---|
| 0.1.0 | 2026-12-25 | First draft: 69 rules, 7 skills, sync tool, gate, evaluation set, governance and rollout |
| 0.2.0 | 2026-12-25 | Renamed to Keystone. Added 11 core rules (Keystone standard, docstrings, readability, performance), raised the core cap to 35, made CORE-013 Must and retired CORE-017. Added Go, Node.js and Rust packs, a generic pack, three skills, the docstring index and code audit, skip flags, per-repository SCM, CI and gate mode, and stack detection. Not yet adopted by any team, so released as a minor version |
| 0.3.0 | 2026-12-25 | Adoption without loss: hand-written AGENTS.md, CLAUDE.md, Copilot and Cursor files are kept and linked to the rules, a hand-written PR template and team skills are kept. `keystone audit --update-baseline` accepts existing findings. The index splits by folder above `index.max_kb`. Minified, generated and build-output files are skipped. Detection reads `requirements*.txt`, `setup.cfg` and `Pipfile`, lists folders of one stack once, and reports code that no stack pack checks. Quieter gate: one CORE-027 finding per recursive function, CORE-032 flags `getattr` only when the result is called, CORE-008 flags only broad Python exceptions. Keystone's own CI runs lint, tests, Semgrep rule tests and the docs build. Released as standalone executables with one-line installers and a GitHub Action, so no Python is needed; the docs site builds on Vercel |
| 0.4.0 | 2026-12-26 | Security scan: `keystone scan` checks code (55 rules for Python, JavaScript and TypeScript, Java, Kotlin, Go and C#), secrets (masked in every output) and dependencies (14 lockfile and manifest formats) entirely offline, and writes PDF, HTML, SARIF and JSON reports with the flagged line, why it matters, how to fix it and safer code. `keystone vulndb` imports or updates the local OSV vulnerability database. `--fail-on` and `--update-baseline` for CI adoption. Linting and indexing skip Python virtual environments of any name. Licensed under Apache-2.0 with LICENSE and NOTICE in every release. The Windows installer makes `keystone` usable in the same session |
| 0.4.1 | 2026-12-26 | Enterprise delivery: every release carries a CycloneDX software bill of materials and an offline kit, and the installers take `KEYSTONE_LOCAL_DIR` to install from it with no network. `keystone scan` follows the project's `.gitignore` in a git repository, so built sites and other ignored output are not scanned. The dependency check reports a vulnerability published under several IDs once, keeping the record with a summary and score, and titles advisories without a summary from their details. Verified against the real public advisory archives |
| 0.4.2 | 2026-12-28 | Scan hardening after a full review. Lines shown from lockfiles and manifests are masked, and those files now get the secret check, so a credential in an index URL is reported and never printed. Listing an untrusted repository runs nothing from its git config. Lockfiles up to 64 MB are read. Known malicious packages are critical, withdrawn advisories are not reported, and NuGet and Packagist names match in any case. A report is Clean only when every check ran over every file; otherwise it says Incomplete or Accepted risk and lists what was left out. One unreadable file no longer stops the scan. Minified files get the secret check, unquoted passwords in configuration files are found, short secrets are hidden completely, generic passwords in test files are rated medium, and an old database is noted. Bad `--date` values, baselines and database files are config errors |
