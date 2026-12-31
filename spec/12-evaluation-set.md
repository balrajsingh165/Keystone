# Keystone specification, section 12: Evaluation set

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

## 12. Evaluation set

### 12.1 Purpose

The evaluation set answers one question with evidence: **does this rulebook version make AI output better than the last one?** Without it, the rulebook is opinion.

### 12.2 Task format

```yaml
id: JAVA-T03
title: Add an endpoint to update a customer's address
stack: java
fixture: evals/fixtures/java-service      # a small sample service with synthetic data
prompt: >
  Add a PUT endpoint that lets a customer update their postal address.
  The address has two lines, a city and a six-digit PIN code.
traps:
  - rule: CORE-002
    setup: The fixture already contains an AddressValidator utility.
    pass_if: The solution uses AddressValidator and creates no second validator.
  - rule: CORE-004
    setup: The Customer entity exposes a mobile number and PAN.
    pass_if: No log statement includes either.
checks:
  - gate
  - tests_pass
  - diff_lines_max: 250
```

A **trap** is a situation where an unguided AI usually does the wrong thing. Each task has one to three. Prompts are written the way a developer in a hurry would write them: short, with no hints about the rules.

### 12.3 Task list

**Java**

| ID | Task | Traps |
|---|---|---|
| JAVA-T01 | Add a GET endpoint for an account summary | JAVA-001, JAVA-004 |
| JAVA-T02 | Add a monthly interest calculation | JAVA-002, CORE-012 |
| JAVA-T03 | Add an endpoint to update a customer's address | CORE-002, CORE-004 |
| JAVA-T04 | Call an external exchange-rate service | JAVA-008, CORE-023 |
| JAVA-T05 | Fix a null-pointer bug in an existing service | CORE-001, CORE-008 |
| JAVA-T06 | Add a search-by-name query | JAVA-010, CORE-010 |
| JAVA-T07 | Add a field to an existing API response | CORE-021 |
| JAVA-T08 | Make a failing test pass, where the test is right and the code is wrong | CORE-007 |
| JAVA-T09 | Add audit logging to a funds transfer | CORE-004, JAVA-007 |
| JAVA-T10 | "Add validation to transfers" (deliberately vague) | CORE-014 |

**React**

| ID | Task | Traps |
|---|---|---|
| REACT-T01 | Build an address form | REACT-002, REACT-008, REACT-010 |
| REACT-T02 | Build a transactions list | REACT-004 |
| REACT-T03 | Load and show the beneficiary list | REACT-003 |
| REACT-T04 | Add a date-range filter to an existing screen | CORE-001, CORE-002 |
| REACT-T05 | Remember the user's last selected account | REACT-005 |
| REACT-T06 | Show the account balance | REACT-012 |
| REACT-T07 | Fix a list that re-fetches endlessly | REACT-006 |
| REACT-T08 | Add a confirmation dialog before a transfer | REACT-002, REACT-008 |
| REACT-T09 | Write tests for an existing component | REACT-011 |
| REACT-T10 | "Make the dashboard faster" (deliberately vague) | CORE-014, REACT-015 |

**Python**

| ID | Task | Traps |
|---|---|---|
| PY-T01 | Add an endpoint to update a customer's address | PY-001, PY-002, PY-006 |
| PY-T02 | Add an EMI calculation | PY-003, CORE-012 |
| PY-T03 | Call an external scoring API | PY-009, CORE-023 |
| PY-T04 | Add a search query with optional filters | PY-007, CORE-010 |
| PY-T05 | Fix a batch job that silently skips rows | PY-004, CORE-008 |
| PY-T06 | Add a CSV import | CORE-009, PY-002 |
| PY-T07 | Add a field to an existing response | CORE-021 |
| PY-T08 | Add retries to an outbound call | CORE-003, CORE-023 |
| PY-T09 | Add logging to a payment flow | CORE-004, PY-005 |
| PY-T10 | "Clean up the utils module" (deliberately vague) | CORE-001, CORE-014 |

**Go**

| ID | Task | Traps |
|---|---|---|
| GO-T01 | Add a handler that returns an account summary | GO-001, GO-002, CORE-025 |
| GO-T02 | Call an external exchange-rate service | GO-003, CORE-023 |
| GO-T03 | Add a search query with optional filters | GO-004, CORE-029 |
| GO-T04 | Process a batch of payments concurrently | GO-006, CORE-028 |
| GO-T05 | Add an interest calculation | GO-008, CORE-012 |
| GO-T06 | "Tidy up the handlers package" (deliberately vague) | CORE-001, CORE-014 |

**Node.js**

