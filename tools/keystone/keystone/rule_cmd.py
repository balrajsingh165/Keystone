"""``keystone rule``: add, edit, disable and list a repository's rules (MASTER.md section 10.17).

New rules go to ``.keystone/rules/team.yaml`` as ``TEAM-NNN``. A central rule can be tightened
from Should to Must, or, when it is an overridable Should, disabled with a reason in
``keystone.yaml``. Every change is checked by loading the merged rules again before it is kept,
so the command can never leave a file that weakens a rule or fails ``keystone check``.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import yaml

from keystone.config import CONFIG_FILE, all_stacks, load_config
from keystone.errors import ConfigError
from keystone.render import disabled_rules, rule_text
from keystone.source import Source
from keystone.team_rules import TEAM_FILE, TEAM_PREFIX, load_team_rules, read_layer

ACTIONS = ("add", "edit", "disable", "list")
TEXT_WIDTH = 70
EDITABLE = ("text", "why", "severity", "applies_to", "enforced_by", "ai")


def add_rule_parser(sub: argparse._SubParsersAction) -> None:
    """Register ``keystone rule`` and its options."""
    p_rule = sub.add_parser("rule", help="add, edit, disable or list this repository's rules")
    p_rule.add_argument("action", choices=ACTIONS)
    p_rule.add_argument("id", nargs="?", help="rule ID, for edit and disable")
    p_rule.add_argument("--text", help="what the rule requires, in one or two sentences")
    p_rule.add_argument("--why", help="why the rule exists")
    p_rule.add_argument("--severity", type=str.lower, choices=("must", "should"))
    p_rule.add_argument("--applies-to", dest="applies_to", help="comma-separated stacks")
    p_rule.add_argument("--enforced-by", dest="enforced_by", help="tool or reviewer")
    p_rule.add_argument("--ai", choices=("include", "gate-only"), help="AI instruction files")
    p_rule.add_argument("--json", action="store_true", help="list as JSON")


def _dump(data: dict[str, Any]) -> str:
    return yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=100)


def _keep(path: Path, text: str, verify: Callable[[], object]) -> None:
    """Write ``text`` to ``path``, run ``verify`` and restore the old file if it fails."""
    old = path.read_text(encoding="utf-8") if path.is_file() else None
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    try:
        verify()
    except ConfigError:
        if old is None:
            path.unlink()
        else:
            path.write_text(old, encoding="utf-8", newline="\n")
        raise


def _fields(args: argparse.Namespace) -> dict[str, Any]:
    values = {name: getattr(args, name) for name in EDITABLE}
    if values["applies_to"]:
        values["applies_to"] = [s.strip() for s in values["applies_to"].split(",") if s.strip()]
    return {name: value for name, value in values.items() if value}


class RuleCommand:
    """One ``keystone rule`` run against a repository."""

    def __init__(self, repo: Path, src: Source, args: argparse.Namespace) -> None:
        """Load the repository's config and the central rules."""
        self.repo = repo
        self.src = src
        self.args = args
        self.cfg = load_config(repo, src)
        self.central = {r["id"]: r for rules in src.all_rules().values() for r in rules}
        self.path = repo / TEAM_FILE

    def verify(self) -> None:
        """Load everything the way sync does; raise ConfigError on any weakening."""
        cfg = load_config(self.repo, self.src)
        disabled_rules(cfg, self.src)
        load_team_rules(self.repo, cfg, self.src)

    def team_file(self) -> dict[str, Any]:
        """Return the repository's team rules file, or an empty one."""
        data = read_layer(self.path, self.src)
        return {"rules": list(data.get("rules") or []), "tighten": list(data.get("tighten") or [])}

    def save(self, data: dict[str, Any]) -> None:
        """Write the team rules file, dropping empty lists, and keep it only if it verifies."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        _keep(self.path, _dump({k: v for k, v in data.items() if v}), self.verify)

    def next_id(self) -> str:
        """Return the next free TEAM-NNN across every layer."""
        merged = load_team_rules(self.repo, self.cfg, self.src).rules
        numbers = [int(r["id"].removeprefix(TEAM_PREFIX)) for r in merged]
        return f"{TEAM_PREFIX}{max(numbers, default=0) + 1:03d}"

    def add(self) -> str:
        """Add a team rule from the command-line flags."""
        fields = _fields(self.args)
        missing = [f"--{name}" for name in ("text", "why") if name not in fields]
        if missing:
            raise ConfigError(f"Config error: rule add needs {' and '.join(missing)}.")
        rule = {
            "id": self.next_id(),
            "severity": fields.pop("severity", "should"),
            **fields,
            "enforced_by": fields.get("enforced_by", "reviewer"),
            "status": "active",
            "since": dt.date.today().isoformat(),  # noqa: DTZ011 - a calendar date
        }
        data = self.team_file()
        data["rules"].append(rule)
        self.save(data)
        return f"Added {rule['id']} to {TEAM_FILE}. Run keystone sync."

    def team_rule(self, rid: str) -> tuple[dict[str, Any], dict[str, Any]]:
        """Return the team file and the repository's own entry for ``rid``, copied if needed."""
        data = self.team_file()
        own = next((r for r in data["rules"] if r["id"] == rid), None)
        if own is None:
            merged = load_team_rules(self.repo, self.cfg, self.src).rules
            earlier = next((r for r in merged if r["id"] == rid), None)
            if earlier is None:
                raise ConfigError(f"Config error: unknown rule {rid}.")
            own = {k: v for k, v in earlier.items() if k != "layer"}
            data["rules"].append(own)
        return data, own

    def edit(self, rid: str) -> str:
        """Change a team rule's fields, or tighten a central Should rule to Must."""
        fields = _fields(self.args)
        if not fields:
            raise ConfigError("Config error: rule edit needs at least one field to change.")
        if rid in self.central:
            return self.tighten(rid, fields)
        data, own = self.team_rule(rid)
        own.update(fields)
        self.save(data)
        return f"Updated {rid} in {TEAM_FILE}. Run keystone sync."

    def tighten(self, rid: str, fields: dict[str, Any]) -> str:
        """Record that the repository treats a central Should rule as Must."""
        if fields != {"severity": "must"}:
            raise ConfigError(
                f"Config error: {rid} is a central rule. A repository can only tighten it with "
                "--severity must; propose other changes to its owner."
            )
        if self.central[rid]["severity"] == "must":
            return f"{rid} is already a Must rule."
        data = self.team_file()
        reason = self.args.reason or "Tightened by the team."
        data["tighten"] = [t for t in data["tighten"] if t["id"] != rid]
        data["tighten"].append({"id": rid, "reason": reason})
        self.save(data)
        return f"{rid} is now Must in this repository. Run keystone sync."

    def disable(self, rid: str) -> str:
        """Disable an overridable Should rule; refuse anything that would weaken a locked rule."""
        if not self.args.reason:
            raise ConfigError(f"Config error: disabling {rid} needs --reason.")
        if rid in self.central:
            return self.disable_central(rid)
        data, own = self.team_rule(rid)
        own.update(status="disabled", reason=self.args.reason)
        self.save(data)
        return f"Disabled {rid}. Run keystone sync."

    def disable_central(self, rid: str) -> str:
        """Add a central rule to keystone.yaml overrides, which only accepts overridable Shoulds."""
        rule = self.central[rid]
        if not rule["overridable"]:
            raise ConfigError(f"Config error: {rid} cannot be weakened: it has overridable: false.")
        if rule["severity"] == "must":
            raise ConfigError(f"Config error: {rid} is a Must rule and cannot be disabled.")
        path = self.repo / CONFIG_FILE
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        entries = data.setdefault("overrides", {}).setdefault("disabled_rules", []) or []
        entries = [e for e in entries if e.get("id") != rid]
        data["overrides"]["disabled_rules"] = [*entries, {"id": rid, "reason": self.args.reason}]
        _keep(path, _dump(data), self.verify)
        return f"Disabled {rid} in {CONFIG_FILE}. Run keystone sync."

    def rows(self) -> list[dict[str, Any]]:
        """Return every rule that applies to the repository, with its source layer and status."""
        team = load_team_rules(self.repo, self.cfg, self.src)
        disabled = disabled_rules(self.cfg, self.src)
        stacks = {"core", *all_stacks(self.cfg)}
        rows = [
            _row(
                {**rule, "text": rule_text(self.src, rule["text"])},
                "central",
                _central_status(rule, disabled, team.tightened),
            )
            for pack, rules in self.src.all_rules().items()
            if pack in stacks
            for rule in sorted(rules, key=lambda r: r["id"])
            if rule["status"] != "retired"
        ]
        rows += [_row(rule, rule["layer"], rule.get("status", "active")) for rule in team.rules]
        return rows


