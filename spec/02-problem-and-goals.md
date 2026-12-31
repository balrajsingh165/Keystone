# Keystone specification, section 2: Problem, goals and non-goals

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

## 2. Problem, goals and non-goals

### 2.1 Problem

Every team uses AI to write code, and no team controls what the AI writes.

| Symptom | Cause |
|---|---|
| Each developer's AI output has a different style | No shared instructions; every prompt is personal |
| The AI rebuilds things that already exist | It is never told to search first or where shared code lives |
| The AI reads large parts of the codebase and still guesses | No short, reliable description of the project |
| Nobody understands the merged code | Review effort did not grow with generation speed |
| When something breaks, nobody knows where to look | Errors are swallowed, logs are inconsistent, changes are large and unexplained |
| No standard can be enforced | Standards live in people's heads, not in files or checks |

This is an industry-wide pattern, not a local failing. A published 2026 study of 623 million code changes from 2023 to 2026 reported block duplication up 81% on 2023 and a 47% rise in code that catches errors without evaluating the cause. Check these figures against the study before using them in a pitch.

### 2.2 Goals

1. Every AI coding session in every repository starts from the same written standards.
2. The standards that matter most are enforced by a machine, so neither a person nor an AI can skip them.
3. A new rule can reach every repository within one sprint.
4. Every rule can be traced to the incident or review comment that caused it.
5. The effect of the rulebook is measured with before-and-after numbers.
6. Code is simple, bounded and readable, held to the Keystone standard.
7. An AI understands a repository from its docstring index, without reading the whole codebase.
8. It works for any repository: a full pack for each main stack and a generic pack for everything else.

### 2.3 Non-goals

- Choosing or replacing the AI coding tools. The platform works with whatever is approved.
- Measuring individual developers. Metrics are per repository and per team.
- Fixing legacy code. The pattern, duplication, docstring, contract and dependency-list checks apply to new and changed code only; lint, tests and the vulnerability check cover the whole repository.
- Replacing human review. A human approves every merge.
- Tracking "percentage of code written by AI". It says nothing about quality.

### 2.4 Success criteria for the pilot

The pilot succeeds if, across the three pilot repositories and against their own baseline:

- Must-rule violations per PR fall by at least half;
- duplication on new code stays under `MAX_NEW_CODE_DUPLICATION`;
- median review time does not rise;
- at least two of the three teams ask to keep it.

These targets are proposals. Calibrate them after the baseline weeks.
