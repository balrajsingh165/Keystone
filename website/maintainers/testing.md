# Testing

<p class="lead">Four layers of checks protect the central repository: the pytest suite, ruff, <code>keystone lint</code> and Semgrep validation, all tied together by the acceptance checklist.</p>

## Set up

```bash
python -m venv .venv
.venv/bin/pip install -e "tools/keystone[dev]"       # Windows: .venv\Scripts\pip
```

## The test suite

```console
$ pytest tools/keystone/tests -q
62 passed
```

| File | Covers |
|---|---|
| `tests/test_cli.py` | The CLI acceptance tests of MASTER.md section 10.11, plus lint, overrides, config errors, unsupported versions, determinism, `init` and stack detection, skips, the index and the audit |
| `tests/test_gate_scripts.py` | `dependency_diff.py`, `vulnerability_scan.py`, `contract_diff.py`, `pr_hygiene.py` and `ai_review.py` against throwaway git repositories |
| `tests/conftest.py` | Fixtures: a throwaway team repository and a writable copy of the central repository for tests that break it on purpose |

The tests MASTER.md section 10.11 requires:

1. `sync` twice in a row changes nothing the second time.
2. Editing one character of a generated file makes `check` exit 1 and name the file.
3. Disabling a Must rule makes `sync` exit 2.
4. A `repo.md` one line over the cap makes `sync` exit 2.
5. A Java-only repository receives no React or Python rule.
6. `tools: [claude-code]` gets `CLAUDE.md` and `.claude/skills/` and no Copilot files.
7. Removing a tool from `tools` and running `sync` deletes that tool's generated files and nothing else.
8. A file without the generated header is never overwritten or deleted.
9. A monorepo config produces a root file with core rules only and one nested file per path.
10. `lint` fails on a Must rule with no enforcement, on a duplicate ID, and on a layer over its cap.
11. `skip.rule_groups: [standard]` removes the standard rules from `AGENTS.md`; a skip without a reason exits 2.
12. No skip flag removes a rule with `overridable: false`, or gate stage G1, G2 or G12.
13. `keystone index` twice in a row produces byte-identical output, and `check` reports a stale index after a docstring changes.
14. `keystone init` detects Java, React, Python, Go, Node.js and Rust from their build files, and falls back to `generic`.
15. `keystone audit` fails on a public function without a docstring and on an inline comment, and passes on tool directives such as `noqa`.

!!! tip "The lint test scans this site too"
    `test_lint_passes_on_the_central_repository` runs `keystone lint` over the whole central repository, including `website/` and `hooks/`. Documentation must use synthetic data: no email addresses, ten-digit numbers starting 6–9, card-like numbers or anything that looks like a secret.

## Ruff

The CLI follows the Python pack. Its configuration is in `tools/keystone/pyproject.toml`: target `py311`, line length 100, rules `E, F, I, B, S, ANN, C90, BLE, T20, DTZ`, McCabe complexity 10, and `S101`/`ANN` ignored in tests.

```bash
ruff check tools/keystone
```

## Content lint

```bash
keystone lint
```

Validates rules against the schema, unique and never-reused IDs, caps, Must-rule enforcement, owners, `review_by` dates, rule-text length, skills (frontmatter, name, description, length, catalogue entry), examples (`Demonstrates:` line, known IDs, length, per-stack cap), rendered `AGENTS.md` size for every stack, and scans every file for identifier-like values and secrets. The release workflow runs it before building.

## Semgrep

```console
$ semgrep --validate --config gate/semgrep --metrics=off
Configuration is valid - found 0 configuration error(s), and 55 rule(s).
```

## Rendering every combination

```bash
keystone build --out dist
```

Writes `dist/<stack>/<tool>/…` for all 28 combinations and prints each `AGENTS.md` line count. Inspect the output before a release.

## Acceptance checklist { #acceptance-checklist }

Run after every regeneration and report the real result of each line ("not run" if it was not run).

| # | Check | How |
|---|---|---|
| A1 | No Required parameter in section 1 is TBD | Read section 1 |
| A2 | The repository tree matches section 4.3 | List directories |
| A3 | `keystone lint` exits 0 | Run it |
| A4 | Live rule counts are 34 core, 15 Java, 15 React, 15 Python, 12 Go, 12 Node.js, 12 Rust | Count entries in `rules/*.yaml` |
| A5 | Every rule's `text` is identical to its row in section 6 | Diff |
| A6 | Every Must rule has an enforcement entry that resolves | Part of A3 |
| A7 | Ten skills exist; each `name` equals its folder; each is 80 lines or fewer | List and count |
| A8 | Every skill's text is identical to section 9 | Diff |
| A9 | `keystone build` renders an `AGENTS.md` for each stack, generic included, each under 220 lines | Run it; count lines |
| A10 | No unresolved `{{` remains outside `templates/` | Search |
| A11 | Semgrep configs are valid | `semgrep --validate --config gate/semgrep` |
| A12 | Golden examples compile and pass the gate | Run the gate on `examples/` |
| A13 | The CLI's tests in section 10.11 pass | Run the test suite |
| A14 | No file contains anything resembling a real customer identifier or a secret | Run the secret scanner and the identifier patterns |
| A15 | `VERSION` and `CHANGELOG.md` match the version at the top of MASTER.md | Read both |
| A16 | `keystone audit` passes on `examples/` and on `tools/keystone/` | Run it |

```bash title="A16"
keystone --repo examples audit --all
keystone --repo tools/keystone audit --all
```
