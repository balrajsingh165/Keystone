"""Rendering every stack and tool combination for inspection (``rulebook build``)."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any

from rulebook import header as H
from rulebook.render import plan
from rulebook.source import STACKS, Source

TOOLS = ("claude-code", "copilot", "codex", "cursor")


def sample_config(src: Source, stack: str, tool: str) -> dict[str, Any]:
    """A representative rulebook.yaml for one stack and one tool, with every option on."""
    return {
        "rulebook_version": src.minor,
        "stacks": [stack],
        "tools": [tool],
        "default_branch": "main",
        "repo": {
            "name": f"sample-{stack}-service",
            "owner_team": "sample-team",
            "criticality": "medium",
        },
        "commands": {
            "build": "<build command>",
            "test": "<test command>",
            "lint": "<lint command>",
        },
        "options": {"copilot_legacy_instructions": True, "cursor_rule_file": True},
    }


def render_samples(src: Source) -> dict[str, dict[str, str]]:
    """Render every combination in memory, using the repo.md template as the repository section."""
    results: dict[str, dict[str, str]] = {}
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        (repo / ".rulebook").mkdir()
        (repo / ".rulebook" / "repo.md").write_text(src.template("repo.md"), encoding="utf-8")
        for stack in STACKS:
            for tool in TOOLS:
                results[f"{stack}/{tool}"] = plan(repo, sample_config(src, stack, tool), src)
    return results


def build(src: Source, out_dir: Path) -> list[tuple[str, int]]:
    """Write every combination under out_dir; return (AGENTS.md path, line count) for each."""
    counts: list[tuple[str, int]] = []
    for combo, files in render_samples(src).items():
        for rel, content in files.items():
            target = out_dir / combo / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8", newline="\n")
        agents = H.normalise(files["AGENTS.md"]).rstrip("\n")
        counts.append((f"{combo}/AGENTS.md", len(agents.split("\n"))))
    return counts
