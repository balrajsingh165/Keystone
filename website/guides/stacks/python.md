# Python

<p class="lead">For Python services, FastAPI with Pydantic v2 by default. Detected from <code>pyproject.toml</code>, <code>requirements.txt</code> or <code>setup.py</code>. 15 rules on top of the 34 core rules.</p>

```yaml title="keystone.yaml"
stacks: [python]
commands:
  build: python -m build
  test: pytest -q
  lint: ruff check . && mypy app
```

## The Python rules

<!-- ks:rules pack=python -->

## How they are enforced

| Stage | Tool | Rules |
|---|---|---|
| G3 | Ruff (`gate/ruff/pyproject.fragment.toml`), mypy or pyright | PY-001, 004, 005, 007, 009, 010, 011, 013; CORE-013, 025 |
| G4 | Semgrep: `py-003-no-float-money`, `py-007-no-formatted-sql`, Python variants of the core rules | PY-003, 007; CORE-004, 010, 023 and others |
| G5 | import-linter (`lint-imports`) with the `app.api → app.services → app.repositories` contract | PY-006 |
| G6 | `commands.test`, coverage on new code | PY-012; CORE-007 |
| G8 | Dependency diff, `pip-audit` or `osv-scanner` | PY-008; CORE-003 |

The import-linter contract assumes every service uses the `app` root package.

## Golden examples

<!-- ks:examples stack=python -->

## Skill: `create-python-service`

Use when adding an endpoint, service function or background job. It builds the router, Pydantic models, service, repository and tests in the standard layers.

## Evaluation tasks

Ten tasks (PY-T01 to PY-T10) against `evals/fixtures/python-service`: address update, EMI calculation, an external scoring call, optional-filter search, a batch job that skips rows, CSV import, an added response field, retries, payment logging, and a vague "clean up the utils module".
