# Architecture

<p class="lead">The CLI is a small Python package, <code>tools/keystone/keystone</code>, with three runtime dependencies: PyYAML, Jinja2 and jsonschema. Everything it knows about AI tools lives in two YAML settings files.</p>

## Modules

| Module | Responsibility |
|---|---|
| `cli.py` | `argparse` parser, command dispatch, exit codes, UTF-8 output |
| `errors.py` | Exit codes (0, 1, 2, 3) and `KeystoneError`, `ConfigError` (2), `CapError` (a config error for sync, a problem for check), `Violation` (1) |
| `source.py` | `find_source()` lookup order; `Source` reads rules, skills, examples, templates, `catalogue.yaml`, `targets.yaml` and schemas |
| `config.py` | Loads and validates `keystone.yaml`, merges organisation defaults, resolves skips (`Skips`), computes scopes for `stacks_by_path` |
| `render.py` | `plan()`: the pure function from (repository, config, source, skips) to `{path: content}`; rule selection, `AGENTS.md` assembly, caps |
| `header.py` | Header formats per file type, hashing, stamping, verification |
| `sync.py` | Writes the plan, skips files without headers, deletes stale generated files |
| `check.py` | Compares disk with the plan; version support; locked-rule mentions; unapproved skills |
| `codemap.py` | Finds public units, docstrings and comments per language |
| `index.py` | Walks source files and renders `.keystone/index.md` |
| `audit.py` | CORE-025 findings for changed or all files |
| `init.py` | Stack detection and the starting `keystone.yaml` |
| `lint.py` | Central-repository validation and the sensitive-content scan |
| `build.py` | Renders every stack × tool sample |
| `registry.py` | `propose` and `status`, through `git` and `gh` |

## Data flow

```mermaid
flowchart LR
    subgraph Inputs
        Y["keystone.yaml"]
        R[".keystone/repo.md"]
        S["Source:<br/>rules · skills · examples<br/>templates · gate · catalogue · targets"]
        Code["repository source code"]
    end
    Y --> C["config.load_config<br/>+ resolve_skips"]
    C --> P["render.plan()"]
    R --> P
    S --> P
    Code --> I["index.render_index"]
    P --> E["sync.expected_files"]
    I --> E
    E --> W["sync: write, delete stale"]
    E --> K["check: compare with disk"]
    P --> B["build: samples"]
    Code --> A["audit"]
```

`plan()` is pure: it reads only, and returns every file the repository should hold. `sync` writes that plan, `check` compares the disk with it, and `build` renders samples from it. This is why `sync` twice in a row changes nothing, and why `check` and `sync` always agree.

## How `AGENTS.md` is assembled

1. `disabled_rules()` validates `overrides.disabled_rules`.
2. `select_rules()` takes core first, then each stack pack, in ID order. A rule is rendered when its status is `active` or `trial`, it is not disabled, and its group is not skipped (locked rules are always kept). Trial rules render as Should; Guide rules are never listed.
3. Threshold names in backticks, such as `` `MAX_FUNCTION_LINES` ``, are replaced with values from `catalogue.yaml`.
4. The Jinja2 template `templates/AGENTS.md.tmpl` is rendered with `StrictUndefined`, trimmed blocks and no HTML escaping, and the header hash slot is filled.
5. The result must be under 220 lines, or a `CapError`.

## Settings files

=== "catalogue.yaml"

    Facts the CLI needs from MASTER.md in machine-readable form: organisation defaults, stacks and packs, thresholds, limits, roles, the skill catalogue, skip names and detection rules.

    <!-- ks:thresholds -->

=== "targets.yaml"

    Output paths per AI tool, SCM and CI. A change in a tool is a one-line fix here.

    ```yaml
    all:
      rules_file: AGENTS.md
      skills_dir: .keystone/skills
      examples_dir: .keystone/examples
      semgrep_dir: .keystone/gate/semgrep
      scripts_dir: .keystone/gate/scripts
      index_file: .keystone/index.md
      allow_list: .keystone/allow-list.yaml
    ```

## Design constraints

- Deterministic output: the same inputs give byte-identical files; no timestamps.
- No network except `propose` and `status`.
- Files are read and written as UTF-8 with LF endings.
- The CLI follows the Python pack's own rules and passes `keystone audit` (acceptance check A16).
- Only the sync tool knows about specific AI tools; rules stay plain Markdown and YAML.
