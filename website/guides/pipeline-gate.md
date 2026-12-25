# Pipeline gate

<p class="lead">Written rules guide; pipeline checks guarantee. The gate runs on every pull request, checks new and changed code only, and maps every finding to a rule ID.</p>

<div class="ks-pipeline">
<span class="ks-lock">G1</span><span class="ks-lock">G2</span><span>G3</span><span>G4</span><span>G5</span><span>G6</span><span>G7</span><span>G8</span><span>G9</span><span>G10</span><span>G11</span><span class="ks-lock">G12</span><span>G13</span>
</div>

## Stages

| # | Stage | Tool | Rules covered | Blocks in block mode | Skippable |
|---|---|---|---|---|---|
| G1 | Keystone drift | `keystone check` | CORE-019 | Yes | **Never** |
| G2 | Secrets | gitleaks | CORE-005 | Yes, in **every** mode | **Never** |
| G3 | Lint and format | `commands.lint`: ESLint, Ruff, Java static analysis, golangci-lint, Clippy | CORE-008, 011, 013, 030, 031, 033; REACT-001, 005, 006, 008, 013; PY-001, 004, 005, 009, 010; GO-001, 002, 007, 012; NODE-001, 003, 004, 006, 007; RUST-001, 002, 007, 009 | Must rules only | Yes |
| G4 | Pattern rules | Semgrep on `.keystone/gate/semgrep` | CORE-004, 009, 010, 012, 018, 023, 027, 028, 029, 032; JAVA-002, 007, 008, 010, 014; PY-003, 007; GO-003, 005, 008; NODE-005, 008; RUST-004, 005, 006 | Yes | Yes |
| G5 | Architecture | ArchUnit, import-linter, dependency-cruiser, golangci-lint, Clippy | JAVA-001, 003, 004, 006; REACT-002, 003; PY-006; NODE-009 | Yes | Yes |
| G6 | Tests and coverage | `commands.test`; SonarQube | CORE-007; JAVA-012; REACT-011; PY-012 | Yes | Yes |
| G7 | Duplication | SonarQube quality gate | CORE-002 | Yes | Yes |
| G8 | Dependencies | `dependency_diff.py` and `vulnerability_scan.py` | CORE-003; PY-008; REACT-015 | Yes | Yes |
| G9 | Contract | `contract_diff.py` | CORE-021 | Yes | Yes |
| G10 | PR hygiene | `pr_hygiene.py` | CORE-016, 024 | Size above 800 lines only | Yes |
| G11 | AI reviewer | `ai_review.py` with `review-my-code` | Should rules | **Never; advisory** | Yes |
| G12 | Human approval | CODEOWNERS in the SCM | All | Yes; two approvals on critical paths | **Never** |
| G13 | Docstrings and comments | `keystone audit --base $BASE_SHA` | CORE-025 | Yes | Yes |

Stages G8 to G11 call the scripts the sync tool copies into `.keystone/gate/scripts/`; see [Gate scripts](gate-scripts.md). The tool-neutral definition is `gate/pipeline/outline.yaml`.

## Which pipeline runs which stage

| Stage | Jenkins | GitHub Actions |
|---|---|---|
| G1 drift | :material-check: | :material-check: |
| G2 secrets | :material-check: `gitleaks detect --redact` | :material-check: `gitleaks/gitleaks-action@v2` |
| G3 lint | :material-check: | :material-check: |
| G4 Semgrep | :material-check: | :material-check: |
| G5 architecture | :material-check: per stack | :material-close: not in the workflow |
| G6 tests | :material-check: tests and SonarQube scan | :material-check: tests only |
| G7 duplication | :material-check: SonarQube quality gate | :material-close: not in the workflow |
| G8 dependencies | :material-check: | :material-check: |
| G9 contract | :material-check: | :material-check: |
| G10 PR hygiene | :material-check: | :material-check: |
| G11 AI reviewer | :material-check: advisory | :material-check: advisory, always runs |
| G12 approval | in the SCM | in the SCM |
| G13 audit | :material-check: | :material-check: |

Full setup for each: [CI cookbook](ci-cookbook.md).

## New code only

- Pattern and lint checks run against the diff from the PR's base commit (`semgrep --baseline-commit`, `keystone audit --base`).
- Coverage and duplication use SonarQube's "new code" measures.
- Architecture tests run on the whole module. For an existing module that fails on day one, freeze the current violations in a baseline file and fail only on new ones.
- A file that is merely moved or renamed is not new code.

## Modes { #modes }

```mermaid
stateDiagram-v2
    direction LR
    [*] --> observe: new repository
    observe --> warn: baseline recorded,<br/>false positives tuned
    warn --> block: false-positive rate under 10%,<br/>product team agrees
    block --> warn: check got noisy
```

| Mode | What the developer sees |
|---|---|
| **observe** | Nothing blocks; results go to the platform team |
| **warn** | Results are shown; nothing blocks except secrets |
| **block** | Must-rule failures block the merge |
| **"off"** | Skippable stages off; G1 warns; G2 blocks |

Set them in `keystone.yaml`:

```yaml
gate_mode: warn
gate_modes: {G4: block, G13: block}
skip:
  reason: "No SonarQube project yet; ticket PLAT-42"
  gate_stages: [G7]
```

How each pipeline applies a mode is described in [Skip flags and gate modes](skips-and-modes.md#how-the-generated-pipelines-apply-a-mode).

## Failure message format

Every blocking failure prints four things, so the developer or the AI can act without asking anyone:

```text
[JAVA-002] money must be BigDecimal, not double or float
  where: src/main/java/.../InterestCalculator.java:42
  why:   floating-point arithmetic loses paise
  fix:   declare the value as BigDecimal with an explicit scale and RoundingMode
```

| Line | Content |
|---|---|
| `[RULE-ID] problem` | The rule and what is wrong |
| `where:` | File and line, or the part of the PR |
| `why:` | Why the rule exists |
| `fix:` | What to do |

`keystone audit` and the gate scripts print exactly this format. Semgrep messages start with the rule ID; linter messages name it where the linter allows.

## Reading a failure

1. Find the rule ID in the first line, then read its card in the [rules catalogue](../reference/rules/index.md).
2. Apply the `fix:` line. Ask your AI tool to fix it: the format is designed to be pasted.
3. If the finding is a false positive, tell the platform team: in observe and warn mode that is exactly the data they need.
4. If you must merge with the failure, request a [waiver](skips-and-modes.md#waivers-one-pr-one-rule).

## G12: human approval

G12 lives in your SCM, not in the pipeline: branch protection with required CODEOWNERS review. Every PR needs a human approval; paths listed in `repo.critical_paths` need two. Both generated pipelines end by noting that G12 happens in the SCM.
