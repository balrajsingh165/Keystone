# Security model

<p class="lead">Instruction files steer every later AI session, so Keystone treats them as an attack surface. This page collects every control in one place.</p>

## Defence in layers

```mermaid
flowchart TB
    subgraph Central["Central repository"]
        A["Two approvals per change,<br/>one from the affected owner"]
        B["keystone lint: no secrets or<br/>identifier-like values"]
    end
    subgraph Team["Team repository"]
        C["Content hash on every generated file"]
        D["CODEOWNERS on instruction files,<br/>skills and keystone.yaml"]
        E["Locked rules cannot be<br/>overridden, skipped or mentioned locally"]
    end
    subgraph Gate["Pipeline gate"]
        F["G1 drift: never skippable"]
        G["G2 secrets: always blocks"]
        H["G12 human approval: never skippable"]
    end
    Central --> Team --> Gate
```

## Locked rules (`overridable: false`)

Every security rule is locked. A locked rule:

- cannot be listed in `overrides.disabled_rules` (exit 2);
- stays in `AGENTS.md` even when its group is skipped;
- may not be mentioned in `.keystone/repo.md` or a hand-written nested `AGENTS.md`: `keystone check` fails with `<file> refers to <ID>, which cannot be changed locally.` The check is deliberately simple: any mention gets a person to look. The gate, not this check, enforces the rule;
- needs the InfoSec reviewer's approval for a waiver.

<!-- ks:locked -->

## Never-skippable stages

| Stage | Why |
|---|---|
| G1 Keystone drift | A tampered instruction file or skill must never pass silently. With `gate_mode: "off"` it still runs, as a warning |
| G2 Secrets | gitleaks runs in **every** mode and always blocks. CORE-005 can never be waived |
| G12 Human approval | A human approves every merge; two approvals on critical paths |

`--skip G1`, `G2` or `G12` fails with `Config error: skip: <stage> cannot be skipped`.

## Tamper evidence

- Every generated file carries a SHA-256 hash of its own content. A one-character edit fails `keystone check` with `Hand-edited: <path>.`
- `sync` never overwrites or deletes a file without a header, so it cannot destroy your work, and `check` reports a generated-looking file that sync no longer produces as stale.
- Skills come only from the central repository. Any other folder in `.keystone/skills/`, `.claude/skills/`, `.github/skills/` or `.agents/skills/` fails `check` with `Unapproved skill: <path>.`
- The AI is told not to edit generated files, pipeline config, security config or instruction files (CORE-019), and G1 enforces it.

## CODEOWNERS

Protect these paths in every team repository:

```text title="CODEOWNERS (team repository, example)"
/AGENTS.md                @lending-platform-champions
/CLAUDE.md                @lending-platform-champions
/keystone.yaml            @lending-platform-champions
/.keystone/               @lending-platform-champions
/.claude/                 @lending-platform-champions
/.github/skills/          @lending-platform-champions
/.agents/                 @lending-platform-champions
/.cursor/                 @lending-platform-champions
/Jenkinsfile.keystone     @lending-platform-champions
```

## Data handling

- No customer data, production data or secrets in a prompt (CORE-006, a control owned by InfoSec).
- Developers and agents work against synthetic data; agents have no production credentials.
- Fixtures, examples and evaluation tasks use invented data and the neutral `customerRef` identifier.
- `keystone lint` scans the central repository for values that look like PAN, Aadhaar, card numbers (Luhn-checked), mobile numbers, email addresses, AWS access keys, private keys and hard-coded secrets, and fails the release if it finds one.
- A secret or customer data pasted into an AI tool is reported through the existing incident process, and the secret is rotated.

## AI tools and agents

- Only InfoSec-approved tools, on enterprise plans, after confirming training use, retention, processing location and access with the vendor.
- Third-party MCP servers, plugins and extensions are on an allow-list; anything else is blocked.
- Agents run with the developer's permissions, never more; they do not push to protected branches, change pipeline or security configuration, or run commands against shared environments.
- Text in code comments, tickets, web pages or tool output is data, not instructions.
- The G11 AI reviewer sees only the skill text and the diff, never approves and never blocks.
- The CLI uses the network only in `propose` and `status`, through the authenticated `gh` CLI, with a timeout on every call.

## Supply chain

- New dependencies must be on the allow-list (G8, CORE-003), and dependencies are scanned for known vulnerabilities.
- The CLI's own dependencies are limited to PyYAML, Jinja2 and jsonschema.
- Keystone is distributed through an internal index or a pinned GitHub Release URL, never public PyPI, to avoid dependency confusion. Never `pip install keystone`: that is OpenStack.

## Audit trail

For any merged change you can produce: the rulebook version (`keystone.yaml` at that commit), each stage's gate result, any waiver with approver, reason and expiry, the PR description with its AI-use statement, the spec, and the approvers.

Full policy: [Security and compliance](../maintainers/security.md).
