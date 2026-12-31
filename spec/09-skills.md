# Keystone specification, section 9: Skills

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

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
