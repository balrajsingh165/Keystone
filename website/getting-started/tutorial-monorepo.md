# Tutorial: adopting Keystone in a monorepo

<p class="lead">A synthetic <code>payments-platform</code> repository holds a Java service and a React portal. You will let <code>init</code> propose <code>stacks_by_path</code>, see how rules split between the root and each folder, and learn the one detection rule that surprises people. Every output is real.</p>

## The starting repository

```text
payments-platform/
├── services/
│   └── payments/
│       └── pom.xml
└── web/
    └── portal/
        └── package.json      # {"dependencies": {"react": "^18.3.0"}}
```

There is **no build file at the root**. That matters.

## Step 1: initialise

```console
$ keystone init --tools claude-code,codex
Stacks: services/payments: java; web/portal: react
Created keystone.yaml, .keystone/repo.md. Fill them in, then run keystone sync.
```

```yaml title="keystone.yaml (top)"
keystone_version: '0.2'
stacks_by_path:
  services/payments:
  - java
  web/portal:
  - react
tools:
- claude-code
- codex
```

## Step 2: sync

```console
$ keystone sync
71 written, 0 unchanged, 0 deleted.
```

```text
AGENTS.md                      107 lines: core rules only, plus repo.md
CLAUDE.md
services/payments/AGENTS.md     70 lines: the Java pack only
services/payments/CLAUDE.md
web/portal/AGENTS.md            70 lines: the React pack only
web/portal/CLAUDE.md
.keystone/examples/java/  .keystone/examples/react/
```

```mermaid
flowchart TB
    R["AGENTS.md (root)<br/>34 core rules · repo.md · commands · skills"]
    J["services/payments/AGENTS.md<br/>15 Java rules"]
    W["web/portal/AGENTS.md<br/>15 React rules"]
    R --- J
    R --- W
```

The nested files carry the stack pack and point back to the root for the repository section:

```markdown title="services/payments/AGENTS.md (excerpt)"
# Working in payments-platform (services/payments)
...
## About this repository

See `AGENTS.md` at the repository root.
```

AI tools apply the instruction file nearest the code being edited (MASTER.md section 5.3). Each nested `CLAUDE.md` imports its own folder's `AGENTS.md`, and the root files carry the core rules for the whole repository.

Skills are the union for all stacks in use: `create-java-api`, `create-react-screen`, plus the four skills for every stack.

## Step 3: the surprise: a root build file

Now add a `package.json` at the root, for workspace tooling:

```console
$ echo '{"name":"root"}' > package.json
$ keystone init --tools codex        # after removing keystone.yaml and .keystone/repo.md
Stacks: .: java, node, react
```

!!! warning "A root build file makes the repository one project"
    When the root has a build file of its own, `init` treats the repository as a single project and lists **every** stack it found, at the root and in subfolders, under `stacks`. Here the root `package.json` (which does not mention `react`) adds `node`. All three packs then go into one root `AGENTS.md`.

    If you want per-folder packs anyway, write `stacks_by_path` by hand. `init` is only a proposal; you can edit `keystone.yaml` freely before `sync`.

## Step 4: choose deliberately

| You want | Write |
|---|---|
| One `AGENTS.md` with every pack (small repo, one team) | `stacks: [java, react]` |
| Core at the root, one pack per folder (larger repo, several teams) | `stacks_by_path: {services/payments: [java], web/portal: [react]}` |
| Two stacks in one folder | `stacks_by_path: {web/bff: [node, react]}` |

`stacks` and `stacks_by_path` are mutually exclusive: the schema accepts exactly one. Paths must not start with `/` or `.` and must not end with `/`.

## Step 5: the gate in a monorepo

- `keystone check`, `keystone audit` and Semgrep (G4) run across the whole repository.
- The Jenkins pipeline's architecture stage (G5) runs the tool for every stack listed anywhere in `keystone.yaml`, from the repository root: for example `./mvnw -q -Dtest=ArchitectureRulesTest test` when `java` is present. In a monorepo where the Maven wrapper lives in `services/payments/`, make `commands.lint` and `commands.test` change folder (`cd services/payments && ./mvnw -q test`) and check that G5 can run from the root, or skip G5 with a reason until it can.

More in [Monorepos and stack detection](../guides/monorepos.md).
