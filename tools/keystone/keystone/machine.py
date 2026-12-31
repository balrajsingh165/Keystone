"""``keystone repos``: the list of Keystone repositories on this machine.

``init`` and ``sync`` record each repository in ``repos.json`` in the user's own settings folder.
The list stays on this machine: nothing in it is sent anywhere. ``keystone repos`` shows it with
each repository's current state, worked out offline with the same logic as ``keystone check``.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import sys
import tempfile
from pathlib import Path

import yaml

from keystone import __version__
from keystone.check import check
from keystone.config import CONFIG_FILE
from keystone.errors import KeystoneError
from keystone.source import Source

LIST_FILE = "repos.json"
FIND_MAX_DEPTH = 6
FIND_SKIP = frozenset(
    {".git", "node_modules", ".venv", "venv", "dist", "build", "target", "__pycache__", ".tox"}
)
Entry = dict[str, str]


def home() -> Path:
    """Return the folder that holds the machine list: KEYSTONE_HOME, else the user settings."""
    override = os.environ.get("KEYSTONE_HOME")
    if override:
        return Path(override)
    if sys.platform == "win32" and os.environ.get("APPDATA"):
        return Path(os.environ["APPDATA"]) / "keystone"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "keystone"
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "keystone"


def load() -> dict[str, Entry]:
    """Return the recorded repositories keyed by path; {} when there is no readable list."""
    try:
        data = json.loads((home() / LIST_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    repos = data.get("repos") if isinstance(data, dict) else None
    return repos if isinstance(repos, dict) else {}


def _save(entries: dict[str, Entry]) -> None:
    """Write the list atomically, so a crash never leaves half a file."""
    folder = home()
    folder.mkdir(parents=True, exist_ok=True)
    text = json.dumps({"repos": entries}, indent=2, sort_keys=True) + "\n"
    handle, temp = tempfile.mkstemp(dir=folder, prefix=".repos-", suffix=".json")
    with os.fdopen(handle, "w", encoding="utf-8") as stream:
        stream.write(text)
    os.replace(temp, folder / LIST_FILE)


def _stacks(cfg: dict[str, object]) -> str:
    by_path = cfg.get("stacks_by_path")
    if isinstance(by_path, dict):
        found = {stack for stacks in by_path.values() for stack in stacks}
        return ", ".join(sorted(found))
    stacks = cfg.get("stacks")
    return ", ".join(stacks) if isinstance(stacks, list) else ""


def gate_mode(cfg: dict[str, object]) -> str:
    """Return the gate mode the repository sets, with any per-stage overrides."""
    mode = cfg.get("gate_mode", "default")
    mode = "off" if mode is False else str(mode)
    stages = cfg.get("gate_modes")
    if not isinstance(stages, dict) or not stages:
        return mode
    return f"{mode} ({', '.join(f'{k}={v}' for k, v in sorted(stages.items()))})"


def record(repo: Path, cfg: dict[str, object], synced: bool) -> str:
    """Add or update a repository in the list; return a warning line, or "" when it worked."""
    key = str(repo.resolve())
    try:
        entries = load()
        previous = entries.get(key, {})
        now = dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
        entries[key] = {
            "path": key,
            "pinned": str(cfg.get("keystone_version", "")),
            "tool_version": __version__,
            "stacks": _stacks(cfg),
            "gate_mode": gate_mode(cfg),
            "last_sync": now if synced else previous.get("last_sync", "never"),
        }
        _save(entries)
    except OSError as exc:
        reason = exc.strerror or type(exc).__name__
        return f"Could not update the list of Keystone repositories on this machine ({reason})."
    return ""


def forget(path: Path) -> bool:
    """Remove a repository from the list; True when it was listed."""
    entries = load()
    removed = [k for k in (str(path), str(path.resolve())) if entries.pop(k, None) is not None]
    if removed:
        _save(entries)
    return bool(removed)


def config_of(repo: Path) -> dict[str, object]:
    """Return the repository's keystone.yaml as plain data, or {} when it cannot be read."""
    try:
        data = yaml.safe_load((repo / CONFIG_FILE).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        return {}
    return data if isinstance(data, dict) else {}


def find(root: Path, max_depth: int = FIND_MAX_DEPTH) -> list[Path]:
    """Return every git repository top folder under root that holds a keystone.yaml."""
    found: list[Path] = []
    start = len(root.resolve().parts)
    for current, dirs, files in os.walk(root.resolve()):
        folder = Path(current)
        if CONFIG_FILE in files and (folder / ".git").exists():
            found.append(folder)
            dirs[:] = []
            continue
        deep = len(folder.parts) - start >= max_depth
        dirs[:] = [] if deep else sorted(d for d in dirs if d not in FIND_SKIP)
    return found


def state(path: Path, src: Source) -> str:
    """Return up to date, stale, hand-edited, missing or unreadable for one repository."""
    if not (path / CONFIG_FILE).is_file():
        return "missing"
    try:
        problems, _ = check(path, src)
    except KeystoneError:
        return "unreadable"
    if any(problem.startswith("Hand-edited") for problem in problems):
        return "hand-edited"
    return "stale" if problems else "up to date"


def rows(src: Source) -> list[Entry]:
    """Return every recorded repository with its state, sorted by path."""
    return [
        {**entry, "state": state(Path(entry.get("path", key)), src)}
        for key, entry in sorted(load().items())
    ]
