# Tutorial: adopting Keystone in a Python service

<p class="lead">A complete walk-through on a small, synthetic service called <code>loan-quote-service</code>. Every output on this page is what Keystone 0.2.0 really prints.</p>

**You will:** initialise Keystone, fill in the two team files, sync, fix the audit findings, keep the index fresh, switch CI to GitHub Actions and record a skip with a reason.

**Time:** about 20 minutes.

## The starting repository

```text
loan-quote-service/
├── pyproject.toml
├── app/
│   └── services/
│       └── quotes.py
└── tests/
    └── test_quotes.py
```

```python title="app/services/quotes.py"
"""Builds loan quotes from the pricing table."""

from decimal import Decimal


def monthly_rate(annual_rate: Decimal) -> Decimal:
    """Return the monthly rate for an annual rate given as a fraction."""
    return annual_rate / 12


def quote(principal, months):
    # TODO tidy this up
    return principal / months
```

## Step 1: initialise

```console
$ keystone init --tools claude-code,copilot
Stacks: .: python
Created keystone.yaml, .keystone/repo.md. Fill them in, then run keystone sync.
```

`pyproject.toml` at the root made this a Python repository. Open `keystone.yaml` and replace the placeholders:

```yaml title="keystone.yaml" hl_lines="12-13 16-18"
keystone_version: '0.2'
stacks:
- python
tools:
- claude-code
- copilot
scm: github
ci: jenkins
gate_mode: observe
default_branch: main
repo:
  name: loan-quote-service
  owner_team: lending-platform
  criticality: medium
  critical_paths: []
commands:
  build: python -m build
  test: pytest -q
  lint: ruff check .
overrides:
  disabled_rules: []
options:
  copilot_legacy_instructions: false
  cursor_rule_file: false
```

Then replace the template text in `.keystone/repo.md` with real context (see the [quickstart](quickstart.md#3-write-keystonerepomd) for a filled-in example). Keep it under 60 lines.

## Step 2: sync

```console
$ keystone sync
58 written, 0 unchanged, 0 deleted.
```

58 files: `AGENTS.md` (121 lines), `CLAUDE.md`, five skills in each of `.keystone/skills/`, `.claude/skills/` and `.github/skills/`, four Python examples, 28 Semgrep files, five gate scripts, the allow-list, `Jenkinsfile.keystone`, the PR template and the index.

```console
$ keystone check
$ echo $?
0
```

## Step 3: see what the AI sees

`AGENTS.md` starts like this:

```markdown title="AGENTS.md (first lines)"
# Working in loan-quote-service

This file tells AI coding tools how to work in this repository. People follow the same rules.

## How to work

1. Read the task. If it is unclear, ask before writing code.
2. For anything larger than a small fix, write or update a spec in `docs/specs/` first. Use the `write-spec` skill.
3. Read `.keystone/index.md` first. It lists every module, class and public function with its docstring. Open a source file only to edit it or when the index is not enough.
4. Search for existing code before writing new code.
5. Make the smallest change that completes the task.
6. Run the commands below and report their real output.
7. Before raising a PR, run the `review-my-code` skill.

## Non-negotiable rules

The pipeline blocks a merge that breaks any of these.

- **[CORE-001]** Change only what the task needs. Do not refactor, rename or reformat unrelated code.
...
```

And the docstring index the AI reads first:

```markdown title=".keystone/index.md"
# Code index

Read this before opening source files. Each entry is a public unit with its docstring. Open a file only to edit it or when this index is not enough. Regenerate with `keystone index`.

## app/services/quotes.py

Builds loan quotes from the pricing table.

- `def monthly_rate(annual_rate: Decimal) -> Decimal` — Return the monthly rate for an annual rate given as a fraction.
- `def quote(principal, months)`
```

`tests/test_quotes.py` is not in the index: test files are left out unless `index.include_tests: true`.

## Step 4: run the audit

```console
$ keystone audit --all
[CORE-025] public unit has no docstring: def quote(principal, months)
  where: app/services/quotes.py:11
  why:   docstrings are the index people and AI read; other comments go stale and hide intent
  fix:   add a docstring that says what it does and why it exists
[CORE-025] comment outside a docstring: # TODO tidy this up
  where: app/services/quotes.py:12
  why:   docstrings are the index people and AI read; other comments go stale and hide intent
  fix:   move the explanation into the docstring, or delete the comment
2 finding(s).
$ echo $?
1
```

Fix both findings:

```python title="app/services/quotes.py" hl_lines="11-13"
"""Builds loan quotes from the pricing table."""

from decimal import Decimal


def monthly_rate(annual_rate: Decimal) -> Decimal:
    """Return the monthly rate for an annual rate given as a fraction."""
    return annual_rate / 12


def quote(principal: Decimal, months: int) -> Decimal:
    """Return the flat monthly instalment for a principal over a number of months."""
    return principal / months
```

```console
$ keystone audit --all
0 finding(s).
```

## Step 5: keep the index fresh

You changed a signature and a docstring, so the index is stale:

```console
$ keystone check
Stale index. Run keystone index.
$ keystone index
Wrote: .keystone/index.md
$ keystone check
$ echo $?
0
```

!!! tip
    Make `keystone index` part of your pre-commit routine. In CI, stage G1 (`keystone check`) catches a stale index.

## Step 6: switch CI to GitHub Actions

```console
$ sed -i 's/^ci: jenkins/ci: github-actions/' keystone.yaml
$ keystone sync
1 written, 57 unchanged, 1 deleted.
```

The sync wrote `.github/workflows/keystone-gate.yml` and deleted `Jenkinsfile.keystone`, because it carried a generated header. Now set the repository variable **`KEYSTONE_PIP_SPEC`** (Settings → Secrets and variables → Actions → Variables), for example to the release wheel URL. Details in the [CI cookbook](../guides/ci-cookbook.md#github-actions).

## Step 7: record a skip, with a reason

Suppose a legacy pricing parser recurses by design and you need time to rewrite it. Skip the `standard` rule group, visibly:

```yaml title="keystone.yaml (added)"
skip:
  reason: "Pricing parser recurses by design; rewrite planned"
  rule_groups: [standard]
```

```console
$ keystone sync
1 written, 57 unchanged, 0 deleted.
Skipped: rule_groups=standard (reason: Pricing parser recurses by design; rewrite planned)
$ keystone check
Skipped: rule_groups=standard (reason: Pricing parser recurses by design; rewrite planned)
```

`AGENTS.md` no longer lists CORE-013 or CORE-027 to CORE-033, and every `check` prints the skip on its last line. Read [Skip flags and gate modes](../guides/skips-and-modes.md) before you skip anything.

## Step 8: commit

```bash
git add -A
git commit -m "Adopt Keystone 0.2 in observe mode"
```

!!! success "What you have now"
    - [x] Every AI tool reads the same `AGENTS.md`
    - [x] Skills and examples available on demand
    - [x] A docstring index that stays fresh
    - [x] A gate in observe mode collecting your baseline
    - [x] A recorded, reasoned skip
