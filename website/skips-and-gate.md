# Skips and gate modes

Anything can be switched off, as long as you give a reason. Security controls are the exception.

## Skipping

For every run, in `keystone.yaml`:

```yaml
skip:
  reason: "Legacy module, migration planned for Q3"
  rule_groups: [standard]
  features: [examples]
  gate_stages: [G7]
```

For one run, on the command line (before or after the command, repeatable):

```bash
keystone sync --skip standard --skip G9 --reason "Spike branch, not for merge"
```

!!! warning
    A one-run skip makes `sync` and `check` disagree: `check` without the same `--skip` reports `Stale: AGENTS.md`. Put lasting skips in `keystone.yaml`.

| Kind | Names | Turns off |
|---|---|---|
| Rule group | `standard` | The Keystone standard rules (small functions, nesting, no recursion, bounded loops, ...) |
| | `docstrings` | The docstring rules and `keystone audit` |
| | `readability` | The naming rule |
| | `performance` | The no-repeated-work rule |
| Feature | `index` | `.keystone/index.md` and its freshness check |
| | `examples`, `skills`, `pr_template` | Those files |
| | `semgrep` | `.keystone/gate/semgrep/` (G4 has nothing to run) |
| | `pipeline` | The gate pipeline, gate scripts and allow-list |
| | `linters` | The linter settings in `.keystone/gate/linters/` |
| Gate stage | `G3`–`G11`, `G13` | That stage |

The `base` group cannot be skipped. Every skip without a reason fails with `Config error: skip/reason: every skip needs a reason`. Active skips are printed on the last line of every `sync` and `check`.

## Never skippable

G1 (drift), G2 (secrets), G12 (human approval), and every rule marked locked:

<!-- ks:locked -->

## Gate stages

| Stage | Checks | Stage | Checks |
|---|---|---|---|
| G1 | `keystone check` (drift) | G8 | New dependencies, vulnerabilities |
| G2 | Secrets (`keystone scan`, and gitleaks when installed) | G9 | API contract changes |
| G3 | `commands.lint` | G10 | PR hygiene (size, description) |
| G4 | Semgrep pattern rules | G11 | AI reviewer (advisory, never blocks) |
| G5 | Architecture tests | G12 | Human approval in your SCM |
| G6 | `commands.test`, coverage | G13 | `keystone audit` (docstrings, comments) |
| G7 | Duplication | | |

The pattern, duplication, docstring, contract and dependency-list checks apply to new and changed code only; lint, tests, architecture and the vulnerability check run on the whole repository.

Every stage runs even when an earlier one fails, so one run shows everything there is to fix. Stages in warn or block mode that fail are listed in one PR comment with what to do about each, the stages that did not run, and a link to the run log.

Lint (G3), the architecture tests (G5) and the tests (G6) run on a fresh machine. Put whatever they need in `commands.setup`, for example `python -m pip install -r requirements.txt ruff pytest import-linter` or `npm ci`; the gate runs it first. `keystone sync` writes `.keystone/ruff.toml` so that `ruff check .` leaves Keystone's own files alone; with another linter, leave the `.keystone` folder out in its settings.

Updating `.keystone/index.md` in a PR is expected and is not reported as a change to the gate's settings. Two PRs that both change code both change the index. Its header carries no content hash and `.keystone/.gitattributes` sets `merge=union` on it, so git on a developer's machine keeps both sides' entries instead of stopping on a conflict, and G1 accepts an index that holds the right entries in any order; the next `keystone index` sorts it. Where both branches changed the same entry, G1 reports a stale index and `keystone index` fixes it.

GitHub's own merge does not apply `merge=union`. When two PRs add an index entry at the same place, the second one shows a conflict on GitHub after the first is merged. Merging the base branch locally resolves it with no manual step; push the result. A branch that was open when the repository moved to 0.6.1 conflicts once on the index's old first line: run `keystone sync` and commit. To remove index conflicts altogether, keep the index out of git with [`index.committed: false`](configuration.md#an-index-that-is-not-committed).

A PR that upgrades Keystone changes the version in the workflow file's first line. The gate then runs the version the PR moves to, and says so in a warning, because the older version would report every regenerated file as stale.

## Gate modes

| Mode | Effect |
|---|---|
| `observe` | Nothing blocks; results go to the platform team. Default for new repositories |
| `warn` | Results are shown; nothing blocks except secrets |
| `block` | Must-rule failures block the merge |
| `off` | Every skippable stage is off; G1 still warns and G2 still blocks |

Move each check on its own, from observe to warn to block, once its false positives are low:

```yaml
gate_mode: warn
gate_modes: {G4: block, G13: block}
```

Only `G3`–`G11` and `G13` can appear in `gate_modes`.

## Waivers

To merge one PR with one failing rule, request a waiver in the PR: rule ID, reason, ticket, and an expiry at most 30 days away, approved by the stack owner. Secrets can never be waived.
