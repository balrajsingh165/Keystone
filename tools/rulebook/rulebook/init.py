"""``rulebook init``: creates rulebook.yaml and .rulebook/repo.md in a team repository."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import yaml

from rulebook.config import CONFIG_FILE, REPO_SECTION_FILE
from rulebook.errors import ConfigError
from rulebook.source import STACKS, Source

TOOLS = ("copilot", "claude-code", "cursor", "codex")
Ask = Callable[[str], str]


def _choose(ask: Ask, prompt: str, allowed: tuple[str, ...], given: list[str] | None) -> list[str]:
    values = given or [
        v.strip() for v in ask(f"{prompt} ({', '.join(allowed)}): ").split(",") if v.strip()
    ]
    bad = [v for v in values if v not in allowed]
    if not values or bad:
        raise ConfigError(f"Config error: {prompt.lower()}: choose from {', '.join(allowed)}")
    return values


def initial_config(src: Source, name: str, stacks: list[str], tools: list[str]) -> dict:
    """The starting rulebook.yaml, in the shape of MASTER.md section 10.3."""
    return {
        "rulebook_version": src.minor,
        "stacks": stacks,
        "tools": tools,
        "default_branch": "main",
        "repo": {
            "name": name,
            "owner_team": "<team>",
            "criticality": "medium",
            "critical_paths": [],
        },
        "commands": {
            "build": "<build command>",
            "test": "<test command>",
            "lint": "<lint command>",
        },
        "overrides": {"disabled_rules": []},
        "options": {"copilot_legacy_instructions": False, "cursor_rule_file": False},
    }


def init(
    repo: Path,
    src: Source,
    stacks: list[str] | None = None,
    tools: list[str] | None = None,
    ask: Ask = input,
) -> list[str]:
    """Write the two team-owned files; refuse to overwrite either."""
    for rel in (CONFIG_FILE, REPO_SECTION_FILE):
        if (repo / rel).exists():
            raise ConfigError(f"Config error: {rel} already exists; edit it instead.")
    chosen_stacks = _choose(ask, "Stacks", STACKS, stacks)
    chosen_tools = _choose(ask, "Tools", TOOLS, tools)
    cfg = initial_config(src, repo.resolve().name, chosen_stacks, chosen_tools)
    (repo / CONFIG_FILE).write_text(
        yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8", newline="\n"
    )
    section = repo / REPO_SECTION_FILE
    section.parent.mkdir(parents=True, exist_ok=True)
    section.write_text(src.template("repo.md"), encoding="utf-8", newline="\n")
    return [CONFIG_FILE, REPO_SECTION_FILE]
