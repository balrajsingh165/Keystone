# Getting started

<p class="lead">Everything a product team needs to go from zero to a repository with Keystone rules, skills and a gate in observe mode.</p>

<div class="grid cards" markdown>

-   :material-lightbulb-on-outline:{ .lg .middle } __[Concepts](concepts.md)__

    ---

    Layers, severities, locked rules, generated files and their headers. Read this first: ten minutes.

-   :material-download-outline:{ .lg .middle } __[Installation](installation.md)__

    ---

    Install the `keystone-guardrails` wheel from your internal index, a GitHub Release, or a checkout.

-   :material-flash-outline:{ .lg .middle } __[Quickstart](quickstart.md)__

    ---

    `init` → edit `keystone.yaml` and `repo.md` → `sync` → commit → `check` in CI.

-   :material-file-tree-outline:{ .lg .middle } __[What gets generated](generated-files.md)__

    ---

    Every file Keystone writes, per AI tool, SCM and CI, and which files you own.

-   :material-language-python:{ .lg .middle } __[Tutorial: a Python service](tutorial-python.md)__

    ---

    A worked, end-to-end adoption in a small FastAPI service, with real command output.

-   :material-folder-multiple-outline:{ .lg .middle } __[Tutorial: a monorepo](tutorial-monorepo.md)__

    ---

    A Java service and a React portal in one repository, with `stacks_by_path`.

</div>

## The five-minute version

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant CLI as keystone CLI
    participant Repo as Team repository
    participant CI as CI gate
    Dev->>CLI: keystone init
    CLI->>Repo: keystone.yaml, .keystone/repo.md
    Dev->>Repo: fill in repo name, team, commands, repo.md
    Dev->>CLI: keystone sync
    CLI->>Repo: AGENTS.md, tool files, skills, examples, gate, index
    Dev->>Repo: commit everything
    Repo->>CI: pull request
    CI->>CLI: keystone check (G1) … keystone audit (G13)
    CI-->>Dev: findings in observe mode (nothing blocks)
```

!!! tip "Who owns what"
    Your team owns exactly two files: `keystone.yaml` and `.keystone/repo.md`. Everything else Keystone writes carries a generated header and must never be edited by hand. To change a rule, raise a proposal against `MASTER.md` in the central repository ([how](../maintainers/rules.md)).
