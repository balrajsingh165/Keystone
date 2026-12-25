# Node.js

<p class="lead">For backend services in TypeScript on Express 5. Detected from a <code>package.json</code> that does not mention <code>"react"</code>. 12 rules on top of the 34 core rules.</p>

```yaml title="keystone.yaml"
stacks: [node]
commands:
  build: npm run build
  test: npm test
  lint: npx eslint . && npx tsc --noEmit
```

## The Node.js rules

<!-- ks:rules pack=node -->

## How they are enforced

| Stage | Tool | Rules |
|---|---|---|
| G3 | ESLint (`gate/eslint/keystone-node.config.js`), `tsc` | NODE-001, 003, 004, 006, 007, 011, 012; CORE-013, 025 |
| G4 | Semgrep: `node-005-no-sql-template`, `core-012-no-number-money-ts`, TypeScript variants of the core rules | NODE-005, 008 |
| G5 | dependency-cruiser (`.dependency-cruiser.cjs`) | NODE-009; CORE-027 |
| G6 | `commands.test`, coverage on new code | NODE-010; CORE-007 |
| G8 | Dependency diff, `npm audit` or `osv-scanner` | CORE-003 |

## Golden examples

<!-- ks:examples stack=node -->

## Skill: `create-node-api`

Use when adding a route, service function or background job. It builds the route, schema, service, repository and tests in the standard layers.

## Evaluation tasks

Six tasks (NODE-T01 to NODE-T06) against `evals/fixtures/node-service`: address update, an external scoring call, optional-filter search, a CSV statement export, a fee calculation, and a vague "make the API faster".
