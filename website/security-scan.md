# Security scan

`keystone scan` checks a repository for security problems and writes a report a developer can fix from and an auditor can file. It runs entirely on your machine: no code, dependency list or finding is sent anywhere.

```bash
keystone scan
```

```text
CRITICAL KS-SECRET-001  config/settings.py:12  AWS access key in source
HIGH     KS-PY-004      app/orders.py:41  SQL query built from strings
HIGH     GHSA-xxxx-xxxx  package-lock.json:210  lodash 4.17.20 has a known vulnerability
3 finding(s): 1 critical, 2 high, 0 medium, 0 low. 412 files, 318 dependencies scanned.
Report: keystone-report/keystone-scan.pdf
Report: keystone-report/keystone-scan.html
Report: keystone-report/keystone-scan.sarif
```

## What it checks

| Check | Finds |
|---|---|
| Code | SQL, command and code injection, unsafe deserialisation, weak hashing and ciphers, disabled certificate checks, cross-site scripting sinks, open redirects and missing timeouts in Python, JavaScript and TypeScript, Java, Kotlin, Go and C#; rules for PHP, Ruby, C and C++, Rust, Swift, Scala, Dart, shell and PowerShell; general rules for every other language; in Solidity, `tx.origin` checks, `delegatecall`, unpinned compiler versions, unchecked low-level calls, `selfdestruct` and randomness from block values |
| Secrets | Cloud, code-hosting, package-registry, payment, mail, chat and model-service keys; private keys; JWTs; passwords in URLs, connection strings, request headers, XML settings, shell and container files, command lines and call arguments; hard-coded credentials in any text file, lockfiles included; unquoted passwords in `.env`, `.properties`, INI and YAML files. Values are masked in every report |
| Dependencies | Packages with a published vulnerability, read from lockfiles and manifests for npm, Python, Go, Rust, Java, Ruby, PHP and .NET |

Every finding has a rule, a CWE and an OWASP category, the code around the line with the line itself highlighted, why it matters, how to fix it and a safer code example. Dependency findings name the installed version, the first fixed version and the command that upgrades it.

## Reports

| Format | Use |
|---|---|
| PDF | Audit evidence: cover with the overall rating, executive summary, findings index with page numbers, one section per finding, method appendix |
| HTML | The same report in one self-contained file, with filters by severity and check |
| SARIF | Code-scanning dashboards and pull request annotations |
| JSON | Your own reporting |

Choose them with `--format pdf,html,sarif,json` and the folder with `--out`.

## The vulnerability database

The dependency check uses a local database of advisories in the open OSV format. Load it once, then refresh it as often as your policy asks:

=== "Machine with internet access"

    ```bash
    keystone vulndb update
    ```

    This downloads the public advisory archive for each ecosystem. It sends nothing about your code.

=== "Machine without internet access"

    Download the archives on another machine, for example `npm/all.zip` and `PyPI/all.zip` from the OSV public bucket, copy them across, then:

    ```bash
    keystone vulndb import npm-all.zip PyPI-all.zip
    ```

`keystone vulndb status` shows how many advisories the database holds and when it was updated. The database lives in `~/.keystone/vulndb.sqlite`; point elsewhere with `--db` or `KEYSTONE_VULNDB`, for example to a shared read-only copy.

Without a database the dependency check is skipped and the report says so. A database older than 30 days is noted in the report; refresh it with `keystone vulndb update` or a new import.

## In CI

```bash
keystone scan --format sarif,pdf --fail-on high
```

The run exits 1 when a finding is high or critical. Use `--fail-on critical` to start softer, or `none` to report only.

To adopt the scan on an existing codebase without fixing everything first, accept today's findings once:

```bash
keystone scan --update-baseline
```

This writes `.keystone/scan-baseline.json`. Commit it. Later scans report only new findings and say how many the baseline accepted. Fingerprints survive code moving to another line.

## Options

| Option | Default | Meaning |
|---|---|---|
| `--format` | `pdf,html,sarif` | Report formats: `pdf`, `html`, `sarif`, `json` |
| `--out` | `keystone-report` | Report folder; always left out of the scan |
| `--fail-on` | `high` | Exit 1 at this severity or worse: `critical`, `high`, `medium`, `low`, `info`, `none` |
| `--checks` | `code,secret,dependency` | Which checks to run |
| `--exclude` | | Glob of paths to skip, repeatable, for example `--exclude "tests/fixtures/*"` |
| `--db` | `~/.keystone/vulndb.sqlite` | Vulnerability database file |
| `--changed-since REF` | | Scan only the files changed since a git ref, and check each commit after it for secrets a later commit removed. The report says Incomplete, because the rest of the repository was not read |
| `--import-sarif FILE` | | Add the findings in a SARIF file written by another tool. Repeatable |
| `--update-baseline` | | Accept every current finding |

## Findings from other tools

Keystone's own rules are a first screen. When your team also runs a deeper analyser, a secret scanner or a dependency scanner, write its results as SARIF and hand the file to the scan:

```bash
keystone scan --import-sarif analyser.sarif --import-sarif secrets.sarif
```

Those findings appear in the same PDF, HTML, SARIF and JSON reports, under the other tool's name and rule ID. Lines shown from your code are masked like every other line, the baseline and `--fail-on` apply to them, and results the other tool marked as suppressed are left out. Keystone only reads the file: it starts no tool and sends nothing anywhere. A file that cannot be read makes the result Incomplete.