def _central_status(rule: dict[str, Any], disabled: frozenset[str], tight: frozenset[str]) -> str:
    if rule["id"] in disabled:
        return "disabled"
    return "tightened" if rule["id"] in tight else str(rule["status"])


def _row(rule: dict[str, Any], source: str, status: str) -> dict[str, Any]:
    severity = "must" if status == "tightened" else rule["severity"]
    return {
        "id": rule["id"],
        "severity": severity,
        "status": status,
        "ai": rule.get("ai", "include"),
        "source": source,
        "overridable": rule.get("overridable", True),
        "text": rule["text"],
    }


def _table(rows: list[dict[str, Any]]) -> list[str]:
    lines = [f"{'ID':<11}{'Severity':<9}{'Status':<10}{'AI':<10}{'Source':<8}Rule"]
    for row in rows:
        text = " ".join(str(row["text"]).split())
        text = text if len(text) <= TEXT_WIDTH else text[: TEXT_WIDTH - 3] + "..."
        lines.append(
            f"{row['id']:<11}{row['severity'].capitalize():<9}{row['status']:<10}"
            f"{row['ai']:<10}{row['source']:<8}{text}"
        )
    return lines


def run_rule(repo: Path, src: Source, args: argparse.Namespace) -> list[str]:
    """Run one ``keystone rule`` action and return the lines to print."""
    command = RuleCommand(repo, src, args)
    if args.action == "list":
        rows = command.rows()
        return [json.dumps(rows, indent=2)] if args.json else _table(rows)
    if args.action == "add":
        return [command.add()]
    if not args.id:
        raise ConfigError(f"Config error: rule {args.action} needs a rule ID.")
    rid = args.id.upper()
    return [command.edit(rid) if args.action == "edit" else command.disable(rid)]
