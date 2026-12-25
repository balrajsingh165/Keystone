# Schemas

<p class="lead">Two JSON Schemas (draft 2020-12) in <code>schema/</code>. The CLI validates <code>keystone.yaml</code> and every rule pack against them; the <code>$comment</code> member holds the generated header and is removed before validation.</p>

## keystone-config.schema.json

Validates a team's `keystone.yaml`. Highlights:

- `additionalProperties: false` at the top level and in `repo`, `commands`, `overrides`, `options`, `skip`, `index` and each `disabled_rules` entry.
- Required: `keystone_version`, `default_branch`, `repo`, `commands`, and exactly one of `stacks` or `stacks_by_path` (`oneOf`).
- Enums for `tools`, `scm`, `ci`, `gate_mode`, `gate_modes` values, `repo.criticality`, `skip.*` and the stack list.

A readable version is [keystone.yaml](../guides/configuration.md).

??? abstract "Full schema"

    ```json
    --8<-- "schema/keystone-config.schema.json"
    ```

## rule.schema.json

Validates `rules/*.yaml`. Each rule:

| Field | Required | Values |
|---|---|---|
| `id` | yes | a pack prefix (`CORE`, `JAVA`, `REACT`, `PY`, `GO`, `NODE`, `RUST`), a hyphen and three digits, such as `PY-007` |
| `title` | no | non-empty string |
| `severity` | yes | `must`, `should`, `guide` |
| `text` | yes | the exact words shown to the AI |
| `why` | yes | one or two sentences |
| `origin` | yes | the review comment, gate failure or incident behind it |
| `owner` | yes | a role from `catalogue.yaml` (checked by `lint`) |
| `overridable` | yes | `false` for every security rule |
| `enforcement` | yes for `must` (at least one) | list of `{type, ref?, owner?}`; `type` is `semgrep`, `clippy`, `golangci`, `archunit`, `eslint`, `ruff`, `import-linter`, `static-analysis`, `gate`, `reviewer` or `control`; `control` requires `owner` |
| `enforced_by` | no | human-readable summary |
| `group` | yes | `base`, `standard`, `docstrings`, `readability`, `performance` |
| `applies_to` | yes | at least one of `java`, `react`, `python`, `go`, `node`, `rust`, `generic` |
| `status` | yes | `proposed`, `trial`, `active`, `retired` |
| `since` | yes | `X.Y.Z` |
| `review_by` | no | a date; `lint` fails once it is in the past |
| `retired_in`, `replaced_by` | no | for retired rules |

```yaml title="A rule (rules/core.yaml, with the applies_to anchor written out)"
- id: CORE-006
  severity: must
  text: Never paste customer data, production data or secrets into an AI prompt. Use synthetic data.
  why: Prompts leave the bank's systems; customer or production data in them is a data breach.
  origin: 'TBD: incident or review reference'
  owner: infosec
  overridable: false
  enforcement:
  - type: control
    owner: infosec
  enforced_by: 'Tool-side data controls; owner: InfoSec'
  group: base
  applies_to: [java, react, python, go, node, rust, generic]
  status: active
  since: 0.1.0
  review_by: '2027-03-31'
```

??? abstract "Full schema"

    ```json
    --8<-- "schema/rule.schema.json"
    ```
