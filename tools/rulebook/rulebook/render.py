"""Computes every file a team repository should contain (MASTER.md sections 7 and 10.5).

``plan`` is pure: it reads the source and the team's config and returns {path: content}.
``sync`` writes that plan, ``check`` compares the disk with it, and ``build`` renders samples.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import jinja2

from rulebook import header as H
from rulebook.config import REPO_SECTION_FILE, all_stacks, scopes
from rulebook.errors import CapError, ConfigError
from rulebook.source import Source

RENDERED_STATUSES = {"active", "trial"}
_HASH_SLOT = "sha256:__HASH__"


def _env() -> jinja2.Environment:
    # Output is Markdown for AI tools, not HTML, so HTML autoescaping would corrupt it.
    return jinja2.Environment(
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
        undefined=jinja2.StrictUndefined,
        autoescape=False,  # noqa: S701
    )


def render_template(src: Source, name: str, values: dict[str, Any]) -> str:
    """Render one template from templates/ and fill its header hash."""
    template = _env().from_string(src.template(name))
    text = template.render(RULEBOOK_VERSION=src.version, CONTENT_HASH=_HASH_SLOT, **values)
    return H.stamp_slot(text)


def rule_text(src: Source, text: str) -> str:
    """Replace threshold names such as `MAX_FUNCTION_LINES` with their values from section 1.3."""
    thresholds = src.catalogue["thresholds"]
    return re.sub(r"`([A-Z_]+)`", lambda m: str(thresholds.get(m.group(1), m.group(0))), text)


def disabled_rules(cfg: dict[str, Any], src: Source) -> set[str]:
    """Validate overrides.disabled_rules and return the IDs to leave out (section 10.5 step 4)."""
    known = {r["id"]: r for rules in src.all_rules().values() for r in rules}
    out: set[str] = set()
    for entry in cfg.get("overrides", {}).get("disabled_rules", []) or []:
        rid = entry.get("id")
        rule = known.get(rid)
        if rule is None:
            raise ConfigError(f"Config error: overrides/disabled_rules: unknown rule {rid}")
        if rule["severity"] == "must" or not rule["overridable"]:
            raise ConfigError(
                f"Config error: overrides/disabled_rules: {rid} is a Must or non-overridable rule "
                "and cannot be disabled"
            )
        if not str(entry.get("reason", "")).strip():
            raise ConfigError(f"Config error: overrides/disabled_rules: {rid} needs a reason")
        out.add(rid)
    return out


def effective_severity(rule: dict[str, Any]) -> str:
    """A trial rule ships at Should severity whatever its intended severity (section 5.4)."""
    return "should" if rule["status"] == "trial" else rule["severity"]


def select_rules(
    src: Source, packs: list[str], disabled: set[str]
) -> tuple[list[dict], list[dict]]:
    """Return (must, should) rules for the given packs, core first, each in ID order."""
    must: list[dict] = []
    should: list[dict] = []
    for pack in packs:
        rules = [
            r
            for r in src.rules(pack)
            if r["status"] in RENDERED_STATUSES and r["id"] not in disabled
        ]
        for rule in sorted(rules, key=lambda r: r["id"]):
            shown = {"id": rule["id"], "text": rule_text(src, rule["text"])}
            severity = effective_severity(rule)
            if severity == "must":
                must.append(shown)
            elif severity == "should":
                should.append(shown)
    return must, should


def repo_section(repo: Path, src: Source) -> str:
    """Read .rulebook/repo.md and enforce its line cap (section 10.5 step 5)."""
    path = repo / REPO_SECTION_FILE
    if not path.is_file():
        raise ConfigError(f"Config error: {REPO_SECTION_FILE} not found. Run rulebook init.")
    text = H.normalise(path.read_text(encoding="utf-8")).rstrip("\n")
    cap = int(src.catalogue["thresholds"]["MAX_REPO_SECTION_LINES"])
    lines = len(text.split("\n")) if text else 0
    if lines > cap:
        raise CapError(f"repo.md is {lines} lines; the cap is {cap}.")
    return text


def selected_skills(cfg: dict[str, Any], src: Source) -> list[str]:
    """Skills named in rulebook.yaml, or every skill for the repository's stacks."""
    catalogue = src.catalogue["skills"]
    stacks = set(all_stacks(cfg))
    names = cfg.get("skills") or [
        n for n, meta in catalogue.items() if stacks & set(meta["stacks"])
    ]
    unknown = [n for n in names if n not in catalogue or n not in src.skill_names()]
    if unknown:
        raise ConfigError(f"Config error: skills: unknown skill {unknown[0]}")
    return sorted(names)


