# Using skills

<p class="lead">A skill is a folder with a <code>SKILL.md</code> that an AI tool loads on demand to do one kind of job, step by step. Rules say how code must look; skills say how to do the work.</p>

## The ten skills

<!-- ks:skills -->

Full text: [Skills reference](../reference/skills.md).

## How they reach your repository

`keystone sync` copies each selected skill to `.keystone/skills/<name>/` (the canonical copy that `AGENTS.md` lists) and to each tool's skill folder: `.claude/skills/`, `.github/skills/`, `.agents/skills/`. Cursor has no skill folder yet and uses the canonical copy.

Which skills you get:

| `keystone.yaml` | Skills |
|---|---|
| `skills` omitted (or `[]`) | every skill whose stacks include one of yours: the four all-stack skills plus `create-<stack>` |
| `skills: [review-my-code, write-spec]` | exactly those |
| `skip.features: [skills]` | none, and no *Skills* section in `AGENTS.md` |

## How to invoke a skill

The AI reads only each skill's `description` when deciding whether to load it, and every description starts with "Use when…". So ask in plain words:

| You say | The AI loads |
|---|---|
| "Review my changes before I raise the PR." | `review-my-code` |
| "Write a spec for adding a statement export." | `write-spec` |
| "Write the PR description for this branch." | `explain-change` |
| "The transfer test fails with a timeout; find out why." | `debug-issue` |
| "Add a GET endpoint for account summaries." | `create-java-api` (in a Java repo) |

You can also name it: "Use the `review-my-code` skill."

## The recommended loop

1. `write-spec`: get the spec approved.
2. `create-<stack>`: build the change in the standard layers.
3. `review-my-code`: fix every blocking item.
4. `explain-change`: fill in the PR template from the real diff.
5. `debug-issue` when something breaks: from the error or trace ID to a confirmed cause before any fix.

## Skills are protected

Skills come only from the central repository. `keystone check` fails with `Unapproved skill: <path>.` for any folder in a skill location that is not a known skill with a generated header, so a skill downloaded from the internet cannot sneak in. To propose a new skill, see [Adding or changing a rule](../maintainers/rules.md#skills): skills follow the same process.

## Skill rules (for authors)

- The folder name equals the `name` field: lowercase letters, digits and hyphens.
- The `description` says when to use the skill, in one or two sentences, under 300 characters.
- Numbered steps, one action each; a fixed report format at the end.
- Never tells the AI to claim a result it has not observed.
- At most 80 lines; longer material goes in a file next to `SKILL.md`.
- Every skill has an owner and is reviewed quarterly; it never restates a rule, it refers to rules by ID.
