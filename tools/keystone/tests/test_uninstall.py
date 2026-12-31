"""Tests for ``keystone uninstall`` and the machine list behind ``keystone repos``."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from keystone import machine
from keystone.cli import main
from keystone.errors import EXIT_CONFIG, EXIT_OK
from keystone.uninstall import without_link

from .conftest import CENTRAL, base_config, make_repo

TEAM_NOTES = "# Team notes\r\nKeep the build green.\r\n"


def run(repo: Path, *args: str) -> int:
    return main(["--source", str(CENTRAL), "--repo", str(repo), *args])


def git_repo(root: Path) -> Path:
    repo = make_repo(root, base_config())
    subprocess.run(["git", "init", "-q", str(repo)], check=True)  # noqa: S603, S607
    return repo


def files(repo: Path) -> set[str]:
    return {
        p.relative_to(repo).as_posix()
        for p in repo.rglob("*")
        if p.is_file() and ".git" not in p.relative_to(repo).parts
    }


def test_uninstall_restores_the_team_file_and_removes_the_rest(tmp_path: Path) -> None:
    repo = git_repo(tmp_path / "team")
    (repo / "CLAUDE.md").write_bytes(TEAM_NOTES.encode())
    (repo / "src").mkdir()
    (repo / "src" / "app.py").write_text("print('hi')\n", encoding="utf-8")
    assert run(repo, "sync") == EXIT_OK
    assert b"keystone:link" in (repo / "CLAUDE.md").read_bytes()
    before = files(repo)
    assert run(repo, "uninstall") == EXIT_OK
    assert files(repo) == before
    assert run(repo / "src", "uninstall", "--yes") == EXIT_OK
    assert files(repo) == {"CLAUDE.md", "src/app.py"}
    assert (repo / "CLAUDE.md").read_bytes() == TEAM_NOTES.encode()


def test_uninstall_keeps_hand_edited_generated_files(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = git_repo(tmp_path / "team")
    assert run(repo, "sync") == EXIT_OK
    agents = repo / "AGENTS.md"
    agents.write_text(agents.read_text(encoding="utf-8") + "\nmy own line\n", encoding="utf-8")
    assert run(tmp_path, "uninstall", "--path", str(repo), "--yes") == EXIT_OK
    assert agents.is_file()
    assert not (repo / "keystone.yaml").exists()
    assert not (repo / ".keystone").exists()
    assert "Kept AGENTS.md" in capsys.readouterr().out


def test_dry_run_names_team_files_inside_the_keystone_folder(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = git_repo(tmp_path / "team")
    team_rules = repo / ".keystone" / "rules" / "team.yaml"
    team_rules.parent.mkdir(parents=True)
    team_rules.write_text("rules: []\n", encoding="utf-8")
    assert run(repo, "uninstall") == EXIT_OK
    output = capsys.readouterr().out
    assert (
        "Remove (written by your team, recoverable from git history): .keystone/rules/team.yaml"
        in output
    )
    assert "recoverable from git history): .keystone/repo.md" in output
    assert team_rules.is_file()


def test_uninstall_refuses_outside_a_keystone_repository(tmp_path: Path) -> None:
    plain = tmp_path / "plain"
    plain.mkdir()
    subprocess.run(["git", "init", "-q", str(plain)], check=True)  # noqa: S603, S607
    assert run(plain, "uninstall", "--yes") == EXIT_CONFIG
    assert run(tmp_path, "uninstall", f"--path={tmp_path / 'missing'}") == EXIT_CONFIG


def test_without_link_drops_only_the_block() -> None:
    text = "# Notes\n\n<!-- keystone:link -->\nx\n<!-- /keystone:link -->\n\nTail\n"
    assert without_link(text) == "# Notes\n\nTail\n"
    assert without_link("# Notes\n") == "# Notes\n"


def test_sync_and_init_record_the_repository(tmp_path: Path) -> None:
    repo = git_repo(tmp_path / "team")
    assert run(repo, "sync") == EXIT_OK
    entry = machine.load()[str(repo.resolve())]
    assert entry["stacks"] == "java"
    assert entry["last_sync"] != "never"
    assert machine.rows(machine_source())[0]["state"] == "up to date"
    assert run(repo, "uninstall", "--yes") == EXIT_OK
    assert machine.load() == {}


def machine_source() -> object:
    from keystone.source import Source

    return Source(CENTRAL)


def test_repos_find_lists_states_and_forgets(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = git_repo(tmp_path / "code" / "team")
    gone = git_repo(tmp_path / "code" / "old")
    assert run(repo, "sync") == EXIT_OK
    assert run(repo, "repos", "--find", str(tmp_path / "code")) == EXIT_OK
    (gone / "keystone.yaml").unlink()
    capsys.readouterr()
    assert run(repo, "repos", "--json") == EXIT_OK
    states = {row["path"]: row["state"] for row in json.loads(capsys.readouterr().out)}
    assert states == {str(repo.resolve()): "up to date", str(gone.resolve()): "missing"}
    assert run(repo, "repos", "--forget", str(gone)) == EXIT_OK
    assert list(machine.load()) == [str(repo.resolve())]


def test_machine_list_failure_is_only_a_warning(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    blocker = tmp_path / "not-a-folder"
    blocker.write_text("x", encoding="utf-8")
    monkeypatch.setenv("KEYSTONE_HOME", str(blocker))
    repo = git_repo(tmp_path / "team")
    assert run(repo, "sync") == EXIT_OK
    assert machine.record(repo, {}, synced=True).startswith("Could not update")
