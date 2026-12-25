# FAQ

## Adopting

??? question "Is it `pip install keystone`?"
    **No.** `keystone` on public PyPI is OpenStack Identity. Install `keystone-guardrails`, pinned, from your internal index or the GitHub Release wheel. The command is still `keystone`.

??? question "Which files do we own?"
    Two: `keystone.yaml` and `.keystone/repo.md`. Everything else Keystone writes carries a generated header and is overwritten by `sync`.

??? question "Do we commit the generated files?"
    Yes, all of them, including `.keystone/index.md`. AI tools read them from the repository, and `keystone check` in CI compares them with what the pinned version renders.

??? question "Will the gate block our merges on day one?"
    No. New repositories start in `observe`: nothing blocks while the platform team tunes false positives and records your baseline. Only secrets (G2) block in every mode. Checks move to `warn` and then `block` one at a time, after your team agrees.

??? question "Does Keystone fail our legacy code?"
    No. Checks apply to new and changed code only: Semgrep uses `--baseline-commit`, the audit uses `--base`, coverage and duplication use SonarQube's new-code measures. Architecture tests run on whole modules; freeze existing violations in a baseline.

??? question "Can we add our own rules?"
    Up to ten short, checkable local rules in `.keystone/repo.md` (60 lines in total). For a rule that should apply to everyone, raise a proposal against MASTER.md: see [Adding or changing a rule](../maintainers/rules.md).

??? question "Can we turn a rule off?"
    A Should rule: yes, in `overrides.disabled_rules` with a reason. A whole group (`standard`, `docstrings`, `readability`, `performance`): yes, in `skip.rule_groups` with a reason. A Must rule: no; ask for a waiver for one PR. A locked (`overridable: false`) rule: never.

??? question "We use GitLab CI or Azure DevOps."
    `scm` supports `gitlab` and `azure-repos`, so the PR template lands in the right place. There is no generated pipeline for those CI systems yet: set `ci: none` and translate `gate/pipeline/outline.yaml`.

??? question "Our language has no pack."
    Use `stacks: [generic]`: you get the core rules, the four all-stack skills and the language-neutral gate stages.

## Working day to day

??? question "I edited `AGENTS.md` and now CI fails."
    Generated files are protected by a content hash. Revert the edit and put the content in `.keystone/repo.md`, then `keystone sync`.

??? question "When do I run `keystone index`?"
    After changing a docstring, a public signature, or adding or removing a source file. `check` tells you when the index is stale.

??? question "Why are comments not allowed?"
    Docstrings form the index that people and AI read; other comments go stale and hide intent (CORE-025). Tool directives such as `noqa`, `eslint-disable`, `@ts-expect-error` or `//go:build` are allowed. See [Code audit](code-audit.md).

??? question "The AI ignored a rule."
    It happens: written rules guide, the gate guarantees. Every Must rule has a check or a named control owner. If a Should rule is often ignored, tell your champion; it may need rewording or an example.

??? question "A gate finding is a false positive."
    Tell the platform team with the PR link. In observe and warn mode that is exactly the data they need to tune the check. If you must merge, request a waiver.

??? question "Where do I see what changed in a new version?"
    In the update PR `keystone: update to v<version>`: it lists rules added, changed and retired, each with its reason, and says whether the gate may newly fail open PRs. Also in the [Changelog](../changelog.md).

## Platform and release

??? question "Why not publish to public PyPI?"
    The rules are organisation-internal, and a public package invites dependency confusion. Use an internal index or a pinned GitHub Release URL.

??? question "Does the installed CLI need the central repository?"
    No. A released wheel bundles the central content of its own version in `keystone/central`. `--source` or `KEYSTONE_SOURCE` still win when given.

??? question "Which versions are supported?"
    The current minor release and the one before it. `check` fails on anything older.

??? question "Does the CLI call the network?"
    Only `propose` and `status`, through the `gh` CLI with your own authentication and a timeout on every call.
