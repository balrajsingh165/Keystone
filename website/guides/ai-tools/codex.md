# Codex

<p class="lead">Tool key <code>codex</code>.</p>

## Files

| Path | Content |
|---|---|
| `AGENTS.md` | The rulebook; Codex reads it directly |
| `<folder>/AGENTS.md` | Nested rules per `stacks_by_path` folder |
| `.agents/skills/<name>/SKILL.md` | A copy of each selected skill |

No Codex-specific rules file is written: `AGENTS.md` is Codex's native instruction file.

## Nested files

In a monorepo, Codex applies the `AGENTS.md` nearest the code it edits. The root carries the core rules and repository section; each folder's file carries its stack pack. See [Monorepos](../monorepos.md).
