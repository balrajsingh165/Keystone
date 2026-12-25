# Adding a stack pack

<p class="lead">A team on a language without a pack gets the generic pack (core rules only). When a team needs more, a stack owner proposes a full pack. Everything starts in MASTER.md.</p>

## Checklist

- [ ] **MASTER.md section 1.2**: the stack's version and framework defaults, marked *(assumption)* until confirmed.
- [ ] **Section 6**: a new table of rules with a new ID prefix, at most 20 rules. Add the prefix to `schema/rule.schema.json` (`id` pattern) and to the ID patterns in `lint.py`.
- [ ] **Section 1.3 and 5**: the pack's cap (`MAX_STACK_RULES`).
- [ ] **`catalogue.yaml`**: add the stack to `stacks` and `packs`, a `stack-owner-<stack>` role, the `create-<stack>` skill, and a `detect` entry with its build files (order matters: the first match wins).
- [ ] **Schemas**: add the stack to `stackList` in `keystone-config.schema.json` and to `applies_to` in `rule.schema.json`.
- [ ] **Section 8**: up to six golden examples under `examples/<stack>/`, each starting with `Demonstrates:`, under 80 lines.
- [ ] **Section 9**: a `create-<stack>` skill under 80 lines.
- [ ] **Section 11**: a linter config under `gate/<tool>/`, Semgrep rules named `<stack>-NNN-….yaml`, and the stack's G5 command in `gate/pipeline/Jenkinsfile`.
- [ ] **Section 12**: evaluation tasks under `evals/tasks/<stack>/` and a fixture under `evals/fixtures/`.
- [ ] **`gate/allow-list.yaml`**: the ecosystem's approved libraries; extend `dependency_diff.py` and `vulnerability_scan.py` if it is a new ecosystem.
- [ ] **`codemap.py`**: if the language is new, its extension, public-unit pattern and docstring style, so the index and audit understand it.
- [ ] **`CODEOWNERS`**: the stack owner for the new rules, examples, skill and gate config.
- [ ] **Tests**: extend `tests/test_cli.py` (detection, pack selection).
- [ ] Regenerate, then run the [acceptance checklist](testing.md#acceptance-checklist).

## Release

A new pack is a minor release: its rules ship as `trial` at Should severity with checks in observe mode, and teams opt in by adding the stack to `keystone.yaml`.
