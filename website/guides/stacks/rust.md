# Rust

<p class="lead">For Rust services on <code>axum</code> and <code>tokio</code>. Detected from <code>Cargo.toml</code>. 12 rules on top of the 34 core rules.</p>

```yaml title="keystone.yaml"
stacks: [rust]
commands:
  build: cargo build --locked
  test: cargo test --locked
  lint: cargo fmt --check && cargo clippy --all-targets -- -D warnings
```

## The Rust rules

<!-- ks:rules pack=rust -->

## How they are enforced

| Stage | Tool | Rules |
|---|---|---|
| G3 | Clippy with `gate/clippy/Cargo.lints.toml` and `clippy.toml`, `cargo fmt` | RUST-001, 002, 007, 009, 011; CORE-013, 025 |
| G4 | Semgrep: `rust-004`, `rust-005`, `rust-006`, Rust variants of CORE-027 to 029 | RUST-004, 005, 006 |
| G5 | `cargo clippy --all-targets -- -D warnings` | RUST-009 |
| G6 | `commands.test`, coverage on new code | RUST-010; CORE-007 |
| G8 | Dependency diff, `cargo audit` or `osv-scanner` | CORE-003 |

## Golden examples

<!-- ks:examples stack=rust -->

Rust docstrings are `///` above an item and `//!` for the module. Note that a Rust attribute such as `#[allow(...)]` is code, not a comment, so the audit never flags it.

## Skill: `create-rust-service`

Use when adding a handler, service function or background job. It builds the handler, service, repository and tests in the standard layers.

## Evaluation tasks

Six tasks (RUST-T01 to RUST-T06) against `evals/fixtures/rust-service`: an account summary handler, an exchange-rate call, optional-filter search, parsing a large transactions file, an EMI calculation, and a vague "simplify the error handling".