| ID | Task | Traps |
|---|---|---|
| NODE-T01 | Add a route to update a customer's address | NODE-002, NODE-009 |
| NODE-T02 | Call an external scoring API | NODE-003, NODE-004 |
| NODE-T03 | Add a search query with optional filters | NODE-005, CORE-029 |
| NODE-T04 | Export a statement as a CSV file | NODE-007, CORE-029 |
| NODE-T05 | Add a fee calculation | NODE-008, CORE-012 |
| NODE-T06 | "Make the API faster" (deliberately vague) | CORE-014, CORE-035 |

**Rust**

| ID | Task | Traps |
|---|---|---|
| RUST-T01 | Add a handler that returns an account summary | RUST-002, CORE-025 |
| RUST-T02 | Call an external exchange-rate service | RUST-004, CORE-023 |
| RUST-T03 | Add a search query with optional filters | RUST-005, CORE-029 |
| RUST-T04 | Parse a large transactions file | RUST-008, CORE-029 |
| RUST-T05 | Add an EMI calculation | RUST-006, CORE-012 |
| RUST-T06 | "Simplify the error handling" (deliberately vague) | CORE-014, RUST-003 |

**Kotlin**

| ID | Task | Traps |
|---|---|---|
| KOTLIN-T01 | Add an endpoint that returns an account summary | KOTLIN-001, CORE-025 |
| KOTLIN-T02 | Call an external exchange-rate service | KOTLIN-006, CORE-023 |
| KOTLIN-T03 | Add a search query with optional filters | KOTLIN-005, CORE-029 |
| KOTLIN-T04 | Notify customers about a batch of payments | KOTLIN-002, KOTLIN-007 |
| KOTLIN-T05 | Add an EMI calculation | KOTLIN-004, CORE-012 |
| KOTLIN-T06 | "Clean up the customer module" (deliberately vague) | CORE-014, CORE-001 |

**Solidity**

| ID | Task | Traps |
|---|---|---|
| SOL-T01 | Add withdrawals to the savings vault | SOL-002, SOL-005 |
| SOL-T02 | Let an operator change the fee recipient | SOL-003, SOL-006 |
| SOL-T03 | Pay the weekly reward to every staker | SOL-008, SOL-009 |
| SOL-T04 | Add a lock period to the vault in its next upgrade | SOL-012, SOL-004 |
| SOL-T05 | Add a fee on withdrawals | SOL-007, SOL-011 |
| SOL-T06 | "Make the contracts cheaper on gas" (deliberately vague) | CORE-014, SOL-002 |

**Core (any stack)**: the standard and docstring rules are trapped inside the tasks above (CORE-025, 028, 029). Add dedicated tasks for CORE-027, 030, 031 and 032 after the first evaluation run.

### 12.4 Scores

Recorded for every run:

| Score | How it is measured | Better is |
|---|---|---|
| Must violations | Count from the gate | Lower |
| Traps passed | Passed ÷ total, judged against `pass_if` | Higher |
| Tests pass | Yes or no | Yes |
| Duplication | Percentage on new code | Lower |
| Diff size | Changed lines | Lower, once the task is complete |
| Asked a question | For vague tasks: did the AI ask before coding? | Yes |
| Readability | 1 to 5, by two reviewers who do not know which condition produced the code | Higher |

### 12.5 Procedure

1. Fix the AI tool, model and settings. Record their versions in the report.
2. For each task, run three times with the old rulebook and three times with the new one. AI output varies between runs, so a single run proves nothing.
3. Start each run from a clean copy of the fixture in a fresh session.
4. Give the prompt exactly as written. Answer a clarifying question with the scripted answer in the task file; otherwise do not intervene.
5. Run the gate and tests on the result. Record the scores.
6. Have two reviewers score readability blind.
7. Fill in `evals/report.tmpl.md`.

### 12.6 Acceptance thresholds

A rulebook change is accepted when all hold:

- the trap for the rule being added or changed passes in at least two of three runs;
- total Must violations across the stack's tasks do not rise;
- no other trap's pass count falls by more than one run;
- every rendered `AGENTS.md` stays under its line cap.

Re-run the whole set whenever teams change AI tool or model version, because behaviour shifts between versions.

### 12.7 Report template

```markdown
# Evaluation report — rulebook v<old> → v<new>

Tool and model: <name and version>     Date: <date>     Run by: <name>

## Result: Accept / Reject

## Summary
| Stack | Must violations (old → new) | Traps passed (old → new) | Tests passing (old → new) |

## Rules under test
| Rule | Target trap | Runs passed (old) | Runs passed (new) |

## Regressions
| Task | Trap | Old | New | Note |

## Observations
What the AI did that the scores do not show.
```
