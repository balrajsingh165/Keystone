# Glossary

| Term | Meaning |
|---|---|
| Rulebook | The rules in MASTER.md section 6, as distributed to repositories |
| Rule | One checkable instruction with an ID, severity, owner and origin |
| Severity | Must (blocks the merge), Should (deviation needs a reason), Guide (examples only) |
| Locked rule | A rule with `overridable: false`: no override, skip or local file can weaken it |
| Rule group | `base`, `standard`, `docstrings`, `readability` or `performance`; the unit of `skip.rule_groups` |
| Pack | One rules file: `core` or a stack (`java`, `react`, `python`, `go`, `node`, `rust`) |
| Generic | The stack for any other language: core rules only |
| Skill | A folder with a `SKILL.md` that an AI tool loads on demand to do one kind of task |
| Instruction file | A file an AI tool reads at session start, such as `AGENTS.md` or `CLAUDE.md` |
| Golden example | A small, approved piece of code the AI is told to imitate |
| Generated file | A file written by `keystone sync`, carrying the generated header and a content hash |
| Drift | A generated file that is missing, stale or hand-edited; found by `keystone check` (G1) |
| Docstring index | `.keystone/index.md`: every public unit with its docstring, for the AI to read first |
| Gate | The set of pipeline checks that enforce Must rules (G1–G13) |
| Gate mode | `observe`, `warn`, `block` or `off`, per repository and per stage |
| Skip | A rule group, feature or gate stage switched off with a stated reason |
| Waiver | A time-limited, approved exception for one PR and one rule |
| Trap | A situation in an evaluation task where an unguided AI usually does the wrong thing |
| Origin | The review comment, gate failure or incident that justified a rule |
| New code | Lines added or changed in the PR, as opposed to code already on the default branch |
| Central repository | The Keystone repository holding MASTER.md and everything generated from it |
| Team repository | A product team's repository that has adopted Keystone |
| Registry | `registry.yaml`: every adopted repository, for `propose` and `status` |
| Stack owner | The senior developer responsible for one stack's rules |
| Champion | A product team's contact for the rulebook |
| Platform lead | Owns MASTER.md, the core rules, the CLI and releases |
| Sponsor | An engineering head who removes blockers, decides disputes and reviews skips monthly |
