# Writing specs and PRs

<p class="lead">Two templates keep AI-assisted changes reviewable: a half-page spec before the code, and a PR description that a reviewer can judge without reading every line.</p>

```mermaid
flowchart LR
    A["Task"] --> B["write-spec skill<br/>docs/specs/…md"]
    B --> C{"Reviewer<br/>approves?"}
    C -->|no| B
    C -->|yes| D["Code"]
    D --> E["review-my-code skill"]
    E --> F["explain-change skill<br/>fills the PR template"]
    F --> G["PR → gate → human approval"]
```

## Specs

Write a spec for anything larger than a small fix: a new endpoint, screen, job, integration or data change. One spec per change, in `docs/specs/<yyyy-mm-dd>-<short-name>.md`, under one page. The `write-spec` skill drafts it and then **stops** until a reviewer approves.

```markdown title="Spec template (templates/SPEC.md)"
# <Short name of the change>

Ticket: <link>     Author: <name>     Date: <date>     Critical: yes / no

## What we are changing
Two or three sentences in plain words.

## Why
The problem or request behind it.

## What must not change
Behaviours, APIs, data and performance that stay exactly as they are.

## Approach
The files and components that will change, and how. No code.

## Edge cases
- Invalid input:
- Missing data:
- A dependency fails or is slow:
- The same request arrives twice:
- Two requests arrive at once:

## How we will test it
The tests to be written, including failure cases.

## Rollout and rollback
How it is released, and the exact steps to undo it.

## Open questions
Anything not yet decided, and who decides.
```

!!! note "Where the spec template lives"
    The spec template is `templates/SPEC.md` in the central repository; `keystone sync` does not copy it into team repositories. Keep a copy at `templates/SPEC.md` in your repository (the path the `write-spec` skill names) or paste it from this page.

Mark a spec **critical** when the change touches payments, authentication or customer data, so it gets a second reviewer. No implementation code and no customer data in a spec.

## The PR template

`keystone sync` writes it to the path your `scm` expects (for GitHub, `.github/PULL_REQUEST_TEMPLATE.md`):

```markdown title="PULL_REQUEST_TEMPLATE.md"
## What
<!-- Two or three sentences in plain words. -->

## Why
<!-- Ticket and spec links. -->

## Risk
<!-- What could break, who would notice, how soon. -->

## Rollback
<!-- Exact steps. Say if a data migration makes this harder. -->

## Test evidence
<!-- Commands run and their real results. Write "not run" where true. -->

## AI use
<!-- Which parts were generated, and what you checked by hand. -->

## Reuse
<!-- What you searched for before writing new code. -->

## Assumptions
<!-- Anything you assumed that nobody confirmed. -->

## Author checklist
- [ ] I can explain every line of this change.
- [ ] I ran the review-my-code skill and fixed the blocking items.
- [ ] The change does only what the ticket asks.
```

## What the gate checks (G10)

`pr_hygiene.py --require-template` fails when any of **What, Why, Risk, Rollback, Test evidence, AI use, Reuse, Assumptions** is missing or empty. HTML comments do not count as text, so the hints alone fail. Write `none` with a reason if a section does not apply (CORE-024).

It also counts changed lines, leaving out lockfiles and generated files: above **400** it warns, above **800** it fails (CORE-016). Split larger work.

## Good PR habits

- [x] One change per PR; nothing the task did not need (CORE-001).
- [x] *Test evidence* shows real output, never "tests pass" without a run (CORE-015).
- [x] *AI use* says what was generated and what you checked by hand.
- [x] *Reuse* says what you searched for (CORE-002).
- [x] Every assumption listed (CORE-014).
