"""Copies of team files kept before Keystone first changes them, for ``keystone uninstall``.

Sync never replaces a hand-written file, but it adds one marked link block to a team's own
``AGENTS.md``, ``CLAUDE.md``, Copilot or Cursor file. Before it does so the first time, the file
is copied to ``.keystone/backup/<path>`` and listed in ``manifest.json`` with its SHA-256 and the
time, so uninstall can put back exactly what was there.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import shutil
from pathlib import Path

BACKUP_DIR = ".keystone/backup"
MANIFEST = "manifest.json"


def manifest_path(repo: Path) -> Path:
    """Return the path of the backup manifest in a repository."""
    return repo / BACKUP_DIR / MANIFEST


def read_manifest(repo: Path) -> dict[str, dict[str, str]]:
    """Return {path: {"sha256", "saved"}} for every backed-up file, or {} when there is none."""
    path = manifest_path(repo)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    files = data.get("files") if isinstance(data, dict) else None
    return files if isinstance(files, dict) else {}


def back_up(repo: Path, rel: str) -> bool:
    """Copy a team file into the backup folder unless a copy is already kept; True when copied."""
    files = read_manifest(repo)
    source = repo / rel
    if rel in files or not source.is_file():
        return False
    target = repo / BACKUP_DIR / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    files[rel] = {
        "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "saved": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
    }
    manifest = manifest_path(repo)
    manifest.write_text(
        json.dumps({"files": files}, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return True


def original(repo: Path, rel: str) -> bytes | None:
    """Return the backed-up bytes of a team file, or None when no intact copy is kept."""
    entry = read_manifest(repo).get(rel)
    path = repo / BACKUP_DIR / rel
    if not entry or not path.is_file():
        return None
    data = path.read_bytes()
    return data if hashlib.sha256(data).hexdigest() == entry.get("sha256") else None
