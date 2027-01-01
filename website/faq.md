# FAQ and troubleshooting

## FAQ

**Will the gate block merges on day one?**
No. New repositories start in `observe` mode. Only secrets (G2) block in every mode.

**Does it fail our legacy code?**
No. The pattern, duplication, docstring, contract and dependency-list checks apply to new and changed code only. Lint, tests and the vulnerability check run on the whole repository, as they did before Keystone.

**Can we turn a rule off?**
A Should rule: `overrides.disabled_rules` with a reason. A whole group: `skip.rule_groups` with a reason. A Must rule: only a waiver for one PR. A locked rule: never.

**Can we add our own rules?**
Yes, in `.keystone/repo.md` (60 lines). Rules for everyone go into the rule catalogue, `spec/06-rule-catalogue.md`, in the central repository; rules for one team go into `.keystone/rules/team.yaml` with `keystone rule add`.

**Why are comments not allowed?**
Docstrings feed the index that people and AI tools read; other comments go stale. Tool directives such as `noqa`, `eslint-disable` or `//go:build` are allowed.

**Our language has no pack.**
Use `stacks: [generic]`: core rules, the general skills and the language-neutral gate stages.

**We use GitLab CI or Azure Pipelines.**
Set `ci: none` and translate `gate/pipeline/outline.yaml` into your CI. `scm: gitlab` / `azure-repos` still puts the PR template in the right place.

**Does the CLI use the network?**
Only `propose` and `status`, through `gh`.

## Common problems

| Message | Fix |
|---|---|
| `Config error: keystone.yaml not found. Run keystone init.` | Run from the repository root, or pass `--repo PATH` before the command |
| `keystone: error: unrecognized arguments: --source ...` | Put `--source` and `--repo` before the command |
| `Config error: Keystone source not found.` | Install a released wheel, or pass `--source` pointing at a Keystone checkout |
| `Config error: keystone_version: 0.2 is not of type 'string'` | Quote it: `"0.2"` |
| `Config error: (root): ... is not valid under any of the given schemas` | Set exactly one of `stacks` and `stacks_by_path` |
| `Config error: ... Additional properties are not allowed` | A misspelt or unknown key |
| `Config error: skip/reason: every skip needs a reason` | Add `skip.reason`, or `--reason "..."` |
| `Config error: skip: G2 cannot be skipped` | G1, G2 and G12 can never be skipped |
| `Not linked: CLAUDE.md. Run keystone sync.` | Your own file lost its Keystone link block. Run `sync` |
| `Not overwritten (no generated header): <path>` | A hand-written file sits where Keystone writes a pipeline or allow-list. Move it aside, run `sync` |
| `Missing: <path>. Run keystone sync.` | Run `keystone sync` and commit |
| `Stale: <path>. Run keystone sync.` | You changed `keystone.yaml` or `repo.md`, upgraded, or synced with a one-run `--skip`. Run `sync` |
| `Stale index. Run keystone index.` | Run `keystone index` and commit |
| GitHub shows a conflict in `.keystone/index.md` | Another PR added an index entry at the same place. GitHub's own merge does not apply the rule in `.keystone/.gitattributes`; git on your machine does. Run `git merge origin/<base branch>` locally, which merges the index without asking, then push. To stop it happening at all, set [`index.committed: false`](configuration.md#an-index-that-is-not-committed) |
| `Still in git: .keystone/index.md.` | `index.committed` is `false` but git still tracks the index. Run the `git rm --cached` command the message gives and commit |
| A local merge stops on a conflict in `.keystone/index.md` | Expected once for a branch that was open when the repository moved to 0.6.1, and whenever both sides changed the same entry. Run `keystone sync`, `git add .keystone` and commit; never resolve the index by hand |
| `Hand-edited: <path>.` | Revert the edit or run `sync`. Put local context in `.keystone/repo.md` |
| `.keystone/repo.md refers to <ID>, which cannot be changed locally.` | Remove the locked rule ID from `repo.md` |
| `repo.md is 61 lines; the cap is 60.` | Shorten `repo.md` |
| `AGENTS.md would be <n> lines; it must stay under 220.` | Shorten `repo.md`, select fewer skills, or use `stacks_by_path` |
| `Keystone <v> is no longer supported.` | Merge the open update PR. Only the current and previous minor versions are supported |
| `Config error: git diff <ref> failed` | The base ref is not fetched. In CI use full history (`fetch-depth: 0`) |
| `Internal error: ...` (exit 3) | A bug. Open an issue with the command, the message and your `keystone.yaml` |
