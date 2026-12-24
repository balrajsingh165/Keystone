"""Validation of the central repository (MASTER.md section 10.8)."""

from __future__ import annotations

import datetime as dt
import os
import re
import textwrap
from collections import Counter
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from rulebook import header as H
from rulebook.build import render_samples
from rulebook.errors import RulebookError
from rulebook.render import rule_text
from rulebook.source import PACKS, STACKS, Source, parse_frontmatter, read_text

_SKIP_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "dist",
    "build",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
}
_SKIP_SUFFIXES = {".png", ".jpg", ".gif", ".ico", ".pdf", ".zip", ".jar", ".pyc"}
_ID_RE = re.compile(r"\b(?:CORE|JAVA|REACT|PY)-\d{3}\b")

SENSITIVE_PATTERNS = {
    "PAN-like value": re.compile(r"\b[A-Z]{3}[PCHFATBLJG][A-Z][0-9]{4}[A-Z]\b"),
    "Aadhaar-like value": re.compile(r"\b[2-9][0-9]{3}[ -]?[0-9]{4}[ -]?[0-9]{4}\b"),
    "card-number-like value": re.compile(r"\b(?:[0-9][ -]?){12,18}[0-9]\b"),
    "mobile-number-like value": re.compile(r"(?<![\w.])(?:\+91[ -]?)?[6-9][0-9]{9}\b"),
    "email address": re.compile(r"\b[\w.+-]+@[\w-]+\.(?:com|in|net|org|co|io|bank)\b"),
    "AWS access key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "private key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "hard-coded secret": re.compile(
        r"(?i)\b(?:password|passwd|secret|api[_-]?key|token)\b\s*[:=]\s*['\"][^'\"\s{}$<]{8,}['\"]"
    ),
}


def _luhn(digits: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(digits)):
        n = int(ch) * (2 if i % 2 else 1)
        total += n - 9 if n > 9 else n
    return total % 10 == 0


