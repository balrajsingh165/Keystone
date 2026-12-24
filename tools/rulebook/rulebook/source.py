"""Access to the central rulebook repository: rules, skills, examples, templates and settings."""

from __future__ import annotations

import os
import re
from functools import cached_property
from pathlib import Path
from typing import Any

import yaml

from rulebook import header as H
from rulebook.errors import ConfigError

PACKS = ("core", "java", "react", "python")
STACKS = ("java", "react", "python")
_TOOL_DIR = Path(__file__).resolve().parent.parent


def _looks_like_source(path: Path) -> bool:
    return (
        (path / "MASTER.md").is_file()
        and (path / "rules").is_dir()
        and (path / "VERSION").is_file()
    )


def find_source(explicit: str | None = None) -> Source:
    """Locate the central repository: --source, RULEBOOK_SOURCE, or this package's checkout."""
    candidates = [explicit, os.environ.get("RULEBOOK_SOURCE"), str(_TOOL_DIR.parent.parent)]
    for cand in candidates:
        if cand and _looks_like_source(Path(cand)):
            return Source(Path(cand).resolve())
    raise ConfigError(
        "Config error: rulebook source not found. Pass --source or set RULEBOOK_SOURCE."
    )


def read_text(path: Path) -> str:
    """Read a UTF-8 file with LF line endings."""
    return H.normalise(path.read_text(encoding="utf-8"))


def load_yaml(path: Path) -> Any:  # noqa: ANN401 - YAML documents are untyped by nature
    """Parse a YAML file, ignoring the generated header comment."""
    return yaml.safe_load(read_text(path))


class Source:
    """The central ai-rulebook repository on disk."""

    def __init__(self, root: Path) -> None:
        self.root = root

    @cached_property
    def version(self) -> str:
        """Full release version, e.g. 0.1.0."""
        return read_text(self.root / "VERSION").strip()

    @property
    def minor(self) -> str:
        """major.minor of the release, as pinned in a team's rulebook.yaml."""
        return ".".join(self.version.split(".")[:2])

    @cached_property
    def catalogue(self) -> dict[str, Any]:
        """Thresholds, limits, roles and skill catalogue from tools/rulebook/catalogue.yaml."""
        return load_yaml(self.root / "tools" / "rulebook" / "catalogue.yaml")

    @cached_property
    def targets(self) -> dict[str, Any]:
        """Per-tool output paths from tools/rulebook/targets.yaml."""
        return load_yaml(self.root / "tools" / "rulebook" / "targets.yaml")

    def schema(self, name: str) -> dict[str, Any]:
        """Load a JSON Schema from schema/, as YAML (a superset of JSON)."""
        data = load_yaml(self.root / "schema" / name)
        data.pop("$comment", None)
        return data

    def rules(self, pack: str) -> list[dict[str, Any]]:
        """All rules in one pack, in file order."""
        return load_yaml(self.root / "rules" / f"{pack}.yaml") or []

    def all_rules(self) -> dict[str, list[dict[str, Any]]]:
        """Every pack's rules, keyed by pack name."""
        return {pack: self.rules(pack) for pack in PACKS}

    def template(self, name: str) -> str:
        """A template's text without its central-repository header."""
        return H.strip_header(read_text(self.root / "templates" / name))

    def skill_names(self) -> list[str]:
        """Folder names under skills/, sorted."""
        return sorted(p.name for p in (self.root / "skills").iterdir() if p.is_dir())

    def skill_files(self, name: str) -> list[tuple[str, str]]:
        """(relative path, text) for every file in one skill folder, sorted."""
        base = self.root / "skills" / name
        return [
            (p.relative_to(base).as_posix(), read_text(p))
            for p in sorted(base.rglob("*"))
            if p.is_file()
        ]

    def skill_frontmatter(self, name: str) -> dict[str, Any]:
        """The YAML frontmatter of a skill's SKILL.md."""
        return parse_frontmatter(read_text(self.root / "skills" / name / "SKILL.md"))

    def examples(self, stack: str) -> list[tuple[str, str]]:
        """(file name, text) for every golden example of a stack, sorted."""
        base = self.root / "examples" / stack
        if not base.is_dir():
            return []
        return [(p.name, read_text(p)) for p in sorted(base.iterdir()) if p.is_file()]

    def semgrep_files(self) -> list[tuple[str, str]]:
        """(file name, text) for every Semgrep config the gate ships to team repositories."""
        base = self.root / "gate" / "semgrep"
        return [(p.name, read_text(p)) for p in sorted(base.glob("*.yaml"))]


def parse_frontmatter(text: str) -> dict[str, Any]:
    """Return the YAML frontmatter at the top of a Markdown file, or raise ValueError."""
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        raise ValueError("missing frontmatter")
    data = yaml.safe_load(match.group(1))
    if not isinstance(data, dict):
        raise ValueError("frontmatter is not a mapping")
    return data
