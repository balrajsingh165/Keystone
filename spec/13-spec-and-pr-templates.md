# Keystone specification, section 13: Spec and PR templates

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

## 13. Spec and PR templates

### 13.1 `templates/SPEC.md`

```markdown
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

### 13.2 `templates/PULL_REQUEST_TEMPLATE.md`

```markdown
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

The first checklist line is the control for "nobody understands the code". For changes on a critical path, the reviewer asks the author to walk through the change before approving. An author who cannot explain it does not merge it.
