# MASTER.md and regeneration

<p class="lead">MASTER.md describes the whole platform: every rule, every skill, the CLI and gate specifications, the evaluation set, governance and rollout. Every other file in the central repository is generated from it.</p>

!!! danger "The one rule"
    **Edit MASTER.md, then regenerate. Never edit a generated file by hand.** If a generated file and MASTER.md disagree, MASTER.md is right and the generated file is a defect.

## Regeneration protocol

An agent regenerating the project must follow these steps in order:

1. Read the whole file before writing anything.
2. Read section 1. If any **Required** parameter is still `TBD`, stop and ask for it.
3. Create the repository tree in section 4.3.
4. Generate files in the order of section 0.5.
5. Copy rule text from section 6 and skill text from section 9 **verbatim**: no rewording, merging, dropping or adding.
6. Replace every `{{PLACEHOLDER}}` with the value from section 1.
7. Put the generated-file header at the top of every generated file.
8. Run the acceptance checklist in section 20 and report the real result of each check, or "not run".
9. Finish with a summary: files created and changed, checks passed and failed, open questions.

## The regeneration prompt

```text
You are regenerating the keystone repository from MASTER.md.

Follow section 0.3 of MASTER.md exactly.
- MASTER.md is the only source of truth. Do not add rules, skills or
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

## Generation order

| Order | Section | Output |
|---|---|---|
| 1 | 4.3 | Tree, `README.md`, `CODEOWNERS` |
| 2 | 5 | `schema/*.json` |
| 3 | 6 | `rules/*.yaml` |
| 4 | 7 | Instruction-file templates |
| 5 | 8 | `examples/<stack>/*` |
| 6 | 9 | `skills/<name>/SKILL.md` |
| 7 | 10 | `tools/keystone/` and tests |
| 8 | 11 | `gate/**` |
| 9 | 12 | `evals/**` |
| 10 | 13 | `templates/SPEC.md`, `templates/PULL_REQUEST_TEMPLATE.md` |
| 11 | 14–18 | `docs/*.md` |
| 12 | 21 | `CHANGELOG.md` |

## Conventions

- **MUST / MUST NOT** mark requirements; **SHOULD** a strong default that needs a reason to break.
- `{{NAME}}` is a placeholder filled from section 1.
- Rule IDs look like `CORE-004`, `JAVA-002`; IDs are never reused, even after retirement.
- Items marked *(assumption)* are defaults to confirm or replace before the pilot.

## What is not generated

This documentation site (`mkdocs.yml`, `hooks/`, `website/`) is hand-maintained and carries no generated header. Its rules catalogue, skills and examples tables are built from the generated files at build time, so they follow MASTER.md automatically.
