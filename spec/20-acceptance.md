# Keystone specification, section 20: Acceptance checklist

> Part of the Keystone specification; the handbook is [MASTER.md](../MASTER.md).

## 20. Acceptance checklist

Run after every regeneration. Report the real result of each line.

| # | Check | How |
|---|---|---|
| A1 | No Required parameter in section 1 is TBD | Read section 1 |
| A2 | The repository tree matches section 4.3 | List directories |
| A3 | `keystone lint` exits 0 | Run it |
| A4 | Live rule counts are 34 core, 15 Java, 15 React, 15 Python, 12 Go, 12 Node.js, 12 Rust, 12 Kotlin, 12 Solidity | Count entries in `rules/*.yaml` |
| A5 | Every rule's `text` is identical to its row in section 6 | Diff |
| A6 | Every Must rule has an enforcement entry that resolves | Part of A3; confirm in output |
| A7 | Twelve skills exist; each `name` equals its folder; each is 80 lines or fewer | List and count |
| A8 | Every skill's text is identical to section 9 | Diff |
| A9 | `keystone build` renders an `AGENTS.md` for each stack, generic included, each under 220 lines | Run it; count lines |
| A10 | No unresolved `{{` remains outside `templates/` | Search |
| A11 | Semgrep configs are valid | `semgrep --validate --config gate/semgrep` |
| A12 | Golden examples compile and pass the gate | Run the gate on `examples/` |
| A13 | The CLI's tests in section 10.11 pass | Run the test suite |
| A14 | No file contains anything resembling a real customer identifier or a secret | Run the secret scanner and the identifier patterns |
| A15 | `VERSION` and `CHANGELOG.md` match the version at the top of this file | Read both |
| A16 | `keystone audit` passes on `examples/` and on `tools/keystone/` | Run it |
