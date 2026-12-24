"""``propose`` and ``status``: update PRs and the adoption report (sections 10.9 and 10.10).

These are the only commands that use the network. They call the GitHub CLI (``gh``), which carries
the user's own authentication, with a timeout on every call (CORE-023).
"""

from __future__ import annotations

import base64
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import yaml

from rulebook.errors import ConfigError, RulebookError
from rulebook.source import PACKS, Source, load_yaml
from rulebook.sync import sync

CALL_TIMEOUT_SECONDS = 120


def run(args: list[str], cwd: Path | None = None) -> str:
    """Run a git or gh command with a timeout and return its stdout."""
    try:
        # Arguments are a fixed list built by this module, never a shell string.
        done = subprocess.run(  # noqa: S603
            args, cwd=cwd, capture_output=True, text=True, timeout=CALL_TIMEOUT_SECONDS, check=False
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RulebookError(f"{args[0]} failed: {exc}") from exc
    if done.returncode != 0:
        raise RulebookError(f"{' '.join(args[:3])} failed: {done.stderr.strip()}")
    return done.stdout


def registry(src: Source) -> list[dict[str, Any]]:
    """Every adopted repository from registry.yaml."""
    path = src.root / "registry.yaml"
    if not path.is_file():
        raise ConfigError("Config error: registry.yaml not found in the central repository.")
    return (load_yaml(path) or {}).get("repositories") or []


def _rules_at(src: Source, ref: str) -> dict[str, dict[str, Any]]:
    rules: dict[str, dict[str, Any]] = {}
    for pack in PACKS:
        try:
            text = run(["git", "show", f"{ref}:rules/{pack}.yaml"], cwd=src.root)
        except RulebookError:
            continue
        rules.update({r["id"]: r for r in yaml.safe_load(text) or []})
    return rules


def rule_changes(src: Source, since: str | None) -> dict[str, list[dict[str, Any]]]:
    """Rules added, changed and retired since a git ref (all rules are 'added' without one)."""
    old = _rules_at(src, since) if since else {}
    new = {r["id"]: r for pack in PACKS for r in src.rules(pack)}
    live_old = {k: v for k, v in old.items() if v["status"] != "retired"}
    return {
        "added": [r for k, r in new.items() if k not in live_old and r["status"] != "retired"],
        "changed": [
            r
            for k, r in new.items()
            if k in live_old and r != live_old[k] and r["status"] != "retired"
        ],
        "retired": [r for k, r in new.items() if k in live_old and r["status"] == "retired"],
    }


def pr_body(src: Source, changes: dict[str, list[dict[str, Any]]]) -> str:
    """The update PR description: every rule change with its reason, and the gate impact."""
    lines = [f"Updates the AI rulebook to v{src.version}.", ""]
    for kind in ("added", "changed", "retired"):
        lines.append(f"## Rules {kind}")
        lines += [f"- **{r['id']}** ({r['severity']}): {r['why']}" for r in changes[kind]] or [
            "- None"
        ]
        lines.append("")
    newly_blocking = [
        r["id"]
        for r in changes["added"] + changes["changed"]
        if r["severity"] == "must" and r["status"] == "active"
    ]
    lines.append("## Effect on open PRs")
    if newly_blocking:
        lines.append("The gate may newly fail open PRs on: " + ", ".join(newly_blocking) + ".")
    else:
        lines.append("No new Must rule; the gate will not newly fail existing open PRs.")
    return "\n".join(lines) + "\n"


def _set_version(cfg_path: Path, minor: str) -> None:
    text = cfg_path.read_text(encoding="utf-8")
    lines = [
        f'rulebook_version: "{minor}"' if ln.startswith("rulebook_version:") else ln
        for ln in text.split("\n")
    ]
    cfg_path.write_text("\n".join(lines), encoding="utf-8", newline="\n")


def propose(src: Source, since: str | None, dry_run: bool) -> list[str]:
    """Open an update PR in every registered repository; return one line per repository."""
    changes = rule_changes(src, since)
    body = pr_body(src, changes)
    title = f"rulebook: update to v{src.version}"
    branch = f"rulebook/update-v{src.version}"
    report: list[str] = []
    for entry in registry(src):
        repo = entry["repo"]
        if dry_run:
            report.append(f"{repo}: would open '{title}'")
            continue
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "repo"
            run(["gh", "repo", "clone", repo, str(work), "--", "--depth", "1"])
            run(["git", "checkout", "-b", branch], cwd=work)
            _set_version(work / "rulebook.yaml", src.minor)
            sync(work, src)
            run(["git", "add", "-A"], cwd=work)
            run(["git", "commit", "-m", title], cwd=work)
            run(["git", "push", "-u", "origin", branch], cwd=work)
            url = run(["gh", "pr", "create", "--title", title, "--body", body], cwd=work).strip()
        report.append(f"{repo}: {url}")
    return report


def _remote_config(repo: str) -> dict[str, Any]:
    raw = json.loads(run(["gh", "api", f"repos/{repo}/contents/rulebook.yaml"]))
    return yaml.safe_load(base64.b64decode(raw["content"]).decode("utf-8")) or {}


def _check_state(repo: str, branch: str) -> str:
    raw = json.loads(run(["gh", "api", f"repos/{repo}/commits/{branch}/status"]))
    for status in raw.get("statuses", []):
        if status.get("context") == "rulebook-check":
            return str(status.get("state"))
    return "unknown"


def _behind(src: Source, pinned: str) -> int:
    tags = run(["git", "tag", "--list", "v*"], cwd=src.root).split()
    minors = sorted({tuple(int(x) for x in t[1:].split(".")[:2]) for t in tags if t[1:2].isdigit()})
    pin = tuple(int(x) for x in pinned.split("."))
    return len([m for m in minors if m > pin])


def status(src: Source) -> list[dict[str, Any]]:
    """One adoption row per registered repository (section 10.10)."""
    rows: list[dict[str, Any]] = []
    for entry in registry(src):
        repo = entry["repo"]
        try:
            cfg = _remote_config(repo)
            pinned = str(cfg.get("rulebook_version", "?"))
            check = _check_state(repo, cfg.get("default_branch", "main"))
            behind: int | str = _behind(src, pinned)
        except RulebookError as exc:
            cfg, pinned, check, behind = {}, "?", f"error: {exc.message}", "?"
        waivers = entry.get("waivers") or []
        expiries = sorted(str(w.get("expires")) for w in waivers if w.get("expires"))
        rows.append(
            {
                "repository": repo,
                "team": entry.get("team", ""),
                "version": pinned,
                "behind_by": behind,
                "check": check,
                "gate_mode": entry.get("gate_mode", "unknown"),
                "open_waivers": f"{len(waivers)}"
                + (f" (oldest expires {expiries[0]})" if expiries else ""),
                "disabled_rules": len((cfg.get("overrides") or {}).get("disabled_rules") or []),
            }
        )
    return rows
