# Keystone specification, section 5: Rule model

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

## 5. Rule model

### 5.1 Rule schema

Every rule is one YAML entry. `tools/keystone lint` rejects a rule that breaks the schema.

```yaml
- id: CORE-004                      # required, unique, never reused
  title: No customer identifiers in logs
  severity: must                    # must | should | guide
  text: >                           # required; the exact words shown to the AI
    Never log, print or put in an error message any customer identifier:
    PAN, Aadhaar, account number, card number, CVV, OTP, mobile number,
    email or date of birth. Log the internal reference or a masked value.
  why: >                            # required; one or two sentences
    Logs are widely readable and long-lived; identifiers in logs are a
    data exposure.
  origin: "TBD: incident or review reference"   # required
  owner: infosec                    # required; a role from section 14.1
  overridable: false                # required; false for all security rules
  enforcement:                      # required for must
    - type: semgrep
      ref: gate/semgrep/core-004-no-pii-in-logs.yaml
  ai: include                       # include (default) | gate-only; see section 5.7
  group: base                       # base | standard | docstrings | readability | performance; used by skip flags
  applies_to: [java, react, python, go, node, rust, kotlin, solidity, generic] # required
  status: active                    # proposed | trial | active | retired
  since: 0.1.0
  review_by: 2027-03-31
```

### 5.2 Severities

| Severity | Meaning | How it is enforced | Shown to the AI as |
|---|---|---|---|
| **Must** | Breaking it blocks the merge | A pipeline check, or a named control owner where no repository check is possible | "MUST" under a "Non-negotiable" heading, listed first |
| **Should** | Strong default; a deviation needs a reason in the PR | Human reviewer and the `review-my-code` skill; linter warning where one exists | "SHOULD" |
| **Guide** | A preference | Golden examples only | Not listed as text; conveyed by examples |

### 5.3 Layers and precedence

| Layer | File | Cap | Who can change it |
|---|---|---|---|
| 1. Bank-wide core | `rules/core.yaml` | `MAX_CORE_RULES` rules | Platform lead, with InfoSec for security rules |
| 2. Stack pack | `rules/<stack>.yaml` | `MAX_STACK_RULES` rules | Stack owner |
| 3. Repository | `.keystone/repo.md` | `MAX_REPO_SECTION_LINES` lines | Product team |
| 4. Folder | A nested `AGENTS.md` written by the product team | `MAX_FOLDER_FILE_LINES` lines | Product team |
| Team rules | The org and team files named in `keystone.yaml` `rules`, then `.keystone/rules/team.yaml`; written with `keystone rule` (section 10.17) | The `AGENTS.md` line cap | Org, team and product leads |

Team rules add `TEAM-NNN` rules and may tighten a central Should rule to Must. They never weaken a rule: a later layer cannot make a Must a Should, change a rule with `overridable: false`, or disable anything but an overridable Should.

Precedence, most specific first: folder → repository → stack → core. AI tools apply the instruction file nearest the code being edited.

**Exception:** a rule with `overridable: false` cannot be weakened by any lower layer. The gate enforces it regardless of what any instruction file says, and `keystone check` fails if a repo or folder file contradicts it.

### 5.4 Rule lifecycle

| State | Meaning | Exit condition |
|---|---|---|
| `proposed` | Raised as a PR against MASTER.md with an origin | Stack owner accepts or rejects within 5 working days |
| `trial` | Shipped as Should, with its check in observe mode | Two sprints of data and an evaluation run (section 12) |
| `active` | Shipped at its intended severity | Reviewed every quarter |
| `retired` | Removed from generated files; ID kept in the changelog | — |

### 5.5 Checklist for writing a rule

A rule is accepted only if all are true:

- [ ] It names a specific behaviour, not a quality ("functions under 40 lines", not "clean code").
- [ ] Two reviewers would agree on whether a given diff follows it.
- [ ] It fits in three lines.
- [ ] It states what to do, not only what to avoid.
- [ ] It has a real origin.
- [ ] If Must, it has a check or a named control owner.
- [ ] It does not duplicate another rule.
- [ ] The evaluation set shows it does not make other tasks worse.

### 5.6 Caps

When a layer is at its cap, a new rule must replace an existing one. The proposer names the rule to retire. This is the main defence against rule bloat.

### 5.7 Rules the AI does not need to read

Every line in `AGENTS.md` costs attention. A rule marked `ai: gate-only` stays in its pack, in this catalogue, on the website, in `keystone rule list` and in the gate, but is left out of every AI instruction file. A rule becomes gate-only only when both hold:

1. A gate stage checks it with a tool, so a miss is caught before merge. `keystone lint` refuses `gate-only` on a rule without an automated `enforcement` entry that has a `ref`, and on any rule with `overridable: false`, which the AI must always see.
2. The evaluation set (section 12) shows the model follows it, or the formatter fixes it, without the instruction: the pass rate with the rule left out is no lower than with it.

The first gate-only rules are the "passes the formatter and linter" rules: GO-012, KOTLIN-008, RUST-009 and SOL-010. The lint command in `AGENTS.md` still runs those tools. Re-run the evaluation before marking another rule, and put it back with `ai: include` if the pass rate drops.
