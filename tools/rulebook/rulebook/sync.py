"""Writes the plan into a team repository and removes what it no longer produces (10.5)."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from rulebook import header as H
from rulebook.config import load_config
from rulebook.render import plan
from rulebook.source import Source

_SKIP_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "dist",
    "build",
    "target",
    "__pycache__",
    ".idea",
}
_INSTRUCTION_NAMES = {"AGENTS.md", "CLAUDE.md"}


@dataclass
class SyncResult:
    """What sync did, for the summary line and for tests."""

    written: list[str] = field(default_factory=list)
    unchanged: list[str] = field(default_factory=list)
    deleted: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)


def read(path: Path) -> str:
    """Read a file as LF text; undecodable bytes are replaced so a binary never crashes the tool."""
    return H.normalise(path.read_text(encoding="utf-8", errors="replace"))


def managed_dirs(src: Source) -> list[str]:
    """Folders that only the sync tool writes into."""
    dirs = [src.targets["all"][k] for k in ("skills_dir", "examples_dir", "semgrep_dir")]
    dirs += [t["skills_dir"] for t in src.targets["tools"].values() if t["skills_dir"]]
    return sorted(set(dirs))


def managed_files(src: Source) -> list[str]:
    """Single files the sync tool may write, for any tool or SCM."""
    files = [f["path"] for t in src.targets["tools"].values() for f in t["files"]]
    files += [s["pull_request_template"] for s in src.targets["scm"].values()]
    return sorted(set(files))


def _instruction_files(repo: Path) -> list[str]:
    found: list[str] = []
    for current, dirs, files in os.walk(repo):
        dirs[:] = sorted(d for d in dirs if d not in _SKIP_DIRS)
        for name in files:
            if name in _INSTRUCTION_NAMES:
                found.append((Path(current) / name).relative_to(repo).as_posix())
    return found


def candidates(repo: Path, src: Source) -> list[str]:
    """Every existing file in a location the sync tool manages, generated or not."""
    found = set(_instruction_files(repo))
    found.update(f for f in managed_files(src) if (repo / f).is_file())
    for d in managed_dirs(src):
        base = repo / d
        if base.is_dir():
            found.update(p.relative_to(repo).as_posix() for p in base.rglob("*") if p.is_file())
    return sorted(found)


def _remove_empty_parents(path: Path, repo: Path) -> None:
    parent = path.parent
    while parent != repo and parent.is_dir() and not any(parent.iterdir()):
        parent.rmdir()
        parent = parent.parent


def _write_all(repo: Path, expected: dict[str, str], result: SyncResult) -> None:
    for rel, content in expected.items():
        path = repo / rel
        if path.is_file():
            old = read(path)
            if not H.has_header(old):
                result.skipped.append(rel)
                continue
            if old == content:
                result.unchanged.append(rel)
                continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        result.written.append(rel)


def _delete_stale(repo: Path, src: Source, expected: dict[str, str], result: SyncResult) -> None:
    for rel in candidates(repo, src):
        if rel in expected:
            continue
        path = repo / rel
        if H.has_header(read(path)):
            path.unlink()
            _remove_empty_parents(path, repo)
            result.deleted.append(rel)


def sync(repo: Path, src: Source) -> SyncResult:
    """Render every generated file; never touch a file that lacks the generated header."""
    cfg = load_config(repo, src)
    expected = plan(repo, cfg, src)
    result = SyncResult()
    _write_all(repo, expected, result)
    _delete_stale(repo, src, expected, result)
    return result
