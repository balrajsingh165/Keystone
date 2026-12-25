# Linters per stack

<p class="lead">The central repository ships a starter configuration for each stack's linter. Unlike the Semgrep rules, these are <strong>not</strong> copied by <code>keystone sync</code>: each team adopts the one for its stack, so it fits the plugin versions the team already uses.</p>

!!! info "Starting points, tuned in observe mode"
    Each configuration will produce false positives until tuned. That is what observe mode is for. Every finding names its rule ID where the tool allows it.

| Stack | File in the central repo | Runs in | Rules |
|---|---|---|---|
| All | `gate/semgrep/*.yaml` (copied by sync) | G4 | see below |
| React | `gate/eslint/keystone.config.js` | G3, G5 | REACT-001, 002, 003, 005, 006, 007, 008, 013; CORE-008, 011, 013 |
| Node.js | `gate/eslint/keystone-node.config.js` | G3 | NODE-001, 003, 004, 006, 007, 011, 012; CORE-013, 025 |
| Node.js | `gate/eslint/dependency-cruiser.config.cjs` | G5 | NODE-009; CORE-027 |
| Python | `gate/ruff/pyproject.fragment.toml` (Ruff and import-linter) | G3, G5 | PY-001, 004, 005, 006, 007, 009–011, 013; CORE-013, 025, 031 |
| Go | `gate/golangci/.golangci.yml` | G3, G5 | GO-001, 002, 003, 004, 007, 010, 012; CORE-013, 025, 031 |
| Rust | `gate/clippy/Cargo.lints.toml`, `gate/clippy/clippy.toml` | G3, G5 | RUST-001, 002, 007, 009, 011; CORE-013, 025 |
| Java | `gate/archunit/ArchitectureRulesTest.java` | G5 | JAVA-001, 003, 004, 006, 015; CORE-031 |

## Semgrep (all stacks, G4)

`keystone sync` copies every file below into `.keystone/gate/semgrep/`, and the gate runs:

```bash
semgrep scan --config .keystone/gate/semgrep --baseline-commit "$BASE_SHA" --error --metrics=off
```

`--baseline-commit` reports only findings new since the PR base. Every message starts with the rule ID.

<!-- ks:semgrep -->

## ESLint for React

```js title="eslint.config.js"
import keystone from "./eslint/keystone.config.js";   // copy of gate/eslint/keystone.config.js

export default [...keystone];
```

It extends `typescript-eslint` strict and `jsx-a11y` recommended, and adds:

| Setting | Rule |
|---|---|
| `no-restricted-imports` `axios`, `no-restricted-globals` `fetch`, except under `src/shared/api/**` | REACT-003 |
| `@typescript-eslint/no-explicit-any`, `ban-ts-comment` (description of 10+ characters required) | REACT-001 |
| `no-console` | REACT-013, CORE-011 |
| `react/no-danger` | REACT-005 |
| `react-hooks/rules-of-hooks`, `react-hooks/exhaustive-deps` | REACT-006 |
| `react/forbid-elements` on `button`, `input`, `select`, `a` | REACT-002 |
| `max-lines` 150 (warn) | REACT-007 |
| `complexity` 10, `max-lines-per-function` 40, `max-depth` 3 | CORE-013 |
| `no-empty`, `no-floating-promises`, `prefer-const`, `no-var`, `no-warning-comments` | CORE-008 and related |

Install: `typescript-eslint`, `eslint-plugin-react`, `eslint-plugin-react-hooks`, `eslint-plugin-jsx-a11y`.

## ESLint for Node.js

Extends `typescript-eslint` strict type-checked, for `src/**/*.ts`:

| Setting | Rule |
|---|---|
| `no-explicit-any`, `ban-ts-comment` | NODE-001 |
| `no-floating-promises`, `no-misused-promises` | NODE-003 |
| `axios` and `fetch` restricted | NODE-004 |
| `no-console` | NODE-006 |
| `n/no-sync` | NODE-007 |
| `n/no-process-env` (allowed in `src/config/**`) | NODE-011 |
| `import/no-default-export` | NODE-012 |
| `jsdoc/require-jsdoc` (public only) | CORE-025 |
| `complexity` 10, `max-depth` 3, `max-lines-per-function` 40 | CORE-013 |

