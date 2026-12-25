# CI cookbook

<p class="lead">Complete, working setups for the two generated pipelines. Both read <code>keystone.yaml</code> at run time, so modes and skips change without regenerating anything.</p>

!!! warning "Never edit the generated pipeline"
    `Jenkinsfile.keystone` and `.github/workflows/keystone-gate.yml` carry a generated header. A hand edit fails G1. Configure them through `keystone.yaml`, job settings, variables and the build agent instead.

## Jenkins { #jenkins }

Set `ci: jenkins` (the organisation default) and run `keystone sync`. You get `Jenkinsfile.keystone`, the gate scripts and the allow-list.

### 1. The agent image

Every tool must be on `PATH` of the agent that runs the job.

| Needed for | Tools |
|---|---|
| Always | `git`, `python` (3.11+) with `pyyaml`, `keystone` (from `keystone-guardrails`), `gitleaks`, `semgrep` |
| G3, G6 | whatever `commands.lint` and `commands.test` call |
| G5 Java | `./mvnw` in the repository root (runs `-Dtest=ArchitectureRulesTest test`) |
| G5 Python | `lint-imports` (import-linter) |
| G5 Node.js | `npx` and dependency-cruiser; config at `.dependency-cruiser.cjs` in the repository root |
| G5 Go | `golangci-lint` |
| G5 Rust | `cargo` with Clippy |
| G6, G7 | `sonar-scanner` |
| G8 | `osv-scanner`, or per ecosystem: `pip-audit`, `npm`, `govulncheck`, `cargo-audit` |
| G10, G11 | `gh`, authenticated, for the PR body and comments (GitHub only) |
| G11 | the AI tool named in `KEYSTONE_AI_REVIEW_CMD` |

```dockerfile title="Example agent image (sketch)"
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git curl ca-certificates \
 && rm -rf /var/lib/apt/lists/*
ARG KEYSTONE_PIP_SPEC
RUN pip install --no-cache-dir "${KEYSTONE_PIP_SPEC}" semgrep pyyaml
# add gitleaks, sonar-scanner, gh, osv-scanner and your stack toolchains here
```

### 2. Jenkins plugins

| Plugin | Why |
|---|---|
| **Pipeline Utility Steps** | `readYaml` reads `keystone.yaml` |
| **SonarQube Scanner** | `withSonarQubeEnv('sonarqube')` and `waitForQualityGate()` in G6 and G7 |
| Timestamper | the `timestamps()` pipeline option |
| A multibranch source with PR discovery (for example GitHub Branch Source) | every stage runs `when { changeRequest() }` and uses `CHANGE_ID` and `CHANGE_TARGET` |

Configure a SonarQube server named exactly **`sonarqube`** under *Manage Jenkins → System*, with a webhook back to Jenkins so `waitForQualityGate` returns.

### 3. The job

1. Create a **Multibranch Pipeline** job for the repository.
2. *Build Configuration → Mode: by Jenkinsfile*, **Script Path: `Jenkinsfile.keystone`**.
3. Enable pull-request discovery. The pipeline does nothing on branch builds: every stage has `when { changeRequest() }`.

### 4. Credentials and environment

| Variable | Where | Purpose |
|---|---|---|
| `GH_TOKEN` | credential bound in the job or agent | `gh` for G10 (PR body) and G11 (comment) |
| `KEYSTONE_AI_REVIEW_CMD` | agent or folder environment | G11's AI tool command; reads the prompt on stdin, writes the review to stdout. Unset: G11 prints `AI review not configured; skipping (advisory).` |
| `KEYSTONE_PR_BODY` | optional | PR description for G10 when `gh` cannot fetch it (non-GitHub SCMs) |
| `KEYSTONE_ALLOW_LIST` | optional | Path to a different allow-list; default `.keystone/allow-list.yaml` |
| `GATE_MODE_<stage>` | optional, e.g. `GATE_MODE_G4=block` | Overrides the mode of one stage; wins over everything |

### 5. How a stage decides its mode

```mermaid
flowchart LR
    A["env GATE_MODE_Gn"] -->|unset| B["gate_modes.Gn<br/>in keystone.yaml"]
    B -->|unset| C["build parameter<br/>GATE_MODE"]
    C -->|empty| D["gate_mode<br/>in keystone.yaml"]
    D -->|unset| E[observe]
```

Then: a stage in `skip.gate_stages`, or whose mode is `off`, is skipped with `[Gn] skipped (reason: …)`. G1 and G2 are never skipped; G1 in `off` runs as `warn`; G2 always runs as `block`; G11 always runs as `observe`. A non-blocking failure marks the stage UNSTABLE and leaves the build SUCCESS.

### 6. The stages

