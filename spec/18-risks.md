# Keystone specification, section 18: Risk register

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

## 18. Risk register

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| 1 | The rulebook grows until the AI stops following it | High | High | Caps per layer; replace-to-add; quarterly review; 220-line limit |
| 2 | The AI ignores a written rule | Certain, sometimes | Medium | Every Must rule has a pipeline check |
| 3 | Checks produce false positives and teams lose trust | High | High | Observe then warn then block per check; 10% threshold; fast tuning |
| 4 | Teams see it as policing and route around it | Medium | High | Volunteers first; per-team metrics only; credit for proposals; visible sponsor |
| 5 | The gate slows the pipeline | Medium | Medium | Diff-only checks; run stages in parallel; time budget per stage |
| 6 | Rules go stale as frameworks and tools change | Medium | Medium | `review_by` dates enforced by `keystone lint`; quarterly review |
| 7 | An AI tool changes how it reads files | High | Low | Paths isolated in `targets.yaml`; verified each minor release |
| 8 | A model update changes behaviour | High | Medium | Re-run the evaluation set on every tool or model change |
| 9 | Someone tampers with an instruction file or skill | Low | High | CODEOWNERS review of the generated paths; `keystone check` re-renders every file and fails on any difference; content hashes catch accidental edits only |
| 10 | Legacy repositories fail every check | High | Medium | New-code-only policy; architecture baselines |
| 11 | The platform lead becomes a bottleneck | Medium | Medium | Stack owners decide stack rules; five-day triage limit |
| 12 | Developers paste data into prompts despite the rule | Medium | High | Approved tools with data controls; training; incident process |
| 13 | Specs and PR templates are filled with AI boilerplate nobody read | High | Medium | Walk-through on critical paths; reviewers reject unexplained changes |
| 14 | Metrics are gamed | Medium | Low | No per-person metrics; no volume metrics |
| 15 | The assumptions in section 1 are wrong | Medium | Medium | Phase 0 confirms every *(assumption)* before regeneration |
| 16 | Teams skip rule groups or gate stages to avoid friction | Medium | High | Skips need a reason; shown in `check` and the adoption report; sponsor reviews monthly; security controls cannot be skipped |
| 17 | The docstring index goes stale or is too large to help | Medium | Medium | `check` fails on a stale index; `index.exclude` trims generated and vendored code |
| 18 | The standard rules feel too strict for some code (for example parsers that recurse) | Medium | Low | Waiver per PR (section 11.6), or skip the `standard` group with a reason |
