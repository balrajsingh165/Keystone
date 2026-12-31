# Keystone specification, section 21: Glossary and changelog

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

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
- The executables are not code-signed yet. The release workflow signs and notarises the macOS executables and signs the Windows executable as soon as the signing certificates are stored as repository secrets; until then users verify downloads with `SHA256SUMS` and `gh attestation verify`, open the macOS executable once with right-click **Open** (or `xattr -d com.apple.quarantine`), and pass Windows SmartScreen with **More info**, then **Run anyway**, after checking the checksum. `SECURITY.md` and the install page say so.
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
| 0.5.0 | 2026-12-31 | Kotlin and Solidity packs (12 rules each, examples, skills, evaluation tasks and fixtures, Semgrep, detekt, Slither and solhint settings). Data-flow checks follow user input from requests, route parameters and command-line arguments through assignments, string building and same-file function calls to SQL, shell, code evaluation, file paths, outbound URLs, templates, HTML and redirects in Python, JavaScript and TypeScript, Java, Kotlin, Go and C#. Solidity scan rules and more Kotlin rules; code findings in test files are rated one level lower; PDF reports draw any script. Team rules: `keystone rule add|edit|disable|list` with org, team and repository layers that can only add or tighten rules, and an `ai: gate-only` flag that keeps purely tool-checked rules out of AI instructions. `keystone uninstall` takes Keystone out of a repository and puts the team's own files back; `keystone repos` lists the Keystone repositories on this machine. The gate reads its settings from the base branch, reports observe and warn differently and runs G5 and G7 in GitHub Actions; baselines never accept secrets. Releases carry signed build provenance and an SBOM with file hashes, and every action is pinned. MASTER.md is now a short handbook and the full specification lives in `spec/` |
| Unreleased | | Hardening after an independent review. `stacks_by_path` folders must stay inside the repository, and sync refuses to write outside it. A later rule layer can no longer rewrite an inherited Must rule. A scan is Clean only when nothing was left out: files removed by `--exclude`, lockfiles that could not be read, ecosystems missing from the advisory database and languages with no code rules now make it Incomplete, and every report lists how deeply each language was checked. Code rules now cover PHP, Ruby, C and C++, Rust, Swift, Scala, Dart, shell and PowerShell, with a general rule set for every other language, 51 new rules in all. The docstring index and audit also read PHP, Swift, Scala, Dart, C and C++, Ruby, R and Lua, and the index reads shell scripts. Tracked files inside dependency or build folders get the secret check. Secret rules stay fast on very long lines and mask private keys written on one line. The advisory database date changes only after a real import, package lookups use the index, and unrated advisories are rated high. Data flow is followed per function, through calls wrapped across lines, and a file whose flow cannot be followed is reported. `keystone scan --changed-since REF` scans only changed files, and `--settings DIR` makes audit and scan read settings and baselines from a trusted copy. The GitHub Actions gate is split into three jobs so the token that comments on a PR never meets code from the PR; G2 and G8 use `keystone scan`; `nosemgrep` comments are ignored; the Jenkins pipeline runs compound commands and takes no mode parameter. Sync saves a hand-edited generated file before restoring it and never deletes a file whose header does not match; uninstall keeps team files that were never committed. `keystone lint` fails when a rule table in `spec/06` and its YAML file disagree, and the gate workflow's shell steps are run in the test suite. `keystone init` lists every stack a folder's build files show, every project two levels down, ignores a requirements file with no Python source beside it and takes `scm` and `ci` from the repository. `keystone check` names every team skill that did not come from Keystone. `keystone scan --import-sarif FILE` adds another tool's findings to the report with the same masking, baseline and threshold. `keystone sync` copies the linter settings of the repository's stacks to `.keystone/gate/linters/`, so the team's own linter settings can extend them; skip with `linters`. The secret check knows 15 more credential formats and ways of writing a password, no longer reports documentation samples or code that only names a key header, and is held to a labelled test set. Five defects in the golden examples are fixed. Documentation corrected where it claimed more than the tool does |