## Coverage and limits

Know what a clean report does and does not prove:

- **Files.** In a git repository the scan covers the files git tracks or would track. Files git tracks inside dependency or build folders, or inside a folder named for a library copied into the repository (`third_party`, `site-packages`, `forge-std`, `openzeppelin` and the like), get the secret check only; outside git the dependency and build folders are left out. When the folder is a git repository but git will not list it, for example because another user owns it, the folder is read directly, so files git ignores such as `.env` are scanned too, and the report says so. Binary files and files over 1 MB are left out; lockfiles and manifests are read up to 64 MB. Minified files get the secret check but not the code rules. The report's appendix lists every file left out or covered in part, how many files an `--exclude` pattern removed, each lockfile that could not be read, each package ecosystem the database has no advisories for, and how deeply each programming language was checked. The overall rating is never Clean when any of these apply or the baseline hid findings.
- **Code rules and data flow.** Line rules find a dangerous call on the line where it is written; comments and Python docstrings are not read. Data-flow checks then follow user input (request parameters, form fields, route parameters, command-line arguments) through assignments, string building and calls to functions in the same file, to SQL queries, shell commands, `eval`, file paths, outbound URLs, templates, HTML and redirects, and say on which line the input entered. Conversions such as `int()` or `parseInt` end a flow, and bound query parameters are never reported. A flow that starts at a command-line argument is rated low, because the person who runs the program chose the value; it matters only when another program passes untrusted values in. Input is also followed into a helper or a method of another class in the same file, through a field, a list or a string builder, and out of a block that sets a value. A value that was checked against a list or a pattern, looked up in a fixed table, checked to stay under a folder, or passed to a check function whose name says what it tests (`isPrivateHost`, `is_allowed_url`) is no longer treated as input. Keystone does not read what such a function does, so review it. Flows are followed within one file, not across files, so keep code review for values passed between modules. Python is read with a full parser; JavaScript and TypeScript, Java, Kotlin, Go and C# one statement per line. Only the libraries the checks know are covered: a query, a request or a file call made through a library they do not know is not reported. On labelled test code that the checks were not tuned on, they found 60% of the weaknesses (31% in 0.5.0) and 78% of their reports were right; on the three sets used while improving them they find 98 to 100%, which shows only that those cases do not regress. All four sets were written for Keystone and each case is one short file, so expect less on a real code base. The scan was also run over 144 working repositories (20,791 files) with no failures; reading its reports removed 58% of the findings as false alarms, and the shapes behind them are now test cases. That run measures noise only: nobody has labelled what those repositories really contain, so it says nothing about what was missed. In Solidity, each function is also read as a whole to find records updated after value is sent and call results that are stored but never checked. The floating compiler version rule (KS-SOL-003) is not applied to Solidity test and deploy-script files. Solidity, PHP, Ruby, C, C++, Objective-C, Rust, Swift, Scala, Groovy, Dart, shell, PowerShell, Vue and Svelte get line rules but no data-flow checks. Perl, Lua, R, Julia, Elixir, Erlang, Haskell, Clojure, F#, Visual Basic, OCaml, Zig, Nim and Crystal get the general rules only: weak hashes and ciphers, disabled certificate checks, unsafe deserialisation, world-writable files, and SQL or shell commands built from values. SQL, Terraform, Vyper, Move and Cairo files get the secret check only. The report's Languages table gives the depth for each language found, and a scan is not Clean when a language got only the general rules or the secret check.
- **Secrets.** Known key formats are found in any file. Generic passwords are found when quoted, and also unquoted in configuration files. A known key format keeps its rating everywhere. In a test file or a document (`.md`, `.rst`, `.txt`), a generic password that holds a readable word or is short is taken as a made-up example and not reported; one that looks issued by a system (long, with no word in it) is reported, rated medium in a test file. Placeholders, `.env.example` files, environment lookups, variable names, validation rules, decimal numbers, public contract addresses, the published default account keys of local development chains and translated labels are not reported, and neither is a word or a name made of words under a key named `token` or `key`, which is a label and not an issued value. A real password that reads like a word, written in a test or a document, is therefore missed: keep real credentials out of both. A password split over two lines is not found. The test suite holds the check to a labelled set of 100 made-up secrets and 79 look-alikes: it finds 99 and reports none of the look-alikes. The set was written by the Keystone maintainers, so treat the figures as a floor that cannot regress, not as a benchmark.
- **Baseline.** `--update-baseline` never accepts a secret, and a baseline file that lists one is ignored for it: a leaked secret is removed and rotated, not waived. A code finding in a test file is rated one level lower than in application code.
- **Other scripts in the PDF.** Cyrillic, Greek, Arabic, Hebrew, Chinese, Japanese, Korean and other text is drawn with a TrueType font found on the machine, embedding only the glyphs used. On a server with no such fonts, point `KEYSTONE_PDF_FONT` at a `.ttf` or `.ttc` file (several files separated by `:` on Linux and macOS, `;` on Windows). Indic conjuncts are not formed.
- **Dependencies.** Only exact versions are matched: lockfiles, and manifests with pinned versions. Maven versions inherited from a parent POM or a BOM are not resolved. Known malicious packages are always critical; withdrawn advisories are not reported.
- **Releases.** The executables are not code-signed yet. Check every download against `SHA256SUMS`, as the installers do.
