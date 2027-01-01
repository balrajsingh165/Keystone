# Keystone specification, section 11: Pipeline gate specification

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

## 11. Pipeline gate specification

### 11.1 Stages

Every PR runs these stages. Pattern rules, duplication, docstrings, contract and dependency-list checks apply to new and changed code only (section 11.4); lint, tests, architecture and the vulnerability check run on the whole repository. Stages G8 to G11 call the scripts in `gate/scripts/`.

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

Each repository's `gate_mode` and `gate_modes` decide the mode of each stage; `skip.gate_stages` removes a stage (section 10.13). The Jenkins pipeline and the GitHub Actions workflow both read these from `keystone.yaml`, and they read it, the gate scripts, the Semgrep rules and the allow-list from the PR's base commit, never from the PR itself. A PR that changes them gets a warning and is checked with the old settings until it merges, so a PR cannot change the settings, scripts, rules or baselines the gate uses. The pipeline file itself still arrives with the PR, so protect it with CODEOWNERS and make the gate a required check (section 11.8). Only the first PR that adds Keystone, when the base has no `keystone.yaml`, is checked with its own settings. CODEOWNERS must cover `keystone.yaml`, `.keystone/` and the CI workflow folder.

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

`keystone sync` copies the files for a repository's stacks to `.keystone/gate/linters/<tool>/` (for example `ruff/` for Python, `golangci/` for Go, `eslint/` for Node and React). They are generated files: point your linter at the copy or carry its settings into your own file, and change the rules through a rule proposal. Keystone does not touch the linter settings your team already has. Skip the copies with `linters` and a reason.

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

Every stage runs even when an earlier one fails, so one run shows everything there is to fix. In GitHub Actions every stage's result goes to the run summary; stages in warn or block mode that fail are also listed in one PR comment, which later runs update (`gate/scripts/gate_report.py`). The comment says what to do about each failed stage, names the stages that did not run and links to the run log. In Jenkins a failed observe stage stays green with the finding in the log, a failed warn stage marks the build unstable, and a failed block stage fails the build after the remaining stages have run.

Lint (G3), the architecture tests (G5) and the tests (G6) run on a fresh machine. The optional `commands.setup` is run before them to install what they need. The GitHub Actions gate was run end to end on real pull requests for release 0.6.1; the Jenkins pipeline is covered by the test suite only.

### 11.6 Waivers

A waiver lets one PR merge with one named failure.

- It names the rule ID, the reason, a ticket to fix the cause, and an expiry no more than `WAIVER_MAX_DAYS` days away.
- The stack owner approves it. A waiver on a rule with `overridable: false` also needs `{{INFOSEC_CONTACT}}`.
- Secrets (CORE-005) cannot be waived.
- Waivers are recorded in the PR and counted in the adoption report.
- A rule with many waivers is a rule or a check that needs changing. Review any rule with more than five waivers in a quarter.

### 11.7 AI reviewer

- Runs the `review-my-code` skill on the diff. In Jenkins it posts one comment; in GitHub Actions it writes to the run log, because the job that reads the change holds no token that can comment.
- It is advisory. It never approves and never blocks.
- It uses only an approved AI tool, and sees only the diff and the files it calls.
- Its comment starts by stating it is automated.

### 11.8 Protecting the gate

The gate is a control only when a PR cannot change it or go round it. Three things make that true, and the repository owner sets up the last two.

- **Job layout.** The GitHub Actions workflow has three jobs. `static` reads the change with trusted scripts and never runs it. `build` runs the lint and test commands, which execute code from the PR, with a read-only token and no secrets. `gate` checks out only the base commit, posts the report and fails when a blocking stage failed; it is the one job that can write to the PR, and it runs no code from the PR.
- **Trusted inputs.** Settings, scripts, Semgrep rules, the allow-list and the audit and scan baselines come from the base commit (`keystone --settings`). Inline `nosemgrep` comments are ignored. A PR that changes any of these files, a workflow or a scanner ignore file such as `.semgrepignore` gets a warning, and the ignore files are on the code-owner list below because Semgrep reads its ignore file from the change itself.
- **Required check.** Make the job named `gate` a required status check on the default branch. Without that, a failing gate does not stop a merge.
- **Code owners.** List `keystone.yaml`, `.keystone/`, `.github/workflows/`, `Jenkinsfile.keystone`, `.semgrepignore` and `.gitleaksignore` in CODEOWNERS and require code-owner review. The workflow file comes from the PR, so review is what stops a PR from editing the gate itself. Where the plan allows it, run the workflow as an organisation-level required workflow from a protected repository, so a PR cannot edit it at all.
- **Jenkins.** Load `Jenkinsfile.keystone` from the target branch or a protected library, not from the PR branch. The pipeline takes no build parameter that changes the gate mode.
- **Secrets stage.** G2 runs `keystone scan --checks secret --changed-since` on the changed files and on every commit in the PR, so a secret added and then removed is still found, and it always blocks. When `gitleaks` is installed on the runner it runs as well, with `.keystone/gate/gitleaks.toml` from the base commit when that file exists.
- **Dependency stage.** G8 checks new dependencies against the allow-list, then runs `keystone scan --checks dependency` against a local advisory database: the file named by `KEYSTONE_VULNDB`, or a fresh download of the public archives when it is not set.

