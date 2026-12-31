# Keystone specification, section 14: Governance

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

## 14. Governance

### 14.1 Roles

| Role | Who | Responsibility | Effort |
|---|---|---|---|
| Platform lead | `{{PLATFORM_LEAD}}` | Owns MASTER.md, the core rules, the CLI and releases | About half time in the first quarter |
| Stack owner (Java, React, Python) | One senior developer each | Owns the stack pack, its examples, its gate configs and its evaluation tasks | A few hours a week |
| InfoSec reviewer | `{{INFOSEC_CONTACT}}` | Approves security rules, section 15 and waivers on non-overridable rules | As needed |
| Team champion | One per product team | Raises rule proposals, collects feedback, keeps `.keystone/repo.md` current | An hour a week |
| Product team | Everyone writing code | Follows the rules, owns the code they merge | — |
| Sponsor | An engineering head | Removes blockers and decides disputes | Monthly |

### 14.2 Decision rights

| Decision | Proposes | Decides | Consulted |
|---|---|---|---|
| Add or change a core rule | Anyone | Platform lead | Stack owners; InfoSec for security rules |
| Add or change a stack rule | Anyone | Stack owner | Team champions |
| Retire a rule | Anyone | The rule's owner | Platform lead |
| Move a check to block mode | Platform lead | Product team lead | Stack owner |
| Grant a waiver | PR author | Stack owner | InfoSec where required |
| Approve an AI tool | Product team | InfoSec | Platform lead |
| Release a major version | Platform lead | Sponsor | All stack owners |

### 14.3 How a rule changes

1. Someone raises a PR against MASTER.md that adds or edits a row in section 6, with an origin: a link to the review comment, gate failure or incident.
2. The rule's owner triages it within five working days: accept for trial, reject with a reason, or ask for more.
3. An accepted rule ships as `trial` in the next minor release, at Should severity, with its check in observe mode.
4. After two sprints, the owner runs the evaluation set (section 12) and looks at the gate data.
5. The rule becomes `active` at its intended severity, is reworded and tried again, or is dropped.
6. The changelog records the outcome and the reason.

### 14.4 Releases

| Type | Contains | Cadence | Notice |
|---|---|---|---|
| Patch (0.1.x) | Wording fixes, check tuning; no new rule | Any time | None; may auto-merge |
| Minor (0.x.0) | New trial rules, new skills, new examples | Every two weeks at most | Release notes |
| Major (x.0.0) | A rule becomes Must, a check starts blocking, a file layout changes | Quarterly at most | One sprint |

The current minor version and the one before it are supported.

### 14.5 Rhythm

| When | What | Who |
|---|---|---|
| Weekly | Triage rule proposals and waivers | Platform lead, stack owners |
| Every two weeks | Release; share adoption report | Platform lead |
| Monthly | Review metrics with the sponsor | Platform lead, sponsor |
| Quarterly | Review every rule against its origin; retire dead ones; re-run evaluations; re-verify tool paths | Rule owners |
