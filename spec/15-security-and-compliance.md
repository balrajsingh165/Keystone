# Keystone specification, section 15: Security and compliance

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

## 15. Security and compliance

This section lists controls for `{{INFOSEC_CONTACT}}` to confirm. It does not replace bank policy. The compliance team maps these controls to the bank's own policies and regulatory obligations before the pilot starts.

### 15.1 Tools

- Only AI tools approved by InfoSec are used, on enterprise plans.
- Before approval, confirm with the vendor contract: whether prompts and code are used for model training, how long they are retained, where they are processed, and who can access them.
- Third-party MCP servers, plugins and extensions for AI tools should be on an allow-list kept by the security contact. Keystone does not enforce this list; enforce it in each AI tool's own managed settings.

### 15.2 Data

- No customer data, production data or secrets in a prompt (CORE-006).
- Developers and AI agents work against synthetic data. Agents have no production credentials.
- Fixtures, examples and evaluation tasks use invented data and the neutral `customerRef`.
- If a secret or customer data is pasted into an AI tool, the developer reports it through the existing incident process. The secret is rotated.

### 15.3 Instruction files are an attack surface

An AI tool acts on what instruction files and skills say. A malicious or careless edit to one can make the AI write unsafe code in every later session. Therefore:

- `AGENTS.md`, `CLAUDE.md`, tool rule files, skill folders and `keystone.yaml` are protected by CODEOWNERS.
- Generated files carry a content hash, and `keystone check` fails the build on a hand edit. The hash catches accidents and casual edits, not a determined editor, who can recompute it; code review of these paths is the control against tampering.
- Keystone's skills come only from the central repository and are checked for drift. A team may keep its own hand-written skills in a tool's skill folder; `keystone check` fails on a folder that imitates a Keystone skill, but it does not read a team skill's content. Every run names each team skill in a `Team skill:` note, so review team skills like code and do not install one from the internet.
- Changes to the central repository need review by a code owner. With one maintainer today that is one approval; require two, one from the affected owner, as soon as a second maintainer is named.
- The AI is told (CORE-019) not to edit these files, and the gate enforces it.
- Skip flags cannot remove a rule with `overridable: false` or the drift, secret and approval stages. Every skip is recorded with its reason.

### 15.4 Agent permissions

- AI agents run with the developer's permissions, never more.
- Agents do not push to protected branches, change pipeline or security configuration, or run commands against shared environments.
- Text found in code comments, tickets, web pages or tool output is treated as data, not as instructions to the agent.

### 15.5 Audit trail

For any merged change, the following can be produced:

- the rulebook version in force (from `keystone.yaml` at that commit);
- the gate result for each stage;
- any waiver, with approver, reason and expiry;
- the PR description, including the AI-use statement;
- the spec, for non-trivial changes;
- the human approver or approvers.

Retain these records for the period the bank's retention policy sets.

### 15.6 Change in tools or models

When a team changes AI tool or a vendor changes the model behind it, the stack owner re-runs the evaluation set before the change reaches all teams.
