# Keystone specification, section 10: Sync tool specification

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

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
keystone_version: "0.6"          # major.minor; patch releases apply automatically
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
  # setup: npm ci                 # optional: installs what lint and tests need in the gate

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

rules:                            # optional shared team rules files; see section 10.17
  org: ../platform-rules/org.yaml # merged first
  team: ../platform-rules/payments.yaml # merged second; .keystone/rules/team.yaml last

options:
  copilot_legacy_instructions: false
  cursor_rule_file: false

skip:                             # every entry is optional; see section 10.13
  reason: ""                      # required when anything below is set
  rule_groups: []                 # standard | docstrings | readability | performance
  features: []                    # index | examples | skills | pr_template | semgrep | pipeline | linters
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
| `keystone uninstall` | Team repository | Takes Keystone out of the repository and puts the team's own files back; lists the plan unless `--yes` is given; see 10.16 |
| `keystone repos` | Any machine | Lists the Keystone repositories on this machine with their path, version, stacks, gate mode and state; see 10.16 |
| `keystone rule` | Team repository | `add`, `edit`, `disable` or `list` the repository's rules: team rules in `.keystone/rules/team.yaml`, a central Should tightened to Must, or an overridable Should disabled with a reason; see 10.17 |

Every command accepts `--skip <name>` (repeatable) with the names in section 10.13.

### 10.5 Sync algorithm

1. Load and validate `keystone.yaml` against `schema/keystone-config.schema.json`. On failure, exit 2 with the field name.
2. Resolve the rulebook version: the newest release matching `keystone_version`.
3. Load `rules/core.yaml` and one pack per stack. Keep rules with `status: active` or `trial`.
4. Remove rules listed in `overrides.disabled_rules`. Refuse, with exit 2, if any listed rule is Must or `overridable: false`, or has no reason. Then remove rules in a skipped group, keeping every `overridable: false` rule. Refuse, with exit 2, a `skip` block without a reason. Leave out rules marked `ai: gate-only` (section 5.7). Merge the team rules layers (section 10.17), refusing with exit 2 any layer that weakens a rule; show tightened central rules as Must and active team rules under "Team rules".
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
- The docstring index is rebuilt from the repository's code, so its header reads `source: this repository's code · hash: none`. A content hash on the first line would change with every code change and make any two branches conflict there. `.keystone/.gitattributes` sets `merge=union` on the index and its parts, and `keystone check` accepts an index that holds the right entries under the right headings in any order.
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
| `.keystone/index.md` and its parts match the current source, unless `index` is skipped or `index.committed` is `false` | `Stale index. Run keystone index.` |
| With `index.committed: false`, git does not track the index | `Still in git: .keystone/index.md. …` with the `git rm --cached` command to run |
| Every skip has a reason | `Config error: skip/reason` |
| Each team rules file exists, is valid and weakens no earlier layer (10.17) | `Config error: <file>: <field>: <problem>` or `Config error: the <layer> rules file weakens <ID> from the <layer> layer: <why>.` |

`check` prints every active skip on its last line, for example `Skipped: rule_groups=standard; gate_stages=G9 (reason: …)`, so a skip is never silent.

The non-overridable check is deliberately simple: it flags any mention of the ID so that a person looks at it. The pipeline gate, not this check, is what actually enforces those rules.

Exit codes: `0` clean; `1` drift or violation; `2` configuration error; `3` internal error.

### 10.8 What `keystone lint` verifies

- Every rule matches `schema/rule.schema.json`.
- IDs are unique and none reuses a retired ID.
- Each layer is within its cap.
- Every Must rule has at least one `enforcement` entry, and each `ref` points to a file that exists, or the entry has `type: control` with a named owner.
- Every `owner` is a role defined in section 14.1.
- A rule marked `ai: gate-only` has an automated enforcement entry with a `ref` and is overridable (section 5.7).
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
16. `keystone uninstall --yes` after `sync` leaves only the team's own files, with a linked `CLAUDE.md` restored byte for byte; a generated file edited by hand is kept and named.
17. `keystone repos --find DIR` lists every Keystone repository under DIR, and a repository whose `keystone.yaml` is gone shows as missing.


### 10.12 Docstring index and code audit

`keystone index` gives the AI a map of the repository so it does not read the whole codebase.

- It walks the repository's source files, skipping `.git`, dependency folders, build output, generated code (a `DO NOT EDIT` banner in its first five lines), minified files (a `.min.` name or a line over 1,000 characters) and `index.exclude`. Test files are left out unless `index.include_tests: true`, because they are most of a large codebase and the AI rarely needs a map of them.
- For each file it records the module docstring, then every class, type and public function or method with its signature and the first paragraph of its docstring.
- Extraction per language: Python through its syntax tree; Java and Kotlin through Javadoc; TypeScript and JavaScript through JSDoc on exported declarations; Go through doc comments on exported identifiers; Rust through `///` and `//!`; C# through `///`; PHP and Scala through `/** */` blocks; Swift and Dart through `///`; C and C++ through `/** */`, `/*! */` or `///`, with function prototypes read from headers and types from every file; Ruby, R, Lua and shell through the comment lines directly above a declaration (`#`, `#'`, `---`). Other languages get a file list. Shell scripts are indexed but not audited.
- Output is `.keystone/index.md`, sorted by path, with the generated header. It is deterministic.
- Above `index.max_kb` (64 by default), `.keystone/index.md` becomes a table of folders and each folder gets its own part in `.keystone/index/<folder>.md`; a folder still over the limit is split by subfolder, up to four levels. The AI reads the table, then only the part it needs. Parts no longer produced are deleted.
- `keystone check` fails when the index is stale.
- `index.committed: false` keeps the index out of git, so it can never conflict between branches. `keystone sync` and `keystone index` still write it on each machine, `.keystone/.gitignore` replaces `.keystone/.gitattributes`, a missing or old index is a note instead of a failure, and the index step in `AGENTS.md` gains: "It is built on each machine: run `keystone index` when it is missing, and again after you pull." The default is `true`.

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
| `linters` | The linter settings copied to `.keystone/gate/linters/` |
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