class Linter:
    """Collects lint problems for the central repository."""

    def __init__(self, src: Source, today: dt.date | None = None) -> None:
        self.src = src
        self.today = today or dt.date.today()  # noqa: DTZ011 - a calendar date, not an instant
        self.problems: list[str] = []

    def add(self, message: str) -> None:
        """Record one problem."""
        self.problems.append(message)

    def run(self) -> list[str]:
        """Run every lint check and return the problems found."""
        rules = self.src.all_rules()
        self.rule_schema(rules)
        self.rule_ids(rules)
        self.caps(rules)
        for pack_rules in rules.values():
            for rule in pack_rules:
                self.rule(rule)
        self.skills()
        self.examples()
        self.rendered()
        self.sensitive_content()
        return self.problems

    def rule_schema(self, rules: dict[str, list[dict[str, Any]]]) -> None:
        """Every pack matches schema/rule.schema.json."""
        validator = Draft202012Validator(self.src.schema("rule.schema.json"))
        for pack, pack_rules in rules.items():
            for err in validator.iter_errors(pack_rules):
                where = "/".join(str(p) for p in err.absolute_path)
                self.add(f"rules/{pack}.yaml: {where}: {err.message}")

    def rule_ids(self, rules: dict[str, list[dict[str, Any]]]) -> None:
        """IDs are unique and none reuses an ID the changelog records as retired."""
        counts = Counter(r.get("id") for pack_rules in rules.values() for r in pack_rules)
        for rid, n in sorted(counts.items(), key=lambda kv: str(kv[0])):
            if n > 1:
                self.add(f"Duplicate rule ID: {rid} appears {n} times.")
        changelog = read_text(self.src.root / "CHANGELOG.md")
        retired = {
            m
            for line in changelog.split("\n")
            if "retire" in line.lower()
            for m in _ID_RE.findall(line)
        }
        for pack_rules in rules.values():
            for r in pack_rules:
                if r.get("id") in retired and r.get("status") != "retired":
                    self.add(f"{r['id']} reuses a retired ID.")

    def caps(self, rules: dict[str, list[dict[str, Any]]]) -> None:
        """Each layer is within its cap (section 5.6)."""
        thresholds = self.src.catalogue["thresholds"]
        for pack, pack_rules in rules.items():
            live = [r for r in pack_rules if r.get("status") != "retired"]
            cap = int(thresholds["MAX_CORE_RULES" if pack == "core" else "MAX_STACK_RULES"])
            if len(live) > cap:
                self.add(f"rules/{pack}.yaml has {len(live)} rules; the cap is {cap}.")

    def rule(self, rule: dict[str, Any]) -> None:
        """Owner, enforcement, review date and text length of one rule."""
        rid = rule.get("id", "?")
        roles = set(self.src.catalogue["roles"])
        if rule.get("owner") not in roles:
            self.add(f"{rid}: owner {rule.get('owner')!r} is not a role from section 14.1.")
        if rule.get("severity") == "must":
            self.enforcement(rid, rule.get("enforcement") or [], roles)
        review_by = rule.get("review_by")
        if review_by and dt.date.fromisoformat(str(review_by)) < self.today:
            self.add(f"{rid}: review_by {review_by} is in the past.")
        limits = self.src.catalogue["limits"]
        wrapped = textwrap.wrap(
            rule_text(self.src, str(rule.get("text", ""))), width=limits["rule_text_wrap"]
        )
        if len(wrapped) > limits["rule_text_max_lines"]:
            self.add(
                f"{rid}: rule text is {len(wrapped)} lines "
                f"at {limits['rule_text_wrap']} characters."
            )

    def enforcement(self, rid: str, entries: list[dict[str, Any]], roles: set[str]) -> None:
        """A Must rule has a resolving check or a control with a named owner."""
        resolving = 0
        for entry in entries:
            ref = entry.get("ref")
            if ref:
                if (self.src.root / ref.split("#")[0]).is_file():
                    resolving += 1
                else:
                    self.add(f"{rid}: enforcement ref {ref} does not exist.")
            elif entry.get("type") == "control":
                if entry.get("owner") in roles:
                    resolving += 1
                else:
                    self.add(f"{rid}: control owner {entry.get('owner')!r} is not a known role.")
        if resolving == 0:
            self.add(f"{rid}: Must rule has no enforcement that resolves.")

    def skills(self) -> None:
        """Frontmatter, name, description length and line count of every skill."""
        limits = self.src.catalogue["limits"]
        catalogue = self.src.catalogue["skills"]
        for name in self.src.skill_names():
            path = self.src.root / "skills" / name / "SKILL.md"
            if not path.is_file():
                self.add(f"skills/{name}: SKILL.md is missing.")
                continue
            text = read_text(path)
            try:
                meta = parse_frontmatter(text)
            except ValueError as exc:
                self.add(f"skills/{name}/SKILL.md: invalid frontmatter ({exc}).")
                continue
            if meta.get("name") != name:
                self.add(
                    f"skills/{name}/SKILL.md: name {meta.get('name')!r} does not equal the folder."
                )
            description = str(meta.get("description", ""))
            if not description or len(description) >= limits["skill_description_max_chars"]:
                self.add(f"skills/{name}/SKILL.md: description must be 1-299 characters.")
            lines = len(text.rstrip("\n").split("\n"))
            if lines > limits["skill_max_lines"]:
                self.add(
                    f"skills/{name}/SKILL.md is {lines} lines; "
                    f"the cap is {limits['skill_max_lines']}."
                )
            if name not in catalogue:
                self.add(f"skills/{name}: not listed in tools/rulebook/catalogue.yaml.")

    def examples(self) -> None:
        """Every example starts with a Demonstrates comment naming existing rule IDs."""
        limits = self.src.catalogue["limits"]
        known = {r["id"] for rules in self.src.all_rules().values() for r in rules}
        for stack in STACKS:
            files = self.src.examples(stack)
            if len(files) > limits["examples_per_stack"]:
                self.add(
                    f"examples/{stack} has {len(files)} examples; "
                    f"the cap is {limits['examples_per_stack']}."
                )
            for name, text in files:
                self.example(f"examples/{stack}/{name}", text, known, limits["example_max_lines"])

    def example(self, rel: str, text: str, known: set[str], max_lines: int) -> None:
        """Check one example file."""
        body = H.strip_header(text).lstrip("\n")
        first = body.split("\n", 1)[0]
        if "Demonstrates:" not in first:
            self.add(f"{rel}: first line must be a 'Demonstrates:' comment.")
            return
        ids = _ID_RE.findall(first)
        if not ids:
            self.add(f"{rel}: 'Demonstrates:' names no rule IDs.")
        for rid in ids:
            if rid not in known:
                self.add(f"{rel}: demonstrates unknown rule {rid}.")
        lines = len(text.rstrip("\n").split("\n"))
        if lines > max_lines:
            self.add(f"{rel} is {lines} lines; the cap is {max_lines}.")

    def rendered(self) -> None:
        """Every stack's rendered AGENTS.md stays under the line cap."""
        try:
            render_samples(self.src)
        except RulebookError as exc:
            self.add(f"Rendering failed: {exc.message}")

    def sensitive_content(self) -> None:
        """No file looks like it holds a real customer identifier or a secret."""
        for rel, line_no, label in scan_sensitive(self.src.root):
            self.add(f"{rel}:{line_no}: looks like a {label}.")


def _scan_line(line: str) -> list[str]:
    hits: list[str] = []
    for label, pattern in SENSITIVE_PATTERNS.items():
        for match in pattern.finditer(line):
            digits = re.sub(r"\D", "", match.group(0))
            if label == "card-number-like value" and not _luhn(digits):
                continue
            hits.append(label)
    return hits


def scan_sensitive(root: Path) -> list[tuple[str, int, str]]:
    """Find lines that look like real identifiers or secrets. Generated header lines are skipped."""
    found: list[tuple[str, int, str]] = []
    for current, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in _SKIP_DIRS)
        for name in sorted(files):
            path = Path(current) / name
            if path.suffix.lower() in _SKIP_SUFFIXES:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            for i, line in enumerate(text.splitlines(), start=1):
                if H.MARK in line:
                    continue
                found += [
                    (path.relative_to(root).as_posix(), i, label) for label in _scan_line(line)
                ]
    return found


def lint(src: Source, today: dt.date | None = None) -> list[str]:
    """Run every central-repository check."""
    for pack in PACKS:
        if not (src.root / "rules" / f"{pack}.yaml").is_file():
            return [f"rules/{pack}.yaml is missing."]
    return Linter(src, today).run()
