# Keystone specification, section 19: Roadmap after the rulebook

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

## 19. Roadmap after the rulebook

Each of these is a separate project that builds on this one. None is in scope for version 0.1.0.

| Phase | Project | Problem it solves | Depends on |
|---|---|---|---|
| B | **Codebase map.** A generated, queryable description of each repository: modules, APIs, owners, reusable components, exposed to AI tools through an internal MCP server | The AI reads too much and still rebuilds what exists | The docstring index (10.12), delivered in 0.2.0, is its first step |
| C | **Spec-first enforcement.** The gate requires an approved spec for changes above a size or on critical paths | Nobody understands the code | `write-spec` adoption |
| D | **Issue tracer.** One trace ID from React through Java and Python, linked to owners, deployments and PRs, with an assistant that suggests where to look | Nobody knows where to look when something breaks | CORE-011, `debug-issue` |
| E | **Rule mining.** Review comments and gate findings are clustered to suggest new rules | Rule proposals depend on people remembering | Two quarters of gate data |
