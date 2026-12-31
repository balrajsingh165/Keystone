# Keystone specification, section 6: Rule catalogue

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

## 6. Rule catalogue

Rule text in these tables is canonical and `rules/*.yaml` carries the same text; `keystone lint` fails when a row and its YAML entry differ in severity, rule text or enforced-by, or when either side has a rule the other lacks. Thresholds refer to section 1.3. "Origin" is `TBD` for every rule in version 0.1.0 and MUST be filled from real review comments and incidents during Phase 0 (section 17); any rule still without an origin at the end of the pilot is retired.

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
