# Central repository layout

<p class="lead">What lives where in the central Keystone repository, and which MASTER.md section each part comes from.</p>

```text
Keystone/
├── MASTER.md                      # the single source of truth
├── README.md, CHANGELOG.md, CODEOWNERS, VERSION
├── registry.yaml                  # adopted repositories, for propose and status
├── schema/
│   ├── rule.schema.json
│   └── keystone-config.schema.json
├── rules/                         # core, java, react, python, go, node, rust
├── templates/
│   ├── AGENTS.md.tmpl, CLAUDE.md.tmpl
│   ├── copilot-instructions.md.tmpl, cursor-rule.mdc.tmpl
│   ├── repo.md                    # starting .keystone/repo.md
│   ├── SPEC.md
│   └── PULL_REQUEST_TEMPLATE.md
├── examples/{java,react,python,go,node,rust}/
├── skills/<name>/SKILL.md         # ten skills
├── tools/keystone/
│   ├── keystone/                  # the CLI package
│   ├── tests/                     # pytest suite
│   ├── catalogue.yaml             # thresholds, limits, roles, skills, skips, detection
│   ├── targets.yaml               # output paths per AI tool, SCM and CI
│   ├── pyproject.toml             # distribution keystone-guardrails
│   └── release.py                 # bundles content and builds the wheel
├── gate/
│   ├── semgrep/                   # 28 files, 55 rules
│   ├── eslint/                    # React and Node.js configs, dependency-cruiser
│   ├── ruff/  golangci/  clippy/  archunit/
│   ├── scripts/                   # G8–G11 scripts
│   ├── pipeline/                  # Jenkinsfile, keystone-gate.yml, outline.yaml
│   └── allow-list.yaml            # approved dependencies
├── evals/
│   ├── tasks/{java,react,python,go,node,rust}/
│   ├── fixtures/{java-service,react-app,python-service,go-service,node-service,rust-service}/
│   ├── run.md
│   └── report.tmpl.md
├── docs/                          # governance, security, metrics, rollout, risks
├── .github/workflows/
│   ├── release.yml                # tag vX.Y.Z: lint, test, build, GitHub Release
│   └── docs.yml                   # manual: publish this site
├── mkdocs.yml                     # documentation site settings
├── hooks/rules_pages.py           # builds the rules catalogue pages
└── website/                       # documentation site pages (hand-maintained)
```

## Generated or hand-maintained

| Path | Status |
|---|---|
| `MASTER.md` | Hand-maintained: the source of truth |
| Everything generated from MASTER.md (rules, schemas, templates, examples, skills, CLI, gate, evals, docs, README, CHANGELOG, CODEOWNERS) | Carries the generated header; edit MASTER.md and regenerate |
| `mkdocs.yml`, `hooks/`, `website/` | Hand-maintained; no generated header |
| `tools/keystone/release.py`, `.github/workflows/` | Release tooling |

## Section map

| MASTER.md section | Generated output |
|---|---|
| 4.3 | Repository tree, `README.md`, `CODEOWNERS` |
| 5 | `schema/*.json` |
| 6 | `rules/*.yaml` |
| 7 | `templates/*.tmpl` |
| 8 | `examples/<stack>/*` |
| 9 | `skills/<name>/SKILL.md` |
| 10 | `tools/keystone/` and its tests |
| 11 | `gate/**` |
| 12 | `evals/**` |
| 13 | `templates/SPEC.md`, `templates/PULL_REQUEST_TEMPLATE.md` |
| 14–18 | `docs/*.md` |
| 21 | `CHANGELOG.md` |
