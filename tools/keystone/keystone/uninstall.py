"""``keystone uninstall``: take Keystone out of a repository and put the team's files back.

Only files Keystone wrote are removed: those whose generated header still matches their content,
plus ``keystone.yaml`` and the ``.keystone`` folder. A generated file edited by hand since is kept
and reported, because it now holds someone's work. A team file that sync linked to the rules gets
its original back from ``.keystone/backup``, or loses only the link block when it changed since.
Without ``--yes`` nothing is touched and the plan is printed.
"""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from keystone import header as H
from keystone.adopt import LINK_END, LINK_START
from keystone.backup import original
from keystone.config import CONFIG_FILE
from keystone.errors import ConfigError
from keystone.scan import GIT_SAFE_OPTIONS
from keystone.source import Source
from keystone.sync import candidates, read

KEYSTONE_DIR = ".keystone"
GIT_TIMEOUT_SECONDS = 30


@dataclass
class UninstallPlan:
    """What uninstall would do in one repository."""

    repo: Path
    remove: list[str] = field(default_factory=list)
    kept: list[str] = field(default_factory=list)
    unlink: list[str] = field(default_factory=list)
    handwritten: list[str] = field(default_factory=list)
    folder_files: int = 0


@dataclass
class UninstallResult:
    """What uninstall did: files removed, team files restored or only unlinked."""

    removed: list[str] = field(default_factory=list)
    restored: list[str] = field(default_factory=list)
    unlinked: list[str] = field(default_factory=list)


def git_root(path: Path) -> Path | None:
    """Return the top folder of the git work tree holding ``path``, or None outside one."""
    args = ["git", *GIT_SAFE_OPTIONS, "rev-parse", "--show-toplevel"]
    try:
        done = subprocess.run(  # noqa: S603
            args, cwd=path, capture_output=True, timeout=GIT_TIMEOUT_SECONDS, check=False
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    text = done.stdout.decode("utf-8", "replace").strip()
    return Path(text).resolve() if done.returncode == 0 and text else None


def target(path: Path) -> Path:
    """Return the repository to uninstall from, or raise when it is not a Keystone repository."""
    if not path.is_dir():
        raise ConfigError(f"Config error: {path} is not a folder.")
    root = git_root(path)
    if root is None:
        raise ConfigError(f"Config error: {path} is not inside a git repository.")
    if not (root / CONFIG_FILE).is_file():
        raise ConfigError(f"Config error: Keystone is not set up in {root}: no {CONFIG_FILE}.")
    return root


def _inside_keystone_dir(rel: str) -> bool:
    return rel == KEYSTONE_DIR or rel.startswith(KEYSTONE_DIR + "/")


def _team_files_in_folder(repo: Path) -> list[str]:
    """Return the files under .keystone that carry no generated header: the team wrote them."""
    folder = repo / KEYSTONE_DIR
    return [
        path.relative_to(repo).as_posix()
        for path in sorted(folder.rglob("*"))
        if path.is_file() and not H.has_header(read(path))
    ]


def plan_uninstall(repo: Path, src: Source) -> UninstallPlan:
    """Sort every file Keystone manages into remove, keep and unlink, changing nothing."""
    plan = UninstallPlan(repo=repo, remove=[CONFIG_FILE])
    for rel in candidates(repo, src):
        if _inside_keystone_dir(rel):
            continue
        text = read(repo / rel)
        if H.has_header(text):
            (plan.remove if H.is_intact(text) else plan.kept).append(rel)
        elif LINK_START in text:
            plan.unlink.append(rel)
    folder = repo / KEYSTONE_DIR
    if folder.is_dir():
        plan.folder_files = sum(1 for p in folder.rglob("*") if p.is_file())
        plan.handwritten = _team_files_in_folder(repo)
    return plan


def without_link(text: str) -> str:
    """Return the text with Keystone's link block and the blank lines before it taken out."""
    start, end = text.find(LINK_START), text.find(LINK_END)
    if start == -1 or end < start:
        return text
    before = text[:start].rstrip("\n")
    after = text[end + len(LINK_END) :].lstrip("\n")
    if not before:
        return after
    return before + ("\n\n" + after if after.strip() else "\n")


def _remove_empty_parents(path: Path, repo: Path) -> None:
    parent = path.parent
    while parent != repo and parent.is_dir() and not any(parent.iterdir()):
        parent.rmdir()
        parent = parent.parent


def _put_back(repo: Path, rel: str, saved: bytes | None) -> bool:
    """Write the team file back; True when the saved original was restored byte for byte."""
    path = repo / rel
    stripped = without_link(read(path))
    if saved is not None:
        kept = H.normalise(saved.decode("utf-8", "replace"))
        if kept.rstrip("\n") == stripped.rstrip("\n"):
            path.write_bytes(saved)
            return True
    path.write_text(stripped, encoding="utf-8", newline="\n")
    return False


def apply_uninstall(plan: UninstallPlan) -> UninstallResult:
    """Carry out the plan: put team files back, remove Keystone's files and its folder."""
    repo = plan.repo
    saved = {rel: original(repo, rel) for rel in plan.unlink}
    result = UninstallResult()
    for rel in plan.unlink:
        (result.restored if _put_back(repo, rel, saved[rel]) else result.unlinked).append(rel)
    for rel in plan.remove:
        path = repo / rel
        if path.is_file():
            path.unlink()
            _remove_empty_parents(path, repo)
            result.removed.append(rel)
    folder = repo / KEYSTONE_DIR
    if folder.is_dir():
        shutil.rmtree(folder)
        result.removed.append(KEYSTONE_DIR + "/")
    return result


def describe(plan: UninstallPlan) -> list[str]:
    """Return the dry-run lines for a plan."""
    lines = [f"Remove (written by Keystone): {rel}" for rel in plan.remove]
    if plan.folder_files:
        lines.append(
            f"Remove folder: {KEYSTONE_DIR}/ ({plan.folder_files} files, "
            "including .keystone/repo.md and any baselines)"
        )
    lines += [
        f"Remove (written by your team, recoverable from git history): {rel}"
        for rel in plan.handwritten
    ]
    lines += [f"Restore (take out the Keystone link block): {rel}" for rel in plan.unlink]
    lines += [
        f"Keep (edited by hand after Keystone wrote it; delete it yourself if unused): {rel}"
        for rel in plan.kept
    ]
    return lines