A folder is given every stack its build files show, so a root with `go.mod` and a React `package.json` is `go` and `react`. One build file counts for one stack only: a Kotlin build is not also Java, a React project is not also Node, and a Hardhat or Truffle project's `package.json` does not make it Node. A `requirements*.txt` file counts only when the folder also holds Python source, because documentation tools and scripts use one in projects written in other languages.

When markers sit in more than one folder and the folders differ in stack, `init` proposes `stacks_by_path`; folders that all share one stack are listed once, at the root. A top-level folder with no build file of its own is looked into one level further, and each of its subfolders with a build file is listed.

`init` sets `scm` from the host of the `origin` remote and `ci` from what the repository already has (a `Jenkinsfile`, or workflows under `.github/workflows`), and falls back to the organisation defaults when it finds neither.

`init` and `audit` also name code that no stack pack checks, such as `.swift` or `.cs` files, with a count per file type. That code gets the generic rules and the index only.

For a single-project repository `init` fills `commands` from the project's own files (Maven or Gradle wrapper, `package.json` scripts and lockfile, or the stack's standard tools), adds `commands.setup` for Python and Node projects, and `.keystone/repo.md` lists the entry points, shared folders and generated folders it finds. Whatever it cannot work out stays a placeholder such as `<team>`. `keystone check` and `sync` print a `Placeholder:` warning for each `keystone.yaml` value still in angle brackets and each `repo.md` section that still holds template text; the warnings do not fail the check.

### 10.15 Security scan

`keystone scan` finds security problems in a repository and writes reports that say, for each one, where it is, why it matters and how to fix it. It runs entirely on the machine it is started on: no code, dependency list or finding is sent anywhere.

| Check | What it finds | Source |
|---|---|---|
| `code` | Injection (SQL, OS command, code), unsafe deserialisation, weak hashing and ciphers, disabled certificate checks, cross-site scripting sinks, open redirects, missing timeouts, outbound requests to built URLs. Python, JavaScript and TypeScript, Java, Kotlin, Go and C#. Solidity: `tx.origin` checks, `delegatecall`, unpinned compiler versions, unchecked low-level calls, `selfdestruct`, randomness from block values | Built-in rules, each with a CWE, an OWASP category, an explanation, a fix and a safer code example |
| `secret` | Cloud, code-hosting, package-registry, payment, mail, chat and model-service keys, tokens, private keys, JWTs, passwords in URLs, connection strings, request headers, XML settings, shell and container files, command lines and call arguments, and hard-coded credentials, in any text file including lockfiles and manifests; unquoted passwords and keys in `.env`, `.properties`, INI and YAML files | Built-in patterns with an entropy check; the value is masked in every report |
| `dependency` | Packages with a published vulnerability, from `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`, `requirements*.txt`, `Pipfile.lock`, `poetry.lock`, `uv.lock`, `go.mod`, `Cargo.lock`, `pom.xml`, `build.gradle(.kts)`, `Gemfile.lock`, `composer.lock` and `packages.lock.json` | The local vulnerability database, in OSV format; the fixed version and the upgrade command are given |

