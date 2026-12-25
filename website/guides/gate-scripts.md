# Gate scripts G8–G11

<p class="lead">Five standalone Python scripts, copied by <code>keystone sync</code> into <code>.keystone/gate/scripts/</code>. They need Python 3.11+, <code>git</code> and (for two of them) PyYAML, and they print findings in the four-line format.</p>

All five share the same exit codes:

| Code | Meaning |
|---|---|
| 0 | Pass (warnings included) |
| 1 | Finding |
| 2 | Configuration error: printed to stderr as `<script>: configuration error: <detail>` |

`ai_review.py` never returns 1: it is advisory.

All accept `--repo <path>` (default: the current folder). Run them locally exactly as CI does:

```bash
python .keystone/gate/scripts/dependency_diff.py --base origin/main --allow-list .keystone/allow-list.yaml
```

## `dependency_diff.py` (G8, CORE-003)

Fails on every **new** third-party dependency that is not on the allow-list.

```bash
python .keystone/gate/scripts/dependency_diff.py --base <ref> --allow-list <file> [--repo <path>]
```

| Flag | Required | Meaning |
|---|---|---|
| `--base` | yes | git ref the PR is merged into |
| `--allow-list` | yes | YAML allow-list; relative paths resolve against `--repo` |

**How it works:** it lists every path changed since the merge base (`git diff <base>...HEAD`), plus uncommitted and untracked files; parses each manifest at HEAD and at the merge base; and reports every dependency name that is new and not approved. A brand-new manifest counts every dependency in it as new.

| Manifest | Ecosystem | Sections read |
|---|---|---|
| `package.json` | `npm` | `dependencies`, `devDependencies`, `peerDependencies`, `optionalDependencies` |
| `pom.xml` | `maven` | each `<dependency>` as `groupId:artifactId` |
| `pyproject.toml` | `pypi` | `[project] dependencies`, `optional-dependencies`, and `[tool.poetry.dependencies]` |
| `requirements*.txt` | `pypi` | one requirement per line |
| `go.mod` | `go` | `require` lines and blocks |
| `Cargo.toml` | `cargo` | `dependencies`, `dev-dependencies`, `build-dependencies` |

Python names are compared after PEP 503 normalisation (`-`, `_` and `.` are equivalent).

**The allow-list** (`.keystone/allow-list.yaml`, copied from the central `gate/allow-list.yaml`) maps each ecosystem to a list of approved names:

```yaml
npm: [react, react-dom, express, pino, vitest, typescript]
maven: [org.springframework.boot:spring-boot-starter-web, org.slf4j:slf4j-api]
pypi: [fastapi, pydantic, httpx, sqlalchemy, pytest]
go: [github.com/go-chi/chi/v5, github.com/jackc/pgx/v5]
cargo: [axum, tokio, serde, sqlx]
```

The allow-list is generated: to approve a library, raise the change against the central repository (decision: InfoSec and the platform lead). A missing or malformed allow-list is exit 2.

```text
[CORE-003] new pypi dependency 'leftpad' is not on the approved list
  where: pyproject.toml:9
  why:   every third-party dependency must be approved before it is added
  fix:   reuse an approved library, or request approval for 'leftpad' in .keystone/allow-list.yaml
dependency_diff: 1 new, 1 not approved.
```

## `vulnerability_scan.py` (G8, CORE-003)

Scans dependencies for known vulnerabilities.

```bash
python .keystone/gate/scripts/vulnerability_scan.py [--repo <path>]
```

1. If `osv-scanner` is on `PATH`, it runs `osv-scanner scan source -r .` (exit 128, "no packages found", counts as a pass).
2. Otherwise it detects ecosystems from manifests in the repository root and runs each native scanner:

| Ecosystem | Detected by | Scanner |
|---|---|---|
| pypi | `pyproject.toml`, `setup.py`, `requirements*.txt` | `pip-audit` (with `-r` per requirements file) |
| npm | `package.json` | `npm audit --audit-level=high` |
| go | `go.mod` | `govulncheck ./...` |
| cargo | `Cargo.toml` | `cargo audit` (needs `cargo-audit`) |
| maven | `pom.xml` | none: install `osv-scanner` |

