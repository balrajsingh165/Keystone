"""Tests for team rules, the ``keystone rule`` command and ``ai: gate-only`` rules."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from keystone.cli import main
from keystone.errors import EXIT_CONFIG, EXIT_OK, EXIT_VIOLATION
from keystone.lint import gate_only_problem
from keystone.source import Source
from keystone.team_rules import TEAM_FILE

from .conftest import CENTRAL, base_config, make_repo


def run(repo: Path, *args: str) -> int:
    return main(["--source", str(CENTRAL), "--repo", str(repo), *args])


def team_file(repo: Path) -> dict:
    return yaml.safe_load((repo / TEAM_FILE).read_text(encoding="utf-8"))


def add_rule(repo: Path, text: str, *extra: str) -> int:
    return run(repo, "rule", "add", "--text", text, "--why", "Because.", *extra)


def test_rule_add_numbers_rules_and_sync_renders_them(repo: Path) -> None:
    assert add_rule(repo, "Every endpoint has a rate limit.", "--severity", "Must") == EXIT_OK
    assert add_rule(repo, "Prefer records for plain data.", "--applies-to", "java") == EXIT_OK
    rules = team_file(repo)["rules"]
    assert [r["id"] for r in rules] == ["TEAM-001", "TEAM-002"]
    assert rules[0]["severity"] == "must"
    assert rules[1]["enforced_by"] == "reviewer"
    assert run(repo, "check") == EXIT_VIOLATION
    assert run(repo, "sync") == EXIT_OK
    agents = (repo / "AGENTS.md").read_text(encoding="utf-8")
    assert "## Team rules" in agents
    assert "**[TEAM-001]** (Must) Every endpoint has a rate limit." in agents
    assert run(repo, "check") == EXIT_OK


def test_team_rules_for_other_stacks_are_left_out(repo: Path) -> None:
    add_rule(repo, "Use the shared Go client.", "--applies-to", "go")
    run(repo, "sync")
    assert "TEAM-001" not in (repo / "AGENTS.md").read_text(encoding="utf-8")


def test_rule_disable_refuses_locked_and_must_rules(repo: Path) -> None:
    before = (repo / "keystone.yaml").read_text(encoding="utf-8")
    assert run(repo, "rule", "disable", "CORE-005", "--reason", "x") == EXIT_CONFIG
    assert run(repo, "rule", "disable", "CORE-001", "--reason", "x") == EXIT_CONFIG
    assert run(repo, "rule", "disable", "JAVA-009") == EXIT_CONFIG
    assert (repo / "keystone.yaml").read_text(encoding="utf-8") == before


def test_rule_disable_of_overridable_should_writes_an_override(repo: Path) -> None:
    assert run(repo, "rule", "disable", "JAVA-009", "--reason", "Legacy module") == EXIT_OK
    cfg = yaml.safe_load((repo / "keystone.yaml").read_text(encoding="utf-8"))
    assert cfg["overrides"]["disabled_rules"] == [{"id": "JAVA-009", "reason": "Legacy module"}]
    run(repo, "sync")
    assert "JAVA-009" not in (repo / "AGENTS.md").read_text(encoding="utf-8")


def test_rule_edit_tightens_a_central_should_rule_only(repo: Path) -> None:
    assert run(repo, "rule", "edit", "JAVA-009", "--text", "weaker") == EXIT_CONFIG
    assert run(repo, "rule", "edit", "JAVA-009", "--severity", "must") == EXIT_OK
    assert team_file(repo)["tighten"][0]["id"] == "JAVA-009"
    run(repo, "sync")
    agents = (repo / "AGENTS.md").read_text(encoding="utf-8")
    must_part = agents.split("## Strong defaults")[0]
    assert "[JAVA-009]" in must_part
    assert run(repo, "rule", "disable", "JAVA-009", "--reason", "x") == EXIT_CONFIG


def test_rule_edit_and_disable_team_rules(repo: Path) -> None:
    add_rule(repo, "First text.")
    assert run(repo, "rule", "edit", "TEAM-001", "--text", "Second text.") == EXIT_OK
    assert run(repo, "rule", "disable", "team-001", "--reason", "Not needed") == EXIT_OK
    rule = team_file(repo)["rules"][0]
    assert (rule["text"], rule["status"], rule["reason"]) == (
        "Second text.",
        "disabled",
        "Not needed",
    )
    assert run(repo, "rule", "edit", "TEAM-404", "--text", "x") == EXIT_CONFIG


def test_gate_only_team_rule_needs_a_tool(repo: Path) -> None:
    assert add_rule(repo, "Formatted.", "--ai", "gate-only") == EXIT_CONFIG
    assert not (repo / TEAM_FILE).exists()
    assert add_rule(repo, "Formatted.", "--ai", "gate-only", "--enforced-by", "spotless") == 0


def write_layer(path: Path, rule: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump({"rules": [rule]}), encoding="utf-8")


ORG_RULE = {
    "id": "TEAM-001",
    "severity": "must",
    "text": "Log every payout.",
    "why": "Audit.",
    "overridable": False,
}


def test_repo_layer_cannot_weaken_an_org_rule(tmp_path: Path) -> None:
    write_layer(tmp_path / "org" / "rules.yaml", ORG_RULE)
    repo = make_repo(tmp_path / "team", base_config(rules={"org": "../org/rules.yaml"}))
    assert run(repo, "rule", "disable", "TEAM-001", "--reason", "x") == EXIT_CONFIG
    assert run(repo, "rule", "edit", "TEAM-001", "--severity", "should") == EXIT_CONFIG
    assert add_rule(repo, "Repo rule.") == EXIT_OK
    assert team_file(repo)["rules"][0]["id"] == "TEAM-002"
    assert run(repo, "sync") == EXIT_OK
    assert "[TEAM-001]** (Must) Log every payout." in (repo / "AGENTS.md").read_text("utf-8")


def test_missing_or_invalid_rules_files_fail_check(tmp_path: Path) -> None:
    repo = make_repo(tmp_path / "team", base_config(rules={"team": "missing.yaml"}))
    assert run(repo, "check") == EXIT_CONFIG
    repo = make_repo(tmp_path / "other", base_config())
    write_layer(repo / TEAM_FILE, {"id": "BAD-1", "severity": "must", "text": "x", "why": "y"})
    assert run(repo, "check") == EXIT_CONFIG


def test_rule_list_shows_sources_and_json(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    add_rule(repo, "Team rule.")
    run(repo, "rule", "disable", "JAVA-009", "--reason", "x")
    capsys.readouterr()
    assert run(repo, "rule", "list", "--json") == EXIT_OK
    rows = {row["id"]: row for row in json.loads(capsys.readouterr().out)}
    assert rows["TEAM-001"]["source"] == "repo"
    assert rows["JAVA-009"]["status"] == "disabled"
    assert rows["CORE-005"]["overridable"] is False
    assert not any(rid.startswith("GO-") for rid in rows)
    assert run(repo, "rule", "list") == EXIT_OK
    assert "TEAM-001" in capsys.readouterr().out


def test_gate_only_rules_stay_out_of_agents_md(tmp_path: Path) -> None:
    repo = make_repo(tmp_path / "team", base_config(stacks=["go"]))
    assert run(repo, "sync") == EXIT_OK
    agents = (repo / "AGENTS.md").read_text(encoding="utf-8")
    assert "[GO-001]" in agents
    assert "[GO-012]" not in agents


def test_lint_refuses_gate_only_without_an_automated_check(src: Source) -> None:
    ok = {"ai": "gate-only", "overridable": True, "enforcement": [{"type": "ruff", "ref": "x"}]}
    assert gate_only_problem(ok) == ""
    assert gate_only_problem({**ok, "overridable": False})
    assert gate_only_problem({**ok, "enforcement": [{"type": "reviewer"}]})
    assert gate_only_problem({"ai": "include"}) == ""
    marked = [r for rules in src.all_rules().values() for r in rules if r.get("ai") == "gate-only"]
    assert sorted(r["id"] for r in marked) == ["GO-012", "KOTLIN-008", "RUST-009", "SOL-010"]
