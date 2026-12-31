# Keystone specification, section 0: How to use the specification (regeneration protocol)

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

## 0. How to use this file

### 0.1 What this file is

MASTER.md, the handbook, together with the specification files in `spec/`, describes one internal platform, **Keystone** (AI Code Guardrails). Between them they hold:

- the full text of every rule the AI coding tools must follow;
- the full text of every skill;
- the specification of the tool that distributes them to team repositories;
- the specification of the pipeline gate that enforces them;
- the evaluation set that proves a rule works;
- the governance, security, metrics and rollout plan.

The handbook is for people; the specification is written so that a person can read it as a design document and an AI agent can use it as a build instruction. Section numbers are the same in both: section 12 of the handbook maps each number to its file.

### 0.2 The one rule about this file

**Edit MASTER.md or the right file in `spec/`, then regenerate. Never edit a generated file by hand.** If a generated file and these files disagree, these files are right and the generated file is a defect.

### 0.3 Regeneration protocol

An agent regenerating the project MUST follow these steps in order.

1. Read this whole file before writing anything.
2. Read section 1. If any parameter marked **Required** still has the value `TBD`, stop and ask for it. Do not guess it.
3. Create the repository tree in section 4.3.
4. Generate files in the order given in section 0.5.
5. Copy rule text from section 6 and skill text from section 9 **verbatim**. Do not reword, merge, drop or add rules.
6. Replace every `{{PLACEHOLDER}}` with the value from section 1.
7. Put the generated-file header (section 10.6) at the top of every generated file.
8. Run the acceptance checklist in section 20. Report the real result of each check. If a check was not run, say "not run".
9. Finish with a summary: files created, files changed, checks passed, checks failed, open questions.

### 0.4 Regeneration prompt

Paste this into the AI coding tool, with MASTER.md and the `spec/` folder attached or present in the repository root.

```text
You are regenerating the keystone repository from MASTER.md and spec/.

Follow section 0.3 (spec/00-how-to-use.md) exactly.
- MASTER.md and spec/ are the only source of truth. Do not add rules, skills or
  features that are not in it.
- Copy rule and skill text verbatim.
- If a Required parameter in section 1 is TBD, stop and ask me.
- Generate files in the order in section 0.5.
- When you finish, run the acceptance checklist in section 20 and show
  me the actual output of each check. Do not claim a check passed unless
  you ran it.

Start by listing the parameters you read from section 1 and any that
are missing.
```

For a partial regeneration, add one line, for example: `Regenerate only the Java stack pack and the files that depend on it.`

### 0.5 Generation order and section-to-file map

| Order | Source section | Generated output |
|---|---|---|
| 1 | 4.3 | Empty repository tree, `README.md`, `CODEOWNERS` |
| 2 | 5 | `schema/rule.schema.json`, `schema/keystone-config.schema.json` |
| 3 | 6 | `rules/core.yaml` and one `rules/<stack>.yaml` per full pack |
| 4 | 7 | `templates/AGENTS.md.tmpl`, `templates/CLAUDE.md.tmpl`, `templates/copilot-instructions.md.tmpl`, `templates/cursor-rule.mdc.tmpl` |
| 5 | 8 | `examples/<stack>/*` for every full pack |
| 6 | 9 | `skills/<skill-name>/SKILL.md` for every skill |
| 7 | 10 | `tools/keystone/` (the CLI) and its tests |
| 8 | 11 | `gate/semgrep/*.yaml`, `gate/archunit/*`, `gate/eslint/*`, `gate/ruff/*`, `gate/golangci/*`, `gate/clippy/*`, `gate/pipeline/*`, `gate/scripts/*` |
| 9 | 12 | `evals/tasks/<stack>/*.yaml`, `evals/run.md`, `evals/report.tmpl.md` |
| 10 | 13 | `templates/SPEC.md`, `templates/PULL_REQUEST_TEMPLATE.md` |
| 11 | 14–18 | `docs/governance.md`, `docs/security.md`, `docs/metrics.md`, `docs/rollout.md`, `docs/risks.md` |
| 12 | 21 | `CHANGELOG.md` |

### 0.6 Conventions

- **MUST / MUST NOT** mark requirements. **SHOULD** marks a strong default that needs a stated reason to break.
- `{{NAME}}` is a placeholder filled from section 1.
- Rule IDs look like `CORE-004`, `JAVA-002`, `REACT-003`, `PY-007`. IDs are never reused, even after a rule is retired.
- Items marked *(assumption)* are defaults chosen without knowledge of the bank's setup. Confirm or replace them before the pilot.
