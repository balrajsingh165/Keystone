# Labelled code for measuring the code checks

Each file holds one case. The name gives the label: `vuln_<class>_...` (or `Vuln<Class>...`) holds that weakness, `safe_...` holds none. A vulnerable file counts as found when `keystone scan` reports that weakness in it; a safe file counts as wrongly reported when the scan reports anything in it. `tests/test_code_corpus.py` runs the sets on every test run.

These files are test data. Many are insecure on purpose: do not copy from them.

## What the figures mean

| Set | Files | How it was used | Found before | Found on first run | Found now | Reports that were right, first run |
|---|---|---|---|---|---|---|
| 1 | 111 | Read while the checks were improved | 56% | 56% | 98% | 73% |
| 2 | 72 | Scored once, then read and used | 45% | 60% | 100% | 76% |
| 3 | 72 | Scored once, then read and used | 43% | 60% | 100% | 81% |
| 4 | 72 | Scored once and never used | 31% | 60% | 60% | 78% |

"Found before" is the release before this work. "Found on first run" is the score the first time the set was scanned, before anyone had read its misses.

Read the table this way:

- **Set 4 is the honest figure.** On code written without the checks in mind, they find about 6 in 10 weaknesses, and about 8 in 10 reports are right. Sets 2 and 3 gave the same 60% on their first run.
- **Sets 1 to 3 only guard against regressions.** Their high scores come from fixing the cases in them, so they say little about other code.
- Every set was written for Keystone, by its maintainers or by a writer who was not shown the checks. None is a public benchmark, and each case is one short file, which is easier than a real code base where a value crosses files.

## Rules for changing this folder

- Do not fix a miss in set 4 by reading the file and adding its exact pattern. If the checks improve for other reasons and a set 4 case starts passing, remove it from the list in the test.
- To measure a later round of work, add a new set written by someone who has not seen the checks, score it once, and record that first score here before reading it.
