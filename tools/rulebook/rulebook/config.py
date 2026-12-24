"""Loading and validating a team repository's rulebook.yaml (MASTER.md section 10.3)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match

from rulebook import header as H
from rulebook.errors import ConfigError
from rulebook.source import Source

CONFIG_FILE = "rulebook.yaml"
REPO_SECTION_FILE = ".rulebook/repo.md"


def load_config(repo: Path, src: Source) -> dict[str, Any]:
    """Read and validate rulebook.yaml; raise ConfigError naming the bad field."""
    path = repo / CONFIG_FILE
    if not path.is_file():
        raise ConfigError(f"Config error: {CONFIG_FILE} not found. Run rulebook init.")
    try:
        data = yaml.safe_load(H.normalise(path.read_text(encoding="utf-8")))
    except yaml.YAMLError as exc:
        raise ConfigError(f"Config error: {CONFIG_FILE} is not valid YAML ({exc})") from exc
    validator = Draft202012Validator(src.schema("rulebook-config.schema.json"))
    error = best_match(validator.iter_errors(data))
    if error is not None:
        field = "/".join(str(p) for p in error.absolute_path) or "(root)"
        raise ConfigError(f"Config error: {field}: {error.message}")
    return data


def scopes(cfg: dict[str, Any]) -> list[tuple[str, list[str], bool]]:
    """Return (folder, stacks, include_core) for each AGENTS.md to render. Folder "" is the root."""
    if "stacks" in cfg:
        return [("", list(cfg["stacks"]), True)]
    nested = [
        (path.strip("/"), list(stacks), False)
        for path, stacks in sorted(cfg["stacks_by_path"].items())
    ]
    return [("", [], True), *nested]


def all_stacks(cfg: dict[str, Any]) -> list[str]:
    """Every stack the repository uses, sorted."""
    found: set[str] = set()
    for _, stacks, _ in scopes(cfg):
        found.update(stacks)
    return sorted(found)