def _agents_md(
    src: Source, cfg: dict[str, Any], scope: tuple[str, list[str], bool], ctx: dict
) -> str:
    folder, stacks, include_core = scope
    packs = (["core"] if include_core else []) + stacks
    must, should = select_rules(src, packs, ctx["disabled"])
    name = cfg["repo"]["name"] + (f" ({folder})" if folder else "")
    section = ctx["repo_section"] if not folder else "See `AGENTS.md` at the repository root."
    text = render_template(
        src,
        "AGENTS.md.tmpl",
        {
            "REPO_NAME": name,
            "MUST_RULES": must,
            "SHOULD_RULES": should,
            "REPO_SECTION": section,
            "CMD_BUILD": cfg["commands"]["build"],
            "CMD_TEST": cfg["commands"]["test"],
            "CMD_LINT": cfg["commands"]["lint"],
            "SKILLS": ctx["skills"],
        },
    )
    cap = int(src.catalogue["limits"]["agents_md_max_lines"])
    count = len(text.rstrip("\n").split("\n"))
    if count >= cap:
        where = f"{folder}/AGENTS.md" if folder else "AGENTS.md"
        raise CapError(f"{where} would be {count} lines; it must stay under {cap}.")
    return text


def _join(folder: str, name: str) -> str:
    return f"{folder}/{name}" if folder else name


def _copy(out: dict[str, str], path: str, text: str, version: str) -> None:
    style = H.style_for(path)
    out[path] = H.stamp(text, version, style) if style else text


def _tool_files(out: dict[str, str], src: Source, cfg: dict[str, Any]) -> None:
    options = cfg.get("options", {}) or {}
    targets = src.targets["tools"]
    for tool in sorted(cfg["tools"]):
        for spec in targets[tool]["files"]:
            if spec.get("option") and not options.get(spec["option"]):
                continue
            out[spec["path"]] = render_template(src, spec["template"], {})
    if "claude-code" in cfg["tools"]:
        for folder, _, include_core in scopes(cfg):
            if folder and not include_core:
                out[_join(folder, "CLAUDE.md")] = render_template(src, "CLAUDE.md.tmpl", {})


def _skill_files(out: dict[str, str], src: Source, cfg: dict[str, Any], skills: list[str]) -> None:
    dirs = [src.targets["all"]["skills_dir"]]
    dirs += [src.targets["tools"][t]["skills_dir"] for t in sorted(cfg["tools"])]
    for base in [d for d in dirs if d]:
        for name in skills:
            for rel, text in src.skill_files(name):
                _copy(out, f"{base}/{name}/{rel}", text, src.version)


def _shared_files(out: dict[str, str], src: Source, cfg: dict[str, Any]) -> None:
    examples_dir = src.targets["all"]["examples_dir"]
    for stack in all_stacks(cfg):
        for name, text in src.examples(stack):
            _copy(out, f"{examples_dir}/{stack}/{name}", text, src.version)
    semgrep_dir = src.targets["all"]["semgrep_dir"]
    for name, text in src.semgrep_files():
        _copy(out, f"{semgrep_dir}/{name}", text, src.version)
    scm = src.catalogue["org"]["scm"]
    pr_path = src.targets["scm"][scm]["pull_request_template"]
    _copy(out, pr_path, src.template("PULL_REQUEST_TEMPLATE.md"), src.version)


def plan(repo: Path, cfg: dict[str, Any], src: Source) -> dict[str, str]:
    """Every generated file the repository should hold, as {posix path: content}."""
    skills = selected_skills(cfg, src)
    ctx = {
        "disabled": disabled_rules(cfg, src),
        "repo_section": repo_section(repo, src),
        "skills": [
            {"name": n, "description": src.skill_frontmatter(n)["description"]} for n in skills
        ],
    }
    out: dict[str, str] = {}
    for scope in scopes(cfg):
        out[_join(scope[0], src.targets["all"]["rules_file"])] = _agents_md(src, cfg, scope, ctx)
    _tool_files(out, src, cfg)
    _skill_files(out, src, cfg, skills)
    _shared_files(out, src, cfg)
    return dict(sorted(out.items()))