| Stage | Command |
|---|---|
| Prepare | reads `commands.lint`, `commands.test`, computes `BASE_SHA = git merge-base origin/<target> HEAD`, collects the stacks |
| G1 | `keystone check` |
| G2 | `gitleaks detect --no-banner --redact --log-opts "${BASE_SHA}..HEAD"` |
| G3 | `${CMD_LINT}` |
| G4 | `semgrep scan --config .keystone/gate/semgrep --baseline-commit "${BASE_SHA}" --error --metrics=off` |
| G5 | per stack: `./mvnw -q -Dtest=ArchitectureRulesTest test` (java), `lint-imports` (python), `npx depcruise src --config .dependency-cruiser.cjs` (node), `golangci-lint run --enable-only depguard,gochecknoglobals ./...` (go), `cargo clippy --all-targets -- -D warnings` (rust) |
| G6 | `${CMD_TEST}`, then `sonar-scanner -Dsonar.pullrequest.key=${CHANGE_ID}` |
| G7 | `waitForQualityGate()`, fails `[CORE-002/CORE-007] SonarQube quality gate: <status>` |
| G8 | `dependency_diff.py --base "${BASE_SHA}" --allow-list "${ALLOW_LIST}"`, then `vulnerability_scan.py` |
| G9 | `contract_diff.py --base "${BASE_SHA}" --fail-on breaking` |
| G10 | `pr_hygiene.py --base "${BASE_SHA}" --warn-lines 400 --block-lines 800 --require-template` |
| G11 | `ai_review.py --skill review-my-code --comment --base "${BASE_SHA}"` |
| G13 | `keystone audit --base "${BASE_SHA}"` |

The whole run has a 45-minute timeout.

## GitHub Actions { #github-actions }

Set `ci: github-actions` and run `keystone sync`. You get `.github/workflows/keystone-gate.yml`, the gate scripts and the allow-list.

### 1. Set `KEYSTONE_PIP_SPEC`

The workflow installs the CLI from a repository or organisation **variable** (not a secret) and stops with exit 2 if it is unset:

```text
Set the KEYSTONE_PIP_SPEC variable to the released wheel URL or keystone-guardrails==<version>
```

=== "GitHub Release wheel"

    ```text
    https://github.com/balrajsingh165/Keystone/releases/download/v0.2.0/keystone_guardrails-0.2.0-py3-none-any.whl
    ```

=== "Internal index"

    ```text
    keystone-guardrails==0.2.0
    ```

    Also make pip find your index on the runner, for example with a `PIP_INDEX_URL` configured on self-hosted runners.

```bash title="With the GitHub CLI"
gh variable set KEYSTONE_PIP_SPEC --body "keystone-guardrails==0.2.0"            # one repository
gh variable set KEYSTONE_PIP_SPEC --org <org> --visibility all --body "..."      # whole organisation
```

### 2. What the workflow does

| Setting | Value |
|---|---|
| Trigger | `pull_request` |
| Permissions | `contents: read`, `pull-requests: write` |
| Runner | `ubuntu-latest`, 45-minute timeout, Python 3.12, full history (`fetch-depth: 0`) |
| Installs | `$KEYSTONE_PIP_SPEC`, `semgrep`, `pyyaml` |
| Env | `BASE_SHA` = PR base SHA, `GH_TOKEN` = the workflow token, `KEYSTONE_PR_BODY` = the PR body, `ALLOW_LIST`, `SCRIPTS` |

A small Python step reads `keystone.yaml` and computes each stage's mode: `gate_modes.<stage>`, else `gate_mode`, else `observe`; `off` when the stage is in `skip.gate_stages` or `gate_mode` is `"off"`. A stage whose mode is `block` fails the job on a finding; otherwise the step has `continue-on-error: true`. G1 runs as `warn` when `gate_mode` is `"off"`.

| Step | Runs |
|---|---|
| G1 Keystone drift | `keystone check` |
| G2 Secrets | `gitleaks/gitleaks-action@v2`, always blocking |
| G3 Lint and format | `commands.lint` |
| G4 Pattern rules | `semgrep scan --config .keystone/gate/semgrep --baseline-commit "$BASE_SHA" --error --metrics=off` |
| G6 Tests | `commands.test` |
| G8 Dependencies | `dependency_diff.py` then `vulnerability_scan.py` |
| G9 Contract | `contract_diff.py --fail-on breaking` |
| G10 PR hygiene | `pr_hygiene.py --warn-lines 400 --block-lines 800 --require-template` |
| G11 AI reviewer | `ai_review.py --skill review-my-code --comment`, `continue-on-error: true` |
| G13 Docstrings and comments | `keystone audit --base "$BASE_SHA"` |

!!! note "Things to know"
    - G5 (architecture) and G7 (duplication) are not part of the GitHub Actions workflow. Run your architecture tests inside `commands.test` (ArchUnit runs as a JUnit test) and keep SonarQube's own PR decoration for duplication.
    - The runner uses the toolchains preinstalled on `ubuntu-latest`. If `commands.lint` or `commands.test` need something else, make the command install it.
    - G8's vulnerability scan needs `osv-scanner` or a per-ecosystem scanner on the runner; without one it exits 2 (a configuration error), which shows as a failed but non-blocking step outside block mode.
    - G11 skips itself unless `KEYSTONE_AI_REVIEW_CMD` is in the environment, and the workflow does not set it.
    - `gitleaks-action` has its own requirements for organisation-owned repositories (a `GITLEAKS_LICENSE` secret); check its documentation.

### 3. Make it required

In branch protection, require the status check of the `gate` job in the `keystone-gate` workflow, and require CODEOWNERS review (G12). Stages outside block mode never fail that job, so requiring it is safe from day one.

## GitLab CI and Azure DevOps

There is no generated pipeline for them yet (`ci` accepts `jenkins`, `github-actions` or `none`). Set `ci: none` and translate `gate/pipeline/outline.yaml` into your CI by hand, keeping its stage IDs and the never-skippable stages. The PR template and everything else still work: `scm` supports `gitlab` and `azure-repos`.