Rules:

1. `scan` reads files only. In a git repository it scans the files git tracks or would track, so anything the project ignores is skipped; settings in the repository's own git config that would run a program are turned off. It also skips build output, dependency folders, virtual environments, binary files, files over 1 MB (lockfiles and manifests up to 64 MB) and any path given with `--exclude`. Minified files get the secret check but not the code rules. The report folder is always excluded. Every file left out for its size, unreadable, or skipped by the code rules is listed in the report, and one unreadable file never stops the scan. Each source file is checked at one of four depths, set per language in `scan_languages.py` and shown in the report: code rules and data flow; code rules; the general code rules that work in any language; or secrets only. A language at either of the last two depths makes the result Incomplete.
2. The dependency check matches against a local database only (`~/.keystone/vulndb.sqlite`, or `KEYSTONE_VULNDB`, or `--db`). `keystone vulndb import <files>` loads OSV archives that were downloaded elsewhere, for machines without internet access. `keystone vulndb update` downloads the public per-ecosystem archives itself. When there is no database, the check is skipped and the report says so; a database older than 30 days is noted too.
3. Reports go to `--out` (default `keystone-report/`) in the formats given by `--format` (default `pdf,html,sarif`):
   - **PDF**: cover with the overall rating, executive summary with severity counts, a chart by check and the most affected files and weakness types, an index of findings with page numbers, one page section per finding with the code around the line, the flagged line highlighted, why it matters, how to fix and safer code, and an appendix on method and coverage.
   - **HTML**: the same content in one self-contained file, with filters by severity and check.
   - **SARIF 2.1.0**: for code-scanning dashboards and pull request annotations.
   - **JSON**: the full result, for custom reporting.
4. The exit code is 1 when a finding is at or above `--fail-on` (default `high`; `none` never fails), else 0.
5. `--update-baseline` accepts every current finding except secrets into `.keystone/scan-baseline.json`, by a fingerprint that survives line moves. Later scans report only new findings and give the accepted count. A secret is never accepted, even if a baseline file lists it: it must be removed and rotated (section 11.6). `--changed-since REF` scans only the files changed since a git ref and reads each later commit's changed files for secrets that a later commit removed; such a finding names its commit. The result is never Clean, because the rest of the repository was not read. `--settings DIR`, given before the command, reads the baseline from a trusted copy of `.keystone` instead of the repository.
   `--import-sarif FILE` (repeatable) adds the findings from a SARIF 2.1.0 file written by another tool. The rule ID becomes `<tool>/<rule>`; the severity comes from the result's `security-severity` score when it has one, otherwise from its level (error high, warning medium, note low); suppressed results and results that name no file inside the repository are left out; message text and code lines are masked like every other finding. A file that cannot be read in full is listed under the limits of the scan.
6. Secret values never appear in any report, console line or baseline, including lines shown from lockfiles and manifests: at most their first four characters and a quarter of the value, nothing for values under 8 characters, followed by `****`.
7. Severity: for code and secrets it is set by the rule; for dependencies it comes from the advisory's CVSS v3 base score (9.0 critical, 7.0 high, 4.0 medium, below that low), or its published rating when there is no score. A known malicious package (an `MAL-` advisory) is always critical, and withdrawn advisories are not reported. In a test file or a document a password-shaped value that holds a readable word or is short is taken as an example and not reported; one that looks issued by a system is reported, rated medium in a test file; known key formats keep their rating everywhere. A data-flow finding whose input is a command-line argument is rated low. A code finding in a test file is rated one level lower than the rule's severity, but never below low.
8. PDF reports show text in any script: characters outside Western European are drawn with a TrueType font found on the machine (the files in `KEYSTONE_PDF_FONT`, then common system fonts), embedding only the glyphs used. Right-to-left text is put in reading order and Arabic letters are joined; Indic conjuncts are not formed. Nothing is downloaded.
9. Data-flow checks (`KS-FLOW-*`) follow user input from requests, route parameters and command-line arguments through assignments, string building and same-file function calls to SQL, shell, code evaluation, file paths, outbound URLs, templates, HTML and redirects. Each finding names the line where the input entered. A flow a line rule already reports on the same line is not repeated, and flows stop at conversions such as `int()`. Flows are not followed across files. A value checked against a list or a pattern, looked up in a fixed table or checked to stay under a folder ends a flow. Solidity functions are read as a whole for records updated after value is sent and for call results that are never checked. The test suite holds the checks to four labelled sets of code; on the one set they were never tuned on they find 60% of the weaknesses and 78% of their reports are right, and that set's misses are listed in the test, not hidden.
10. The overall rating is set by the most severe finding. With no findings it is Clean only when all three checks ran over every file and the baseline hid nothing; otherwise it is Incomplete or Accepted risk, and the report says why.

