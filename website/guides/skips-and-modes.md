# Skip flags and gate modes

<p class="lead">Everything in Keystone can be switched off, visibly and with a stated reason. Security controls are the only exception.</p>

## Two ways to skip

=== "Persistent: keystone.yaml"

    ```yaml
    skip:
      reason: "Legacy module, migration planned for Q3"
      rule_groups: [standard]
      features: [examples]
      gate_stages: [G7]
    ```

    Use this for anything that should hold for every run, locally and in CI.

=== "One run: --skip"

    ```bash
    keystone --skip standard --skip G9 --reason "Spike branch, not for merge" sync
    ```

    `--skip` may go before or after the command name and may be repeated. It is added to the `skip` block for that run only. `--reason` overrides `skip.reason` for that run. `keystone sync --skip standard --reason "…"` and `keystone --skip standard --reason "…" sync` are the same.

!!! warning "A one-run skip creates drift"
    `sync` with `--skip standard` renders an `AGENTS.md` without the standard rules. A later `keystone check` without the same `--skip` expects the standard rules and reports `Stale: AGENTS.md. Run keystone sync.` Put lasting skips in `keystone.yaml`, so `sync` and `check` agree.

## What can be skipped

| Name | Kind | What it turns off |
|---|---|---|
| `standard` | rule group | CORE-013, CORE-027 to CORE-033, except locked rules |
| `docstrings` | rule group | CORE-025 and CORE-026, and `keystone audit` (which then prints `Audit skipped: the docstrings rule group is skipped.`) |
| `readability` | rule group | CORE-034 |
| `performance` | rule group | CORE-035 |
| `index` | feature | `.keystone/index.md`, its freshness check, and step 3 of *How to work*; `keystone index` prints `Index skipped.` (CORE-026 stays as guidance unless `docstrings` is skipped too) |
| `examples` | feature | `.keystone/examples/` and the *Examples* section of `AGENTS.md` |
| `skills` | feature | every skill folder and the *Skills* section |
| `pr_template` | feature | the PR template |
| `semgrep` | feature | `.keystone/gate/semgrep/` (stage G4 then has nothing to run) |
| `pipeline` | feature | the gate pipeline file, the gate scripts and `.keystone/allow-list.yaml` |
| `G3`–`G11`, `G13` | gate stage | that stage in the generated pipeline |

Repository-level settings switch off whole areas without a skip: `tools: []` (no AI-tool files; `AGENTS.md` stays), `scm: none` (no PR template), `ci: none` (no pipeline, scripts or allow-list).

## What can never be skipped

<div class="ks-pipeline">
<span class="ks-lock">G1 drift</span><span class="ks-lock">G2 secrets</span><span class="ks-lock">G12 human approval</span><span class="ks-lock">overridable: false rules</span>
</div>

| Attempt | Result |
|---|---|
| `--skip G1`, `G2` or `G12` (or in `skip.gate_stages`) | `Config error: skip: G2 cannot be skipped` (exit 2) |
| Skipping a group that contains a locked rule | The group goes; the locked rule stays in `AGENTS.md` |
| `overrides.disabled_rules` on a locked rule | `Config error: … cannot be disabled` (exit 2) |
| `gate_mode: "off"` | Every skippable stage is off, but G1 still runs as a warning, and G2 still blocks |

<!-- ks:locked -->

## Reasons are mandatory and visible

- Any skip without a reason: `Config error: skip/reason: every skip needs a reason` (exit 2).
- Every `sync` and `check` prints the active skips on its last line:

    ```text
    Skipped: rule_groups=standard; gate_stages=G9 (reason: Spike branch, not for merge)
    ```

- The Jenkins pipeline prints `[G9] skipped (reason: …)` for each skipped stage.
- The sponsor reviews skips monthly ([governance](../maintainers/governance.md)).

## Gate modes { #modes }

| Mode | What the developer sees | When |
|---|---|---|
| **observe** | Nothing blocks; results go to the platform team only | The first two weeks in each repository, to tune false positives and record the baseline |
| **warn** | Results are shown; nothing blocks except secrets | Until each check's false-positive rate is under 10% |
| **block** | Must-rule failures block the merge | After the product team agrees |
| **off** | Every skippable stage is off; G1 warns; G2 blocks | Temporarily, with care |

Each check moves through the modes on its own: a noisy check stays in warn while the others block.

```yaml
gate_mode: warn          # every stage
gate_modes:
  G4: block              # Semgrep blocks
  G13: block             # docstrings and comments block
  G7: observe            # duplication still being tuned
```

### How the generated pipelines apply a mode

| Mode of a stage | Jenkins (`Jenkinsfile.keystone`) | GitHub Actions (`keystone-gate.yml`) |
|---|---|---|
| `block` | A failure fails the build | A failure fails the job |
| `observe` or `warn` | A failure marks the stage UNSTABLE; the build result stays SUCCESS | `continue-on-error: true`: the step fails, the job passes |
| off (skipped or `gate_mode: "off"`) | Stage prints `skipped (reason: …)` | Step is not run |

In both pipelines G2 always blocks and G11 never blocks. The generated pipelines treat observe and warn the same way: the difference between them is who reads the results and how they are reported (MASTER.md section 11.5).

Jenkins also lets you override modes for one run: the build parameter `GATE_MODE` replaces `gate_mode`, and an environment variable `GATE_MODE_<stage>` (for example `GATE_MODE_G4=block`) wins over everything. See the [CI cookbook](ci-cookbook.md#jenkins).

## Waivers: one PR, one rule

A skip switches something off for a whole repository. A **waiver** lets one PR merge with one named failure:

- it names the rule ID, the reason, a ticket to fix the cause, and an expiry at most **30 days** away;
- the stack owner approves it; a waiver on a locked rule also needs the InfoSec reviewer;
- secrets (CORE-005) can never be waived;
- waivers are recorded in the PR and counted in the adoption report (`waivers` entries in `registry.yaml`).

A rule with more than five waivers in a quarter is reviewed: the rule or its check needs changing.
