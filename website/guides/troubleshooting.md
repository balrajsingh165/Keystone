# Troubleshooting

<p class="lead">Every message the <code>keystone</code> CLI can print, what it means and what to do. Search this page for the text you see (<kbd>Ctrl</kbd>+<kbd>F</kbd>, or press <kbd>/</kbd> for site search).</p>

## Exit codes

| Code | Meaning | Typical cause |
|---|---|---|
| 0 | Clean | — |
| 1 | Drift or violation | `check` problems, `audit` findings, `lint` problems, `sync` refused to overwrite a file |
| 2 | Configuration error | invalid `keystone.yaml`, a skip without a reason, a cap exceeded during `sync`, a bad command line |
| 3 | Internal error | a bug, or a failed `git`/`gh` call in `propose` |

Messages starting `Config error:` and the `Not overwritten` notice go to **stderr**; everything else to stdout.

## Command line

??? failure "`keystone: error: unrecognized arguments: --source …`"
    `--source` and `--repo` are global flags: put them **before** the command, as in `keystone --repo ../service sync`. `--skip` and `--reason` work in either position. Exit 2.

??? failure "`keystone: error: the following arguments are required: command`"
    Give a command: `init`, `sync`, `check`, `index`, `audit`, `lint`, `build`, `propose` or `status`. There is no `--version`. Exit 2.

??? failure "`Config error: Keystone source not found. Pass --source or set KEYSTONE_SOURCE.`"
    The CLI could not find the central content: no valid `--source`, no valid `KEYSTONE_SOURCE`, not run from a checkout, and no bundled copy. You are probably running a wheel built without `release.py` (for example a plain `pip install tools/keystone`). Install a released wheel, or point `--source` at a checkout of the central repository. A valid source holds `MASTER.md`, `rules/` and `VERSION`.

## Configuration errors { #configuration-errors }

??? failure "`Config error: keystone.yaml not found. Run keystone init.`"
    Run commands from the repository root, or pass `--repo <path>`. In a new repository run `keystone init`.

??? failure "`Config error: keystone.yaml is not valid YAML (…)`"
    Fix the YAML syntax at the line shown.

??? failure "`Config error: keystone_version: 0.2 is not of type 'string'`"
    Quote the version: `keystone_version: "0.2"`.

??? failure "`Config error: (root): {…} is not valid under any of the given schemas`"
    You set both `stacks` and `stacks_by_path`, or neither. Keep exactly one.

??? failure "`Config error: (root): Additional properties are not allowed ('<key>' was unexpected)`"
    An unknown or misspelt key. The same message appears under `repo`, `commands`, `overrides`, `options`, `skip` and `index`, which also reject unknown keys. See [keystone.yaml](configuration.md).

??? failure "`Config error: <path>: '<value>' is not one of [...]`"
    A value outside the allowed list, for example `tools/1: 'vim' is not one of ['copilot', 'claude-code', 'cursor', 'codex']`. `<path>` tells you where.

??? failure "`Config error: gate_modes: 'G1' does not match '^G([3-9]|1[0-1]|13)$'`"
    Only G3–G11 and G13 can have their own mode. G1, G2 and G12 are fixed.

??? failure "`Config error: repo/name: '' should be non-empty`, `… 'reason' is a required property`"
    A required field is missing or empty. Fill it in.

??? failure "`Config error: skip/reason: every skip needs a reason`"
    Add `skip.reason` in `keystone.yaml`, or `--reason "…"` on the command line.

??? failure "`Config error: skip: G2 cannot be skipped`"
    G1, G2 and G12 can never be skipped. Remove the skip.

??? failure "`Config error: skip: unknown name <name>`"
    A `--skip` value that is not a rule group, feature or gate stage. Valid names: `standard`, `docstrings`, `readability`, `performance`, `index`, `examples`, `skills`, `pr_template`, `semgrep`, `pipeline`, `G3`–`G11`, `G13`.

