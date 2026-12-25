# AI tools

<p class="lead">Rules are plain Markdown in one file, <code>AGENTS.md</code>. Only the sync tool knows about specific AI tools, and every tool-specific file is either a pointer to <code>AGENTS.md</code> or a copy of a skill.</p>

```yaml title="keystone.yaml"
tools: [copilot, claude-code, cursor, codex]   # any subset; [] for AGENTS.md only
```

## At a glance

| Tool key | Rules file | Optional extra | Skills folder |
|---|---|---|---|
| all | `AGENTS.md` | — | `.keystone/skills/<name>/` (canonical copy) |
| [`claude-code`](claude-code.md) | `CLAUDE.md` importing `AGENTS.md` | — | `.claude/skills/<name>/` |
| [`copilot`](copilot.md) | `AGENTS.md` | `.github/copilot-instructions.md` | `.github/skills/<name>/` |
| [`codex`](codex.md) | `AGENTS.md` | — | `.agents/skills/<name>/` |
| [`cursor`](cursor.md) | `AGENTS.md` | `.cursor/rules/keystone.mdc` | none yet: uses `.keystone/skills/` |

These paths live in one file, `tools/keystone/targets.yaml`, so a change in a tool's behaviour is a one-line fix in the central repository. They were checked against public guides in December 2026, and the platform team re-verifies them at every minor release, because AI tools change quickly.

## Adding or removing a tool

Edit `tools` and run `keystone sync`. Removing a tool deletes exactly that tool's generated files (they carry headers) and nothing else; adding one writes its files.

```console
$ keystone sync
5 written, 53 unchanged, 0 deleted.
```

## Rules every tool follows

Whatever the tool, the AI is told in `AGENTS.md` to:

1. ask when the task is unclear;
2. write a spec first for anything larger than a small fix (`write-spec`);
3. read `.keystone/index.md` before opening source files;
4. search for existing code before writing new code;
5. make the smallest change;
6. run the commands and report their real output;
7. run `review-my-code` before raising a PR.

## Approved tools only

Only AI tools approved by InfoSec, on enterprise plans, are used. Third-party MCP servers, plugins and extensions are on an allow-list. See the [security model](../security-model.md).
