# Monorepos and stack detection

<p class="lead">How <code>keystone init</code> proposes stacks, and how <code>stacks_by_path</code> splits rules across folders.</p>

## Detection rules

`init` checks build files in this order and takes the **first** match in a folder:

| Order | Found | Stack |
|---|---|---|
| 1 | `pom.xml`, `build.gradle`, `build.gradle.kts` | `java` |
| 2 | `package.json` whose text contains `"react"` | `react` |
| 3 | any other `package.json` | `node` |
| 4 | `pyproject.toml`, `requirements.txt`, `setup.py` | `python` |
| 5 | `go.mod` | `go` |
| 6 | `Cargo.toml` | `rust` |
| — | none of these anywhere | `generic` |

The rules live in `tools/keystone/catalogue.yaml` under `detect`.

## Where it looks

```mermaid
flowchart TD
    A[Check the repository root] --> B[For each top-level folder, sorted]
    B --> C{"Build file in the folder?"}
    C -->|yes| D[Record folder → stack]
    C -->|no| E["Check its direct subfolders, sorted;<br/>record the first one with a build file"]
    D --> F{Root had a build file?}
    E --> F
    F -->|yes| G["One project:<br/>stacks = every stack found, sorted"]
    F -->|no, but folders matched| H["stacks_by_path:<br/>one entry per matched folder"]
    F -->|nothing matched| I["stacks: [generic]"]
```

- Folders named in the skip list (`.git`, `node_modules`, `.venv`, `dist`, `build`, `target`, `vendor` and others) are ignored.
- Each top-level folder contributes at most one entry: itself, or its first subfolder with a build file. Deeper folders are not searched.
- **A root build file makes the repository one project.** Every stack found anywhere is listed together under `stacks`. Folders are listed separately only when the root has no build file of its own.

!!! example "Outcomes"
    | Layout | `init` proposes |
    |---|---|
    | `pom.xml` at the root | `stacks: [java]` |
    | `services/payments/pom.xml`, `web/portal/package.json` (react), nothing at the root | `stacks_by_path: {services/payments: [java], web/portal: [react]}` |
    | The same, plus a root `package.json` without react | `stacks: [java, node, react]` |
    | Root `package.json` and `api/requirements.txt` | `stacks: [node, python]` |
    | No build file anywhere | `stacks: [generic]` |

`--stacks java,react` skips detection and writes `stacks: [java, react]`. A name outside `java, react, python, go, node, rust, generic` fails with `Config error: stacks: choose from …`.

`init` is a proposal. Edit `keystone.yaml` before `sync` if you want a different split.

## What `stacks_by_path` renders

| File | Rules | Repository section | Skills | Examples |
|---|---|---|---|---|
| `AGENTS.md` (root) | core pack only | `.keystone/repo.md` | union for all stacks | pointer to `.keystone/examples/`, which holds every stack in use |
| `<folder>/AGENTS.md` | that folder's stack packs only | "See `AGENTS.md` at the repository root." | same list | same pointer |
| `<folder>/CLAUDE.md` | `@AGENTS.md` (with `claude-code`) | — | — | — |

Each nested file is capped at 220 lines like the root file.

## Hand-written nested files

You may also write your own `AGENTS.md` in a folder (layer 4: folder rules, about 30 lines). The sync tool never overwrites a file without a generated header, but:

- if sync wants to write a nested `AGENTS.md` where your hand-written one sits, it prints `Not overwritten (no generated header): <path>. Move it aside and run sync again.` and exits 1;
- `keystone check` fails if a hand-written `AGENTS.md` mentions a locked rule ID.

## Gate behaviour in monorepos

`keystone check`, `keystone audit`, Semgrep (G4) and the gate scripts work on the whole repository. Stages that run build tools (G3 lint, G5 architecture in Jenkins, G6 tests) run from the repository root: write `commands.lint` and `commands.test` so they work from there, for example `make lint` that fans out to each folder.
