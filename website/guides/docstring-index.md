# Docstring index

<p class="lead"><code>keystone index</code> gives the AI a map of the repository, so it does not read the whole codebase to find its way. CORE-026 tells it to read the map first.</p>

## What it produces

`.keystone/index.md`: one section per source file, sorted by path, with the module docstring and every public unit's signature and first docstring paragraph.

```markdown title=".keystone/index.md"
# Code index

Read this before opening source files. Each entry is a public unit with its docstring. Open a file only to edit it or when this index is not enough. Regenerate with `keystone index`.

## app/services/quotes.py

Builds loan quotes from the pricing table.

- `def monthly_rate(annual_rate: Decimal) -> Decimal` — Return the monthly rate for an annual rate given as a fraction.
- `def quote(principal: Decimal, months: int) -> Decimal` — Return the flat monthly instalment for a principal over a number of months.
```

The file carries a generated header and is deterministic: the same source gives byte-identical output, so it diffs cleanly in PRs.

## Commands

```console
$ keystone index
Wrote: .keystone/index.md          # or "Unchanged: .keystone/index.md"
```

`keystone sync` writes the index too. `keystone check` fails with `Stale index. Run keystone index.` when it no longer matches the source, and with `Missing: .keystone/index.md. Run keystone index.` when it is absent.

## What is indexed, per language

| Language | Extensions | Public units | Docstring source |
|---|---|---|---|
| Python | `.py` | top-level classes and functions not starting with `_`, and their public methods | the syntax tree: module, class and function docstrings |
| Java | `.java` | `public` or `protected` classes, interfaces, records, enums, annotations and methods | the Javadoc `/** … */` directly above |
| Kotlin | `.kt` | `fun`, `class`, `interface`, `object` not marked `private`, `internal` or `protected` | KDoc `/** … */` directly above |
| TypeScript and JavaScript | `.ts`, `.tsx`, `.js`, `.jsx`, `.mjs`, `.cjs` | `export`ed functions, classes, consts, lets, interfaces, types and enums | JSDoc `/** … */` directly above |
| Go | `.go` | exported (capitalised) funcs, methods, types, vars and consts | the `//` comment block directly above; the package doc above `package` |
| Rust | `.rs` | `pub` fns, structs, enums, traits, types, mods, consts and statics | `///` above; `//!` for the module |
| C# | `.cs` | lines starting `public` | `///` above |
| Other code | `.c`, `.h`, `.cpp`, `.hpp`, `.rb`, `.php`, `.swift`, `.scala`, `.sh`, `.dart`, `.lua` | none | file listed by path only |

Annotations and attributes (`@Override`, `#[derive]`, `[Attribute]`) between a doc comment and its declaration are skipped, so the doc still attaches. Files larger than 1 MB, and files with other extensions, are ignored.

## What is left out

- **Folders**: `.git`, `.hg`, `.svn`, `.keystone`, `.claude`, `.agents`, `.github`, `.cursor`, `.idea`, `.vscode`, `node_modules`, `.venv`, `venv`, `env`, `__pycache__`, `dist`, `build`, `target`, `out`, `bin`, `obj`, `vendor`, `coverage`, `.next`, `.gradle`, `.mvn`, `.tox`, `.pytest_cache`, `.ruff_cache`, `.mypy_cache`.
- **Test files**, unless `index.include_tests: true`. A path is a test file when it is under a `test/`, `tests/` or `__tests__/` folder, or its name ends in `_test`, `.test`, `.spec`, `Test` or `Tests` before the extension, or it is a `test_*.py` file. Tests are most of a large codebase and an AI rarely needs a map of them.
- Anything excluded by `index.exclude`, or not matched by `index.include`.

## Tuning

```yaml title="keystone.yaml"
index:
  include: ["src/*", "app/*"]          # only these trees
  exclude: ["app/generated/*", "*.pb.go"]
  include_tests: false
```

Patterns use Python `fnmatch` against the repository-relative path with `/` separators; `*` matches across folders.

!!! tip "Keep it useful"
    Exclude generated and vendored code: it inflates the index and the AI should never edit it anyway. If the index grows past what a model reads comfortably, narrow `include` to the trees people actually change.

## Workflow

1. Change code, write or update the docstring.
2. Run `keystone index`.
3. Commit `.keystone/index.md` with the change.

In CI, stage G1 (`keystone check`) fails on a stale index. To switch the index off entirely, skip the `index` feature with a reason; see [Skip flags](skips-and-modes.md).
