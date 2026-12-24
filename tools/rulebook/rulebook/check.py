"""Drift detection for a team repository, run in CI as gate stage G1 (section 10.7)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from rulebook import header as H
from rulebook.config import REPO_SECTION_FILE, load_config
from rulebook.errors import CapError
from rulebook.render import plan
from rulebook.source import Source
from rulebook.sync import candidates, managed_dirs, read


def supported(pinned: str, src: Source) -> bool:
    """The current minor version and the one before it are supported (section 14.4)."""
    cur_major, cur_minor = (int(x) for x in src.minor.split("."))
    pin_major, pin_minor = (int(x) for x in pinned.split("."))
    return pin_major == cur_major and cur_minor - 1 <= pin_minor <= cur_minor


def _file_problems(repo: Path, expected: dict[str, str]) -> list[str]:
    problems: list[str] = []
    for rel, content in expected.items():
        path = repo / rel
        if not path.is_file():
            problems.append(f"Missing: {rel}. Run rulebook sync.")
            continue
        text = read(path)
        if not H.is_intact(text):
            problems.append(
                f"Hand-edited: {rel}. Edit .rulebook/repo.md or raise a rule proposal instead."
            )
        elif text != content:
            problems.append(f"Stale: {rel}. Run rulebook sync.")
    return problems


def _orphans(repo: Path, src: Source, expected: dict[str, str]) -> list[str]:
    problems: list[str] = []
    for rel in candidates(repo, src):
        if rel not in expected and H.has_header(read(repo / rel)):
            problems.append(f"Stale: {rel}. Run rulebook sync.")
    return problems


def _local_rule_mentions(repo: Path, src: Source) -> list[str]:
    locked = sorted(
        r["id"] for rules in src.all_rules().values() for r in rules if not r["overridable"]
    )
    files = [REPO_SECTION_FILE] if (repo / REPO_SECTION_FILE).is_file() else []
    files += [
        rel
        for rel in candidates(repo, src)
        if rel.endswith("AGENTS.md") and not H.has_header(read(repo / rel))
    ]
    problems: list[str] = []
    for rel in files:
        text = read(repo / rel)
        problems += [
            f"{rel} refers to {rid}, which cannot be changed locally."
            for rid in locked
            if re.search(rf"\b{re.escape(rid)}\b", text)
        ]
    return problems


def _unapproved_skills(repo: Path, src: Source) -> list[str]:
    approved = set(src.skill_names())
    skill_dirs = [d for d in managed_dirs(src) if d.endswith("skills")]
    problems: list[str] = []
    for d in skill_dirs:
        base = repo / d
        if not base.is_dir():
            continue
        for folder in sorted(p for p in base.iterdir() if p.is_dir()):
            skill = folder / "SKILL.md"
            genuine = folder.name in approved and skill.is_file() and H.has_header(read(skill))
            if not genuine:
                problems.append(f"Unapproved skill: {folder.relative_to(repo).as_posix()}.")
    return problems


def check(repo: Path, src: Source) -> list[str]:
    """Return every problem found; an empty list means the repository is clean."""
    cfg: dict[str, Any] = load_config(repo, src)
    problems: list[str] = []
    if not supported(cfg["rulebook_version"], src):
        problems.append(
            f"Rulebook {cfg['rulebook_version']} is no longer supported. Merge the update PR."
        )
    try:
        expected = plan(repo, cfg, src)
    except CapError as exc:
        return [*problems, exc.message]
    problems += _file_problems(repo, expected)
    problems += _orphans(repo, src, expected)
    problems += _local_rule_mentions(repo, src)
    problems += _unapproved_skills(repo, src)
    return problems
