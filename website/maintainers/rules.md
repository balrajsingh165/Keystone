# Adding or changing a rule

<p class="lead">A rule exists because something went wrong. Every rule has an origin, an owner and a check, and every layer has a cap.</p>

## Lifecycle

```mermaid
stateDiagram-v2
    direction LR
    [*] --> proposed: PR against MASTER.md<br/>with an origin
    proposed --> trial: owner accepts<br/>(within 5 working days)
    proposed --> [*]: rejected with a reason
    trial --> active: two sprints of data<br/>+ evaluation run
    trial --> trial: reworded, tried again
    trial --> retired: dropped
    active --> retired: no longer earns its place
    retired --> [*]
```

| State | Meaning | Rendered as | Exit condition |
|---|---|---|---|
| `proposed` | Raised as a PR against MASTER.md with an origin | never | Owner accepts or rejects within 5 working days |
| `trial` | Shipped as Should, with its check in observe mode | Should | Two sprints of data and an evaluation run |
| `active` | Shipped at its intended severity | its severity | Reviewed every quarter |
| `retired` | Removed from generated files; ID kept in the changelog | never | — |

## How a rule changes

1. Raise a PR against **MASTER.md** that adds or edits a row in section 6, with an origin: a link to the review comment, gate failure or incident.
2. The rule's owner triages it within five working days: accept for trial, reject with a reason, or ask for more.
3. An accepted rule ships as `trial` in the next minor release, at Should severity, with its check in observe mode.
4. After two sprints, the owner runs the [evaluation set](evaluation.md) and looks at the gate data.
5. The rule becomes `active` at its intended severity, is reworded and tried again, or is dropped.
6. The changelog records the outcome and the reason.

| Decision | Proposes | Decides | Consulted |
|---|---|---|---|
| Add or change a core rule | Anyone | Platform lead | Stack owners; InfoSec for security rules |
| Add or change a stack rule | Anyone | Stack owner | Team champions |
| Retire a rule | Anyone | The rule's owner | Platform lead |

## Checklist for a rule

- [ ] It names a specific behaviour, not a quality ("functions under 40 lines", not "clean code").
- [ ] Two reviewers would agree on whether a given diff follows it.
- [ ] It fits in three lines (`lint` wraps at 100 characters, thresholds filled in).
- [ ] It states what to do, not only what to avoid.
- [ ] It has a real origin.
- [ ] If Must, it has a check or a named control owner.
- [ ] It does not duplicate another rule.
- [ ] The evaluation set shows it does not make other tasks worse.

## Caps

| Layer | Cap |
|---|---|
| Core (`rules/core.yaml`) | **35** live rules (`MAX_CORE_RULES`) |
| Each stack pack | **20** live rules (`MAX_STACK_RULES`) |
| `.keystone/repo.md` | 60 lines |
| `AGENTS.md` | under 220 lines |

When a layer is at its cap, a new rule must replace an existing one, and the proposer names the rule to retire. `keystone lint` fails with `rules/<pack>.yaml has <n> rules; the cap is <cap>.` Core has 34 live rules today, so one slot is free.

## Writing the YAML

```yaml
- id: CORE-036                      # next free number; never reuse a retired ID
  severity: should                  # trial rules render as Should anyway
  text: >-                          # exactly what the AI sees; max three lines at 100 chars
    Use `MAX_FUNCTION_LINES` …      # threshold names in backticks are filled in
  why: One or two sentences.
  origin: "https://… link to the review comment or incident"
  owner: platform-lead              # a role from catalogue.yaml
  overridable: true                 # false for every security rule
  enforcement:                      # required for must
    - type: semgrep
      ref: gate/semgrep/core-036-….yaml
  enforced_by: Semgrep
  group: base                       # base | standard | docstrings | readability | performance
  applies_to: [java, react, python, go, node, rust, generic]
  status: trial
  since: 0.3.0
  review_by: '2027-06-30'            # quoted: a bare date is not a string
```

`keystone lint` checks: schema; unique IDs; no reuse of an ID the changelog records as retired; caps; the owner is a role in `catalogue.yaml`; every Must rule has an `enforcement` entry whose `ref` file exists or a `control` with a known owner; `review_by` is not in the past; the text wraps to three lines or fewer.

## Retiring a rule

Set `status: retired`, add `retired_in` and, if any, `replaced_by`. Record it in the changelog ("retired CORE-017"): `lint` reads the changelog and fails if a live rule ever reuses that ID. The [catalogue](../reference/rules/core.md#core-017) shows retired rules with their replacement.

## Skills { #skills }

Skills follow the same process: a PR against MASTER.md section 9, an owner, a quarterly review. Also add the skill to `catalogue.yaml` `skills` with its stacks and owner, or `lint` fails.

## Quarterly review

Every quarter, each owner reviews their rules against their origin, retires dead ones, re-runs the evaluations and re-verifies tool paths in `targets.yaml`. Rules with more than five waivers in a quarter are reviewed first.