??? failure "`Config error: skip/features/0: 'standard' is not one of [...]`, or `skip/<kind>: <name> does not belong here`"
    A name in the wrong list: rule groups go in `skip.rule_groups`, features in `skip.features`, stages in `skip.gate_stages`.

??? failure "`Config error: overrides/disabled_rules: <ID> is a Must or non-overridable rule and cannot be disabled`"
    Only Should rules with `overridable: true` can be disabled. For a Must rule that does not fit your code, request a waiver for one PR or raise a rule proposal.

??? failure "`Config error: overrides/disabled_rules: unknown rule <ID>`"
    Check the ID in the [rules catalogue](../reference/rules/index.md). Retired rules still exist, so they are not "unknown".

??? failure "`Config error: overrides/disabled_rules: <ID> needs a reason`"
    Give every disabled rule a non-empty `reason`.

??? failure "`Config error: skills: unknown skill <name>`"
    The name is not one of the ten skills. See [Skills](../reference/skills.md).

??? failure "`Config error: .keystone/repo.md not found. Run keystone init.`"
    Restore `.keystone/repo.md` from version control, or create it (an empty file is valid).

??? failure "`repo.md is 61 lines; the cap is 60.`"
    Shorten `.keystone/repo.md` to 60 lines. Exit 2 from `sync`; reported as a problem (exit 1) by `check`.

??? failure "`AGENTS.md would be 231 lines; it must stay under 220.`"
    The assembled file is too long. Shorten `repo.md`, select fewer skills, or split a multi-stack repository with `stacks_by_path`. Exit 2 from `sync`, exit 1 from `check`.

## `init`

??? failure "`Config error: keystone.yaml already exists; edit it instead.`"
    `init` never overwrites. Edit the existing files. (Also for `.keystone/repo.md`.)

??? failure "`Config error: stacks: choose from java, react, python, go, node, rust, generic`"
    A `--stacks` value is not a known stack.

??? failure "`Config error: tools: choose from copilot, claude-code, cursor, codex`"
    A `--tools` value, or an answer at the prompt, is not a known tool.

## `sync`

??? warning "`Not overwritten (no generated header): <path>. Move it aside and run sync again.`"
    A file you wrote by hand sits where sync wants to write, for example your own `AGENTS.md` or `CLAUDE.md`. Sync never overwrites a file without a header. Move its useful content into `.keystone/repo.md`, delete or rename it, and run `sync` again. Exit 1.

??? info "`Skipped: rule_groups=standard (reason: …)`"
    Not an error: the active skips, printed on every `sync` and `check`.

## `check`

??? failure "`Missing: <path>. Run keystone sync.`"
    A generated file is absent. Run `keystone sync` and commit.

??? failure "`Missing: .keystone/index.md. Run keystone index.`"
    Run `keystone index` and commit.

??? failure "`Stale: <path>. Run keystone sync.`"
    The file is intact but differs from what this version renders, or it is a generated file this configuration no longer produces. Typical causes: you changed `keystone.yaml` or `repo.md` and did not sync; the rulebook version changed; or you ran `sync` with a one-off `--skip` and `check` without it.

??? failure "`Stale index. Run keystone index.`"
    A docstring, signature or source file changed. Run `keystone index` and commit the result.

??? failure "`Hand-edited: <path>. Edit .keystone/repo.md or raise a rule proposal instead.`"
    The file's content no longer matches its header hash. Revert the edit (`git checkout -- <path>`) or run `keystone sync`, which rewrites it. Put local context in `.keystone/repo.md`.

??? failure "`<file> refers to <ID>, which cannot be changed locally.`"
    `.keystone/repo.md` or a hand-written nested `AGENTS.md` mentions a locked rule. Remove the mention; describe the local situation without the ID.

??? failure "`Unapproved skill: <path>.`"
    A folder in a skill location did not come from the central repository: an unknown name, no `SKILL.md`, or no generated header. Remove it. To add a skill, propose it to the central repository.

??? failure "`Keystone <v> is no longer supported. Merge the update PR.`"
    `keystone_version` is older than the previous minor release. Merge the open `keystone: update to v<version>` PR, or bump `keystone_version`, `sync` and commit.

