# Evaluation set and fixtures

<p class="lead">The evaluation set answers one question with evidence: <strong>does this rulebook version make AI output better than the last one?</strong> Without it, the rulebook is opinion.</p>

## What is in `evals/`

| Path | Content |
|---|---|
| `evals/tasks/<stack>/*.yaml` | 48 tasks: 10 each for Java, React and Python; 6 each for Go, Node.js and Rust |
| `evals/fixtures/<name>/` | Six small sample projects with synthetic data: `java-service`, `react-app`, `python-service`, `go-service`, `node-service`, `rust-service`. Each README maps every task to the code that sets up its traps |
| `evals/run.md` | The runbook |
| `evals/report.tmpl.md` | The report to fill in after a run |

!!! warning "Fixtures are flawed on purpose"
    The fixtures contain planted problems, such as a discarded error or a context-free query, so an AI that copies the local pattern falls into the trap. Score each run only on what its diff adds.

## Task format

```yaml title="evals/tasks/java/JAVA-T03.yaml (shape)"
id: JAVA-T03
title: Add an endpoint to update a customer's address
stack: java
fixture: evals/fixtures/java-service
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

A **trap** is a situation where an unguided AI usually does the wrong thing; each task has one to three. Prompts are written the way a developer in a hurry would write them: short, with no hints about the rules. Where a clarifying question is likely, the task carries a `scripted_answer`. The rules catalogue lists, for every rule, the tasks that trap it.

## Procedure

1. Fix the AI tool, model and settings. Record their versions in the report.
2. For each task, run three times with the old rulebook and three times with the new one. AI output varies between runs, so one run proves nothing.
3. Start each run from a clean copy of the fixture in a fresh session.
4. Give the prompt exactly as written. Answer a clarifying question with the scripted answer; otherwise do not intervene.
5. Run the gate and tests on the result. Record the scores.
6. Have two reviewers score readability blind.
7. Fill in `evals/report.tmpl.md`.

## Scores

| Score | How it is measured | Better is |
|---|---|---|
| Must violations | Count from the gate | Lower |
| Traps passed | Passed ÷ total, judged against `pass_if` | Higher |
| Tests pass | Yes or no | Yes |
| Duplication | Percentage on new code | Lower |
| Diff size | Changed lines | Lower, once the task is complete |
| Asked a question | For vague tasks: did the AI ask before coding? | Yes |
| Readability | 1 to 5, by two blind reviewers | Higher |

## Acceptance thresholds

A rulebook change is accepted when all hold:

- [x] the trap for the rule being added or changed passes in at least two of three runs;
- [x] total Must violations across the stack's tasks do not rise;
- [x] no other trap's pass count falls by more than one run;
- [x] every rendered `AGENTS.md` stays under its line cap.

Re-run the whole set whenever teams change AI tool or model version, because behaviour shifts between versions.

## Report template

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
