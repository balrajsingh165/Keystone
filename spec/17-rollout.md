# Keystone specification, section 17: Rollout plan

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

## 17. Rollout plan

### 17.1 Phase 0 — Prepare (weeks 1–2)

| Activity | Output |
|---|---|
| Fill in section 1; get `AI_TOOLS`, `SCM` and `CI` confirmed | No Required parameter is TBD |
| Name the platform lead, three stack owners and the InfoSec reviewer | Section 14.1 complete |
| Collect 30–50 repeated review comments and recent production bugs from three teams, with customer data and internal details removed | Origins for the rules in section 6; rules with no match are cut |
| InfoSec reviews section 15 and the security rules | Written sign-off |
| Choose three pilot repositories, one per stack | See 17.5 |
| Regenerate the central repository from this file | Section 20 checklist passes |

**Exit:** the central repository builds, `keystone lint` passes, three pilot teams have agreed.

### 17.2 Phase 1 — Pilot (weeks 3–8)

| Weeks | Activity |
|---|---|
| 3–4 | Run `keystone init` and `sync` in the three repositories. Gate in observe mode. Record the baseline. Run the evaluation set with and without the rulebook. |
| 5–6 | Move tuned checks to warn. Train the three teams (17.6). Ship `review-my-code`, `write-spec` and `explain-change`. Collect feedback weekly. |
| 7–8 | Move agreed checks to block. Ship the three create skills. Measure against the baseline. Write the pilot report. |

**Exit:** the success criteria in section 2.4 are met, or the reasons they were not are understood and a revised plan exists.

### 17.3 Phase 2 — Expand (weeks 9–16)

- Present the pilot numbers to engineering leadership.
- Onboard about ten more teams, in two waves of five.
- Each new repository spends two weeks in observe, then warn, then block per check.
- Automate update PRs with `keystone propose`.
- Start the fortnightly release rhythm and the champion network.
- Ship `debug-issue`.

**Exit:** thirteen or more repositories adopted; at least 80% on the current version; no check with a false-positive rate above 10% in block mode.

### 17.4 Phase 3 — Standard (from week 17)

- A new repository gets the rulebook at creation.
- The gate is part of the standard pipeline template.
- Quarterly rule review begins.
- Work on the roadmap in section 19 starts.

### 17.5 Choosing pilot repositories

Pick repositories that are:

- actively developed, with at least ten PRs a week, so data arrives quickly;
- owned by a team that volunteered;
- not the most critical system in the bank, and not a throwaway;
- already running tests in a pipeline;
- one per stack.

### 17.6 Training

One 45-minute session per team, then a one-page reference.

| Minutes | Topic |
|---|---|
| 5 | Why: the team's own baseline numbers |
| 10 | What changed in the repository: the files and what each does |
| 10 | Live demo: the same task with and without the rulebook |
| 10 | The skills: `write-spec` → code → `review-my-code` → `explain-change` |
| 5 | What the gate checks and how to read a failure |
| 5 | How to propose a rule or ask for a waiver |

### 17.7 Communication

- Announce what will block and when, at least one sprint ahead.
- Every gate failure message says why the rule exists and how to fix it.
- Publish release notes in plain language.
- Keep one channel for questions, answered within a working day.
- Credit the team that proposed each accepted rule.
