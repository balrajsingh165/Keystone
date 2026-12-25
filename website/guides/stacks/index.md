# Stacks

<p class="lead">Keystone has a full pack for six stacks and a generic pack for everything else. Each stack guide shows its rules, golden examples, skill and gate tooling in one place.</p>

<div class="grid cards" markdown>

-   :fontawesome-brands-java:{ .lg .middle } __[Java](java.md)__

    ---

    Spring Boot 3, Java 17. Layering, `BigDecimal`, constructor injection, ArchUnit.

-   :fontawesome-brands-react:{ .lg .middle } __[React](react.md)__

    ---

    React 18 with TypeScript. Design system, shared API layer, four data states, a11y.

-   :fontawesome-brands-python:{ .lg .middle } __[Python](python.md)__

    ---

    FastAPI and Pydantic v2 on Python 3.11. Type hints, `Decimal`, layering via import-linter.

-   :fontawesome-brands-golang:{ .lg .middle } __[Go](go.md)__

    ---

    `net/http` with `chi` on Go 1.24. Wrapped errors, contexts, bounded goroutines.

-   :fontawesome-brands-node-js:{ .lg .middle } __[Node.js](node.md)__

    ---

    Express 5 on Node 22 with TypeScript. Schemas at the boundary, no floating promises.

-   :fontawesome-brands-rust:{ .lg .middle } __[Rust](rust.md)__

    ---

    `axum` on `tokio`, 2024 edition. No `unwrap`, no `unsafe`, Clippy deny warnings.

-   :material-code-braces:{ .lg .middle } __[Generic](generic.md)__

    ---

    Any other language: the core rules and the language-neutral gate stages.

</div>

## Rule counts

<!-- ks:counts -->

A single-stack repository's `AGENTS.md` carries at most 49 rules (34 core plus at most 15 stack rules) and stays well under its 220-line cap.

## Framework assumptions

The stack packs assume the defaults in MASTER.md section 1.2. Each is marked *(assumption)* there, to be confirmed in Phase 0 of the rollout.

| Key | Value |
|---|---|
| Java | 17, Spring Boot 3, base package `com.<org slug>` |
| React | 18 with TypeScript; design system package `@<org slug>/design-system`; HTTP only in `src/shared/api` |
| Python | 3.11, FastAPI with Pydantic v2 |
| Go | 1.24, `net/http` with `chi` |
| Node.js | 22 LTS with TypeScript, Express 5 |
| Rust | stable, 2024 edition, `axum` on `tokio` |
| Tracing | OpenTelemetry, W3C `traceparent` header |