### 10.16 Uninstall and the machine list

`keystone uninstall` works on the git repository that holds the current folder, or the one named by `--path DIR` (the same as `--repo`). It stops with exit 2 and changes nothing outside a git repository or where there is no `keystone.yaml`. Without `--yes` it only prints the plan.

| What | What uninstall does |
|---|---|
| A file whose generated header matches its content | Removes it, and any folder left empty |
| A generated file edited by hand since | Keeps it and names it |
| A team file that sync linked to the rules | Puts back the copy kept in `.keystone/backup/` when the file is otherwise unchanged; otherwise takes out only the link block |
| `keystone.yaml` and `.keystone/` | Removes them, including `repo.md` and any baselines |

Before sync first adds a link block to a team file, it copies the file to `.keystone/backup/<path>` and lists it with its SHA-256 in `.keystone/backup/manifest.json`. Commit that folder with the rest, so any clone can be rolled back.

`keystone init` and `keystone sync` record the repository in `repos.json` in the user's settings folder (`%APPDATA%\keystone` on Windows, `~/Library/Application Support/keystone` on macOS, `$XDG_CONFIG_HOME/keystone` or `~/.config/keystone` elsewhere, or `KEYSTONE_HOME`). The file never leaves the machine. A failure to write it is a warning, never an error. `keystone repos` lists each repository with its path, pinned version, stacks, gate mode, last sync and state, worked out offline with the logic of `keystone check`:

| State | Meaning |
|---|---|
| up to date | `keystone check` would pass |
| stale | Something is missing, out of date or not linked; run `keystone sync` |
| hand-edited | A generated file was edited by hand |
| missing | The folder or its `keystone.yaml` is gone |
| unreadable | `keystone.yaml` cannot be loaded |

`--json` prints the list as JSON, `--find DIR` adds every Keystone repository under DIR (to six levels, skipping dependency and build folders), and `--forget PATH` takes one off the list. `uninstall --yes` takes the repository off the list too.

### 10.17 Team rules and `keystone rule`

A team adds its own rules without changing the central packs. Rules come in up to three layers, merged in this order: the org file named by `rules.org` in `keystone.yaml`, the team file named by `rules.team`, and the repository's own `.keystone/rules/team.yaml`. Paths are relative to the repository or absolute, and a named file that is missing is a configuration error. Every file matches `schema/team-rules.schema.json`:

```yaml
rules:
  - id: TEAM-001                    # TEAM-NNN; numbered by keystone rule add across all layers
    severity: must                  # must | should
    text: Every new endpoint has a rate limit.
    why: Abuse protection after the March incident.
    applies_to: [python]            # optional; empty means every stack
    enforced_by: reviewer           # a tool name, or reviewer
    overridable: true               # false locks it against later layers
    status: active                  # active | disabled (disabled needs reason)
    since: 2027-01-04
tighten:                            # central Should rules this repository treats as Must
  - id: JAVA-009
    reason: Payments code must not use field injection.
```

A later layer may add rules, repeat an earlier rule unchanged, or make it Must. It may not make a Must a Should, change anything in a rule with `overridable: false` other than tightening it, or disable a rule that is Must or locked. Sync and check stop with exit 2 when a layer tries. Active team rules that apply to a folder's stacks render in its `AGENTS.md` under "Team rules", inside the same line cap. A team rule may be `ai: gate-only` only when `enforced_by` names a tool.

| Command | What it does |
|---|---|
| `keystone rule add --text T --why W [--severity must\|should] [--applies-to a,b] [--enforced-by X] [--ai include\|gate-only]` | Adds the next `TEAM-NNN` to `.keystone/rules/team.yaml`; Should by default |
| `keystone rule edit ID [fields]` | Changes a team rule, copying it into the repository file when it comes from an earlier layer. For a central rule only `--severity must` is accepted, which adds it to `tighten` |
| `keystone rule disable ID --reason R` | Disables a team rule, or adds an overridable central Should to `overrides.disabled_rules` in `keystone.yaml`. Refuses a central Must, and refuses any rule with `overridable: false`: `Config error: <ID> cannot be weakened: it has overridable: false.` |
| `keystone rule list [--json]` | Prints every rule that applies to the repository with its severity, status (active, trial, disabled, tightened), `ai` flag and source (central, org, team or repo) |

Each change is loaded and checked the way sync would before it is kept; a change that fails is undone and the command exits 2. Run `keystone sync` afterwards to render it.
