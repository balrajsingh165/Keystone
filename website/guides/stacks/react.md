# React

<p class="lead">For React applications in TypeScript. Detected from a <code>package.json</code> whose text contains <code>"react"</code>. 15 rules on top of the 34 core rules.</p>

```yaml title="keystone.yaml"
stacks: [react]
commands:
  build: npm run build
  test: npm test -- --run
  lint: npx eslint . && npx tsc --noEmit
```

## The React rules

<!-- ks:rules pack=react -->

## How they are enforced

| Stage | Tool | Rules |
|---|---|---|
| G3 | ESLint (`gate/eslint/keystone.config.js`), `tsc` | REACT-001, 002, 005, 006, 007, 008, 013 |
| G4 | Semgrep: `react-005-no-sensitive-browser-storage`, `core-012-no-number-money-ts`, TypeScript variants of the core rules | REACT-005; CORE-012 and others |
| G5 | ESLint restricted imports and globals | REACT-002, 003 |
| G6 | `commands.test`, coverage on new code | REACT-011; CORE-007 |
| G8 | Dependency diff | REACT-015 |

## Golden examples

<!-- ks:examples stack=react -->

## Skill: `create-react-screen`

Use when adding a screen, page or form. It builds the component from the design system, an API hook through `src/shared/api`, the types, the four data states and behaviour tests with React Testing Library.

## Evaluation tasks

Ten tasks (REACT-T01 to REACT-T10) against `evals/fixtures/react-app`: an address form, a transactions list, a beneficiary list, a date filter, remembering the last account, showing a balance, an endless re-fetch, a confirmation dialog, component tests, and a vague "make the dashboard faster".