Install: `typescript-eslint`, `eslint-plugin-n`, `eslint-plugin-import`, `eslint-plugin-jsdoc`.

## dependency-cruiser for Node.js (G5)

Copy `gate/eslint/dependency-cruiser.config.cjs` to **`.dependency-cruiser.cjs`** in the repository root; that is the path the Jenkins G5 stage uses (`npx depcruise src --config .dependency-cruiser.cjs`). Rules: routes never import repositories, services never import routes, repositories import nothing above them (NODE-009), and no circular imports (CORE-027).

## Ruff and import-linter for Python

Merge `gate/ruff/pyproject.fragment.toml` into your `pyproject.toml`:

```toml title="pyproject.toml (excerpt)"
[tool.ruff.lint]
select = ["E", "F", "I", "B", "S", "ANN", "C90", "BLE", "T20", "DTZ", "D", "ERA", "PLR0915", "PLR1702", "PLW0603"]

[tool.importlinter]
root_package = "app"

[[tool.importlinter.contracts]]
name = "PY-006 api -> services -> repositories"
type = "layers"
layers = ["app.api", "app.services", "app.repositories"]
```

| Selection | Rule |
|---|---|
| `ANN` | PY-001 |
| `E722`, `BLE` | PY-004 |
| `T20` | PY-005 |
| `S608` | PY-007 |
| `S113` | PY-009 |
| `S` | PY-010 |
| `C90` (max 10), `PLR0915` (40 statements), `PLR1702` (3 nested blocks) | PY-011, CORE-013 |
| `DTZ` | PY-013 |
| `D` | CORE-025 |
| `ERA` | commented-out code |
| `PLW0603` | CORE-031 |

Tests (`tests/**`, `**/*test*.py`) ignore `S101`, `ANN` and `D`. FastAPI's `Depends`, `Query`, `Path` and `Body` are allowed as default values. Make `commands.lint` run `ruff check .` (G3); the Jenkins G5 stage runs `lint-imports`.

## golangci-lint for Go

Copy `gate/golangci/.golangci.yml` to your module root. It enables `errcheck` (GO-001), `wrapcheck`, `contextcheck` and `noctx` (GO-002), `gosec` (GO-004), `forbidigo` banning `fmt.Print*`, `log.Print*` (GO-007) and `http.Get|Post|Head|PostForm` (GO-003), `revive` (exported docs, package comments, max nesting 3), `gocyclo` 10, `nestif` 3, `funlen` 40, `gochecknoglobals` (CORE-031), and `gofmt`/`goimports`. Make `commands.lint` run `golangci-lint run ./...`.

## Clippy for Rust

Merge `gate/clippy/Cargo.lints.toml` into `Cargo.toml` and copy `gate/clippy/clippy.toml` beside it:

```toml title="Cargo.toml (excerpt)"
[lints.rust]
unsafe_code = "forbid"
missing_docs = "deny"
warnings = "deny"

[lints.clippy]
unwrap_used = "deny"
expect_used = "deny"
panic = "deny"
print_stdout = "deny"
dbg_macro = "deny"
```

`clippy.toml` sets cognitive complexity 10, too-many-lines 40, excessive nesting 3, and allows `unwrap`, `expect`, `panic` and printing in tests. Make `commands.lint` run `cargo fmt --check && cargo clippy --all-targets -- -D warnings`.

## ArchUnit for Java

Copy `gate/archunit/ArchitectureRulesTest.java` to `src/test/java/<your base package>/architecture/` and set `@AnalyzeClasses(packages = …)` to your base package. It checks controller → service → repository layering (JAVA-001), no field `@Autowired` (JAVA-003), no entity classes used by controllers (JAVA-004), no `@Transactional` in controllers (JAVA-006), final fields in controllers, services and repositories (CORE-031) and controllers in a `<base>.<feature>.controller` package (JAVA-015, a Should rule: run it in warn mode). The Jenkins G5 stage runs `./mvnw -q -Dtest=ArchitectureRulesTest test`. Add `com.tngtech.archunit:archunit-junit5` as a test dependency; it is on the allow-list.

!!! note "A file you copy is yours"
    `keystone check` does not track linter configs you copy into your repository: they are not in any location the sync tool manages. When the central starter configuration changes in a release, merge the change by hand. A verbatim copy keeps the central file's generated header line; remove it once you adapt the file, so the content no longer claims to be generated.
