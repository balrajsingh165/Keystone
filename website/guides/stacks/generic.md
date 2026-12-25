# Generic

<p class="lead">For a repository in any other language, or one that sets <code>stacks: [generic]</code>. It receives the core rules only.</p>

`keystone init` falls back to `generic` when it finds none of the build files it knows.

## What a generic repository gets

| Item | Generic |
|---|---|
| Rules | the 34 core rules (`AGENTS.md`, 105 lines) |
| Skills | `review-my-code`, `write-spec`, `explain-change`, `debug-issue` |
| Golden examples | none |
| Semgrep | all 28 files are copied; the `generic`-language rule `core-018-no-placeholders` applies to any file |
| Index | a file list for languages without a parser; units and docstrings for Python, Java, Kotlin, TypeScript/JavaScript, Go, Rust and C# |
| Audit | runs on files with a parser |

## Gate stages that apply

The language-neutral stages: G1 drift, G2 secrets, G4 Semgrep's generic rules, G10 PR hygiene, G12 human approval and G13 `keystone audit`. G3 and G6 run whatever `commands.lint` and `commands.test` say.

## Getting a full pack

When a team needs one, a stack owner proposes a new pack: see [Adding a stack pack](../../maintainers/stack-pack.md).
