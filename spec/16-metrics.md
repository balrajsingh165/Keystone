# Keystone specification, section 16: Metrics

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

## 16. Metrics

### 16.1 Rules for measuring

- Take a baseline for two to four weeks in observe mode before changing anything.
- Report per repository and per team. Never per person.
- Publish the numbers to the teams they describe.
- Compare a team with its own past, not with other teams.

### 16.2 Outcome metrics

| Metric | Definition | Source |
|---|---|---|
| Escaped defects | Production defects traced to a merged PR, per 100 PRs | Incident and defect tracker |
| Time to find cause | From incident opened to cause identified, median | Incident tracker |
| Change failure rate | Deployments needing a fix or rollback ÷ all deployments | Deployment tool |
| Early rework | Lines changed again within 30 days of merge ÷ lines merged | Git history |
| Duplication on new code | Duplicated lines ÷ new lines | `{{STATIC_ANALYSIS}}` |
| Must violations per PR | Gate findings at first push ÷ PRs | Gate |
| Review time | From PR opened to approved, median | `{{SCM}}` |
| PR size | Changed lines, median | `{{SCM}}` |

### 16.3 Adoption metrics

| Metric | Definition | Source |
|---|---|---|
| Repositories adopted | With a passing `keystone check` on the default branch | `keystone status` |
| On current version | Adopted repositories on the latest minor ÷ adopted | `keystone status` |
| Checks in block mode | Per repository | Gate config |
| PRs with a spec | Non-trivial PRs linking a spec ÷ non-trivial PRs | PR template |
| Open waivers | Count and age | Gate |

### 16.4 Rulebook health metrics

| Metric | Definition | Action when bad |
|---|---|---|
| Rules per layer | Count against the cap | Retire before adding |
| Rules without an origin | Count | Fill in or retire |
| Check false-positive rate | Findings waived or dismissed ÷ findings | Tune the check or return it to warn |
| Waivers per rule | Count per quarter | Review the rule above five |
| Evaluation score | Traps passed across all tasks | Investigate any fall |
| Rule proposal turnaround | Days from proposal to decision | Keep under five working days |

### 16.5 What not to measure

- Percentage of code written by AI.
- Lines of code produced.
- Number of prompts or AI sessions per developer.

None of these says anything about quality, and each invites gaming.