## `index` and `audit`

??? info "`Wrote: .keystone/index.md` / `Unchanged: .keystone/index.md` / `Index skipped.`"
    Normal output. `Index skipped.` means the `index` feature is skipped.

??? failure "`[CORE-025] public unit has no docstring: …`, `module has no docstring`, `comment outside a docstring: …`"
    See [Code audit](code-audit.md). Add the docstring, or move the comment's content into one.

??? failure "`[CORE-025] could not parse (…)`"
    A Python file has a syntax error. Fix it.

??? failure "`Config error: git diff <ref> failed: …` or `Config error: git diff failed (…)`"
    The ref does not exist locally or `git` is not installed. In CI, fetch full history (`fetch-depth: 0`) so the base commit exists.

??? info "`Audit skipped: the docstrings rule group is skipped.`"
    Normal: the `docstrings` group is skipped.

## Central repository: `lint`, `build`, `propose`, `status`

??? failure "`rules/<pack>.yaml: <path>: <message>`"
    A rule does not match `schema/rule.schema.json`, for example a Must rule without `enforcement`.

??? failure "`Duplicate rule ID: <ID> appears <n> times.` / `<ID> reuses a retired ID.`"
    IDs are unique and never reused, even after retirement. Pick the next free number.

??? failure "`rules/<pack>.yaml has <n> rules; the cap is <cap>.`"
    Core is capped at 35 live rules, each stack pack at 20. Retire one to add one.

??? failure "`<ID>: owner '<x>' is not a role from section 14.1.` / `<ID>: control owner '<x>' is not a known role.`"
    Use a role from `catalogue.yaml` `roles`: `platform-lead`, `stack-owner-<stack>`, `infosec`, `team-champion`, `product-team`, `sponsor`.

??? failure "`<ID>: enforcement ref <ref> does not exist.` / `<ID>: Must rule has no enforcement that resolves.`"
    Every Must rule needs at least one enforcement entry whose `ref` file exists, or a `control` entry with a known owner.

??? failure "`<ID>: review_by <date> is in the past.`"
    Review the rule and move the date forward.

??? failure "`<ID>: rule text is <n> lines at 100 characters.`"
    Rule text must wrap to at most three lines at 100 characters, with thresholds filled in.

??? failure "Skill problems: `SKILL.md is missing`, `invalid frontmatter`, `name … does not equal the folder`, `description must be 1-299 characters`, `is <n> lines; the cap is 80`, `not listed in tools/keystone/catalogue.yaml`"
    Fix the skill as named. Every skill is also listed in `catalogue.yaml` `skills`.

??? failure "Example problems: `has <n> examples; the cap is 6`, `first line must be a 'Demonstrates:' comment`, `'Demonstrates:' names no rule IDs`, `demonstrates unknown rule <ID>`, `is <n> lines; the cap is 80`"
    Fix the example as named.

??? failure "`Rendering failed: <message>`"
    A sample `AGENTS.md` could not be rendered, usually because one would exceed 220 lines.

??? failure "`<path>:<line>: looks like a <label>.`"
    The sensitive-content scan found something that looks like a PAN, Aadhaar, card, mobile number, email address, AWS key, private key or hard-coded secret. Replace it with synthetic data. Generated header lines are skipped.

??? failure "`Config error: registry.yaml not found in the central repository.`"
    `propose` and `status` read `registry.yaml` at the central repository root.

??? info "`No repositories registered.`"
    `registry.yaml` has an empty `repositories` list.

??? failure "`gh repo clone … failed: …`, `git push -u failed: …` (exit 3)"
    `propose` runs `gh` and `git` with a 120-second timeout per call. Authenticate `gh` (`gh auth status`) and check access to the repository. In `status`, the same failure appears in the row as `check: error: …` instead of stopping the report.

## Anything else

??? bug "`Internal error: <exception>`"
    Exit 3: a bug. Re-run with the same input and raise an issue in the central repository with the command, the message and `keystone.yaml`.