A detected ecosystem without a scanner is exit 2, so the stage never passes without scanning. No manifests: `vulnerability_scan: no dependency manifests found; nothing to scan.` and exit 0. Each scan has a 15-minute timeout.

## `contract_diff.py` (G9, CORE-021)

Reports breaking changes to OpenAPI and Swagger documents.

```bash
python .keystone/gate/scripts/contract_diff.py --base <ref> [--fail-on breaking|none] [--repo <path>]
```

| Flag | Default | Meaning |
|---|---|---|
| `--base` | required | git ref the PR is merged into |
| `--fail-on` | `breaking` | `none` reports but always exits 0 |

Every changed `.yaml`, `.yml` or `.json` file with a top-level `openapi` or `swagger` key is compared with its version at the merge base. Other YAML and JSON files are ignored. `$ref`s are followed.

| Breaking (exit 1) | Information only |
|---|---|
| a removed path or operation | additions |
| a removed response status | |
| a removed response property | |
| a request property that is newly required | |
| a changed property type | |
| a removed enum value | |

```text
contract_diff: 1 breaking, 2 other changes.
```

## `pr_hygiene.py` (G10, CORE-016 and CORE-024)

Checks the PR's size and that every PR template section is filled in.

```bash
python .keystone/gate/scripts/pr_hygiene.py --base <ref> [--warn-lines 400] [--block-lines 800] \
    [--require-template] [--body-file <file>] [--repo <path>]
```

| Flag | Default | Meaning |
|---|---|---|
| `--base` | required | git ref the PR is merged into |
| `--warn-lines` | 400 | Warn above this many changed lines |
| `--block-lines` | 800 | Fail above this many; must be ≥ `--warn-lines` |
| `--require-template` | off | Also check the PR description |
| `--body-file` | — | File holding the PR description |

**Size** is added plus deleted lines from `git diff --numstat <base>...HEAD`, not counting lockfiles (`package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`, `poetry.lock`, `Cargo.lock`, `go.sum`, `uv.lock`), binary files, or files with a Keystone generated header in their first 40 lines. Above the warning limit it warns and passes; above the block limit it fails.

**Template**: the PR body must have a non-empty section for each of **What, Why, Risk, Rollback, Test evidence, AI use, Reuse, Assumptions** (any heading level; HTML comments are ignored, so the template's hints do not count as text). The body is read from `--body-file`, else `KEYSTONE_PR_BODY`, else the GitHub API with `gh` (using `CHANGE_ID` or `GITHUB_REF` and `GITHUB_REPOSITORY` or the `origin` remote). No body found is exit 2.

```text
[CORE-024] PR template section 'Rollback' is empty
  where: PR description, section '## Rollback'
  why:   reviewers need every section to judge risk and rollback
  fix:   write the 'Rollback' section, or 'none' with a reason if it does not apply
```

## `ai_review.py` (G11, advisory)

Runs the `review-my-code` skill on the PR diff with your approved AI tool.

```bash
KEYSTONE_AI_REVIEW_CMD="<your approved AI CLI and flags>" \
python .keystone/gate/scripts/ai_review.py --skill review-my-code [--comment] [--base <ref>] [--repo <path>]
```

| Flag / variable | Default | Meaning |
|---|---|---|
| `--skill` | required | Skill folder under `.keystone/skills/` |
| `--comment` | off | Post the review as a PR comment with `gh pr comment` (needs `CHANGE_ID` or a `GITHUB_REF` of `refs/pull/<n>/…`) |
| `--base` | `$BASE_SHA`, else `origin/main` | Diff base (`git diff <base>...HEAD`) |
| `KEYSTONE_AI_REVIEW_CMD` | unset | The command to run. It reads the prompt on stdin and writes the review to stdout. Unset: `AI review not configured; skipping (advisory).` |

The prompt is the skill text followed by the diff (cut at 200,000 characters), and nothing else. The comment starts with `Automated review (advisory, not an approval):`. A failing or timed-out AI tool (15 minutes) is reported and skipped. Configuration problems (bad skill name, missing skill, missing tool) are exit 2; everything else is exit 0.
