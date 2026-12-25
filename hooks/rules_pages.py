"""MkDocs hook that builds the rules catalogue and data tables from the central repository.

The rule pages under ``reference/rules/`` are generated at build time from ``rules/*.yaml`` so
the site never drifts from the rulebook. Hand-written pages can also embed live tables with an
HTML comment marker, for example ``<!-- ks:rules pack=java -->``. Supported markers:

- ``ks:rules pack=<pack>``: one row per live rule of a pack;
- ``ks:locked``: every rule with ``overridable: false``;
- ``ks:counts``: live rule counts per pack against the caps;
- ``ks:examples`` or ``ks:examples stack=<stack>``: golden examples and the rules they show;
- ``ks:skills``: every skill with its stacks, owner and description;
- ``ks:semgrep``: every Semgrep file with its rule IDs and languages;
- ``ks:thresholds``: the thresholds from ``tools/keystone/catalogue.yaml``;
- ``ks:skilltext name=<skill>``: the body of a skill's SKILL.md, headings shown in bold.
"""

from __future__ import annotations

import posixpath
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from mkdocs.exceptions import PluginError
from mkdocs.structure.files import File, Files

PACKS = ("core", "java", "react", "python", "go", "node", "rust")
PACK_TITLES = {
    "core": "Core",
    "java": "Java",
    "react": "React",
    "python": "Python",
    "go": "Go",
    "node": "Node.js",
    "rust": "Rust",
}
RULES_DIR = "reference/rules"
MARKER = re.compile(
    r"^(?P<indent>[ \t]*)<!--\s*ks:(?P<name>[a-z]+)(?P<args>(?:\s+[a-z]+=[\w.-]+)*)\s*-->",
    re.M,
)
THRESHOLD = re.compile(r"`([A-Z_]+)`")
RULE_ID = re.compile(r"\b(?:CORE|JAVA|REACT|PY|GO|NODE|RUST)-\d{3}\b")
REPO_BLOB = "https://github.com/balrajsingh165/Keystone/blob/main/"


def _root(config: Any) -> Path:  # noqa: ANN401
    """Return the repository root: the folder that holds mkdocs.yml."""
    return Path(config["config_file_path"]).resolve().parent


def _load_yaml(path: Path) -> Any:  # noqa: ANN401
    """Parse a YAML file whose first lines may be a generated-header comment."""
    if not path.is_file():
        raise PluginError(f"rules_pages: {path} not found")
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    body = "\n".join(line for line in text.split("\n") if not line.startswith("# GENERATED"))
    try:
        return yaml.safe_load(body)
    except yaml.YAMLError as exc:
        raise PluginError(f"rules_pages: {path} is not valid YAML: {exc}") from exc


@lru_cache(maxsize=4)
def _data(root_text: str, stamp: float) -> dict[str, Any]:
    """Load every input once per change of the rules folder; ``stamp`` invalidates the cache."""
    root = Path(root_text)
    rules: dict[str, list[dict[str, Any]]] = {}
    for pack in PACKS:
        loaded = _load_yaml(root / "rules" / f"{pack}.yaml") or []
        if not isinstance(loaded, list):
            raise PluginError(f"rules_pages: rules/{pack}.yaml is not a list of rules")
        rules[pack] = [r for r in loaded if isinstance(r, dict) and r.get("id")]
    catalogue = _load_yaml(root / "tools" / "keystone" / "catalogue.yaml") or {}
    return {
        "rules": rules,
        "catalogue": catalogue,
        "examples": _examples(root),
        "traps": _traps(root),
        "skills": _skills(root, catalogue),
        "semgrep": _semgrep(root),
    }


def _stamp(root: Path) -> float:
    """Return the newest modification time of the inputs, to refresh the cache in serve mode."""
    folders = ("rules", "skills", "examples", "gate/semgrep", "evals/tasks")
    times = [root.joinpath("tools", "keystone", "catalogue.yaml").stat().st_mtime]
    for folder in folders:
        base = root / folder
        if base.is_dir():
            times += [p.stat().st_mtime for p in base.rglob("*") if p.is_file()]
    return max(times)


def _load(config: Any) -> dict[str, Any]:  # noqa: ANN401
    """Return the cached data for this build."""
    root = _root(config)
    return _data(str(root), _stamp(root))


def _examples(root: Path) -> list[dict[str, Any]]:
    """Return every golden example with its stack and the rule IDs on its Demonstrates line."""
    found: list[dict[str, Any]] = []
    base = root / "examples"
    for path in sorted(p for p in base.glob("*/*") if p.is_file()):
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        first = next((ln for ln in lines if "Demonstrates:" in ln), "")
        found.append(
            {
                "stack": path.parent.name,
                "name": path.name,
                "path": path.relative_to(root).as_posix(),
                "rules": RULE_ID.findall(first),
                "lines": len(lines),
            }
        )
    return found


def _traps(root: Path) -> dict[str, list[str]]:
    """Return evaluation task IDs keyed by the rule each task traps."""
    traps: dict[str, list[str]] = {}
    for path in sorted((root / "evals" / "tasks").glob("*/*.yaml")):
        task = _load_yaml(path) or {}
        for trap in task.get("traps") or []:
            traps.setdefault(str(trap.get("rule")), []).append(str(task.get("id", path.stem)))
    return traps


def _skill_body(text: str) -> str:
    """Return a SKILL.md without frontmatter, header or title; other headings become bold lines."""
    body = re.sub(r"^---\n.*?\n---\n", "", text, count=1, flags=re.S)
    lines = [ln for ln in body.split("\n") if "GENERATED by keystone v" not in ln]
    shown = [
        f"**{ln.lstrip('#').strip()}**" if ln.startswith("##") else ln
        for ln in lines
        if not ln.startswith("# ")
    ]
    return "\n".join(shown).strip("\n")


def _skills(root: Path, catalogue: dict[str, Any]) -> list[dict[str, Any]]:
    """Return every skill with its frontmatter description and its catalogue entry."""
    found: list[dict[str, Any]] = []
    meta = catalogue.get("skills") or {}
    for folder in sorted(p for p in (root / "skills").iterdir() if p.is_dir()):
        text = (folder / "SKILL.md").read_text(encoding="utf-8").replace("\r\n", "\n")
        match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        front = yaml.safe_load(match.group(1)) if match else {}
        entry = meta.get(folder.name) or {}
        found.append(
            {
                "name": folder.name,
                "description": str(front.get("description", "")),
                "stacks": list(entry.get("stacks") or []),
                "owner": str(entry.get("owner", "")),
                "lines": len(text.rstrip("\n").split("\n")),
                "body": _skill_body(text),
            }
        )
    return found


def _semgrep(root: Path) -> list[dict[str, Any]]:
    """Return every Semgrep config file with its rule IDs and languages."""
    found: list[dict[str, Any]] = []
    for path in sorted((root / "gate" / "semgrep").glob("*.yaml")):
        document = _load_yaml(path) or {}
        rules = document.get("rules") or []
        languages = sorted({lang for r in rules for lang in (r.get("languages") or [])})
        found.append(
            {
                "file": path.name,
                "ids": [str(r.get("id")) for r in rules],
                "languages": languages,
            }
        )
    return found


def _cell(text: str) -> str:
    """Return text that is safe inside a Markdown table cell."""
    return " ".join(str(text).split()).replace("|", "\\|")


def _rule_text(text: str, thresholds: dict[str, Any]) -> str:
    """Replace threshold names with their values, as AGENTS.md shows them."""
    return THRESHOLD.sub(lambda m: str(thresholds.get(m.group(1), m.group(0))), str(text))


def _pack_of(rule_id: str) -> str:
    """Return the pack file name for a rule ID."""
    prefix = rule_id.split("-")[0].lower()
    return {"py": "python"}.get(prefix, prefix)


def _link(rule_id: str, from_src: str) -> str:
    """Return a Markdown link to a rule's card, relative to the page being built."""
    target = f"{RULES_DIR}/{_pack_of(rule_id)}.md"
    here = posixpath.dirname(from_src)
    relative = posixpath.relpath(target, here or ".")
    return f"[{rule_id}]({relative}#{rule_id.lower()})"


def _severity_badge(rule: dict[str, Any]) -> str:
    """Return the severity badge, or the retired or trial badge when that is what counts."""
    if rule.get("status") == "retired":
        return '<span class="ks-badge ks-badge--retired">Retired</span>'
    severity = str(rule.get("severity", ""))
    badge = f'<span class="ks-badge ks-badge--{severity}">{severity.capitalize()}</span>'
    if rule.get("status") == "trial":
        badge += ' <span class="ks-badge ks-badge--trial">Trial</span>'
    return badge


def _locked_badge(rule: dict[str, Any]) -> str:
    """Return the badge for a rule that no lower layer, override or skip can weaken."""
    if rule.get("overridable") is False:
        return ' <span class="ks-badge ks-badge--locked">:material-lock: Locked</span>'
    return ""


def _group_badge(rule: dict[str, Any]) -> str:
    """Return the rule-group badge."""
    return f'<span class="ks-badge ks-badge--group">{rule.get("group", "base")}</span>'


def _enforcement(rule: dict[str, Any]) -> str:
    """Return the enforcement entries as a Markdown list."""
    entries = rule.get("enforcement") or []
    if not entries:
        return "None listed."
    items: list[str] = []
    for entry in entries:
        kind = f"`{entry.get('type')}`"
        ref = entry.get("ref")
        if ref:
            items.append(f"- {kind}: [`{ref}`]({REPO_BLOB}{ref.replace('#', '%23', 1)})")
        elif entry.get("owner"):
            items.append(f"- {kind}, owner `{entry.get('owner')}`")
        else:
            items.append(f"- {kind}")
    return "\n".join(items)


def _card(rule: dict[str, Any], data: dict[str, Any], src: str) -> str:
    """Return one rule as a card with every field of the rule schema."""
    thresholds = data["catalogue"].get("thresholds") or {}
    rid = str(rule["id"])
    status = str(rule.get("status", ""))
    kind = "retired" if status == "retired" else str(rule.get("severity", ""))
    badges = _severity_badge(rule) + " " + _group_badge(rule) + _locked_badge(rule)
    demonstrated = [e for e in data["examples"] if rid in e["rules"]]
    traps = data["traps"].get(rid, [])
    parts = [
        f'<div class="ks-rule ks-rule--{kind}" markdown>',
        "",
        f"### {rid} {{ #{rid.lower()} }}",
        "",
        badges,
        "",
    ]
    if status == "retired":
        replaced = rule.get("replaced_by")
        title = f"Retired in {rule.get('retired_in', '?')}"
        note = f"Replaced by {_link(str(replaced), src)}. " if replaced else ""
        note += "A retired rule is never rendered, and its ID is never reused."
        parts += [f'!!! note "{title}"', f"    {note}", ""]
    parts += [_rule_text(rule.get("text", ""), thresholds), "{ .ks-rule__text }", ""]
    fields = [
        ("Why", _rule_text(rule.get("why", ""), thresholds)),
        ("Enforced by", _rule_text(rule.get("enforced_by", ""), thresholds) or "Not enforced"),
        ("Enforcement entries", _enforcement(rule)),
        ("Owner", f"`{rule.get('owner', '')}`"),
        ("Applies to", ", ".join(f"`{s}`" for s in rule.get("applies_to") or [])),
        ("Origin", str(rule.get("origin", ""))),
        (
            "Lifecycle",
            f"`{status}` since {rule.get('since', '?')}"
            + (f" · review by {rule.get('review_by')}" if rule.get("review_by") else ""),
        ),
    ]
    if demonstrated:
        names = ", ".join(f"`{e['stack']}/{e['name']}`" for e in demonstrated)
        fields.append(("Golden examples", names))
    if traps:
        fields.append(("Evaluation traps", ", ".join(f"`{t}`" for t in traps)))
    for label, value in fields:
        body = "\n".join("    " + line if line else "" for line in value.split("\n"))
        parts += [label, ":" + body[1:], ""]
    parts += ["</div>", ""]
    return "\n".join(parts)


def _pack_page(pack: str, data: dict[str, Any]) -> str:
    """Return the Markdown of one pack's catalogue page."""
    src = f"{RULES_DIR}/{pack}.md"
    rules = sorted(data["rules"][pack], key=lambda r: (r.get("status") == "retired", r["id"]))
    live = [r for r in rules if r.get("status") != "retired"]
    must = sum(1 for r in live if r.get("severity") == "must")
    should = sum(1 for r in live if r.get("severity") == "should")
    locked = sum(1 for r in live if r.get("overridable") is False)
    thresholds = data["catalogue"].get("thresholds") or {}
    cap = thresholds.get("MAX_CORE_RULES" if pack == "core" else "MAX_STACK_RULES", "?")
    title = PACK_TITLES[pack]
    lines = [
        f"# {title} rules",
        "",
        f'<p class="lead">Generated at build time from <code>rules/{pack}.yaml</code>. '
        "Rule text is canonical: it is exactly what the AI sees in <code>AGENTS.md</code>, "
        "with threshold names replaced by their values.</p>",
        "",
        '<div class="ks-stats" markdown>',
        f'<div class="ks-stat"><strong>{len(live)}</strong>'
        f"<span>live rules (cap {cap})</span></div>",
        f'<div class="ks-stat"><strong>{must}</strong><span>Must</span></div>',
        f'<div class="ks-stat"><strong>{should}</strong><span>Should</span></div>',
        f'<div class="ks-stat"><strong>{locked}</strong>'
        "<span>locked (overridable: false)</span></div>",
        "</div>",
        "",
        "| ID | Severity | Group | Rule |",
        "|---|---|---|---|",
    ]
    for rule in rules:
        text = _cell(_rule_text(rule.get("text", ""), thresholds))
        severity = _severity_badge(rule) + _locked_badge(rule)
        lines.append(
            f"| [{rule['id']}](#{rule['id'].lower()}) | {severity} | {rule.get('group')} | {text} |"
        )
    lines += ["", "## Rules", ""]
    lines += [_card(rule, data, src) for rule in rules]
    return "\n".join(lines) + "\n"


def _counts_table(data: dict[str, Any], prefix: str = "") -> str:
    """Return the live rule counts per pack; ``prefix`` is the path to the rules folder."""
    thresholds = data["catalogue"].get("thresholds") or {}
    rows = ["| Pack | Live rules | Must | Should | Locked | Cap |", "|---|---|---|---|---|---|"]
    for pack in PACKS:
        live = [r for r in data["rules"][pack] if r.get("status") != "retired"]
        cap = thresholds.get("MAX_CORE_RULES" if pack == "core" else "MAX_STACK_RULES", "?")
        rows.append(
            f"| [{PACK_TITLES[pack]}]({prefix}{pack}.md) | {len(live)} "
            f"| {sum(1 for r in live if r.get('severity') == 'must')} "
            f"| {sum(1 for r in live if r.get('severity') == 'should')} "
            f"| {sum(1 for r in live if r.get('overridable') is False)} | {cap} |"
        )
    return "\n".join(rows)


def _index_page(data: dict[str, Any]) -> str:
    """Return the Markdown of the catalogue overview page."""
    total = sum(1 for pack in PACKS for r in data["rules"][pack] if r.get("status") != "retired")
    lines = [
        "# Rules catalogue",
        "",
        f'<p class="lead">{total} live rules in seven packs, generated at build time from '
        "<code>rules/*.yaml</code>. A single-stack repository receives the core pack plus its "
        "stack pack; a <code>generic</code> repository receives the core pack only.</p>",
        "",
        "## Counts",
        "",
        _counts_table(data),
        "",
        "## How to read a rule",
        "",
        "| Badge | Meaning |",
        "|---|---|",
        '| <span class="ks-badge ks-badge--must">Must</span> | Breaking it blocks the merge '
        "once the gate is in block mode. Listed under *Non-negotiable rules* in `AGENTS.md`. |",
        '| <span class="ks-badge ks-badge--should">Should</span> | Strong default; a deviation '
        "needs a reason in the PR. Listed under *Strong defaults*. |",
        '| <span class="ks-badge ks-badge--trial">Trial</span> | A new rule shipped at Should '
        "with its check in observe mode. |",
        '| <span class="ks-badge ks-badge--locked">:material-lock: Locked</span> | '
        "`overridable: false`. No override, skip flag or local file can weaken it. |",
        '| <span class="ks-badge ks-badge--group">nasa</span> | The rule group, used by '
        "`skip.rule_groups`. `base` rules cannot be skipped as a group. |",
        '| <span class="ks-badge ks-badge--retired">Retired</span> | Never rendered; the ID '
        "is never reused. |",
        "",
        "## Every live rule",
        "",
        "| ID | Severity | Group | Rule |",
        "|---|---|---|---|",
    ]
    thresholds = data["catalogue"].get("thresholds") or {}
    src = f"{RULES_DIR}/index.md"
    for pack in PACKS:
        for rule in sorted(data["rules"][pack], key=lambda r: r["id"]):
            if rule.get("status") == "retired":
                continue
            text = _cell(_rule_text(rule.get("text", ""), thresholds))
            lines.append(
                f"| {_link(rule['id'], src)} | {_severity_badge(rule)}{_locked_badge(rule)} "
                f"| {rule.get('group')} | {text} |"
            )
    return "\n".join(lines) + "\n"


def _rules_table(data: dict[str, Any], pack: str, src: str) -> str:
    """Return a compact table of one pack's live rules for a hand-written page."""
    if pack not in data["rules"]:
        raise PluginError(f"rules_pages: unknown pack {pack!r} in {src}")
    thresholds = data["catalogue"].get("thresholds") or {}
    rows = ["| ID | Severity | Rule | Enforced by |", "|---|---|---|---|"]
    for rule in sorted(data["rules"][pack], key=lambda r: r["id"]):
        if rule.get("status") == "retired":
            continue
        rows.append(
            f"| {_link(rule['id'], src)} | {_severity_badge(rule)}{_locked_badge(rule)} "
            f"| {_cell(_rule_text(rule.get('text', ''), thresholds))} "
            f"| {_cell(_rule_text(rule.get('enforced_by', ''), thresholds))} |"
        )
    return "\n".join(rows)


def _locked_table(data: dict[str, Any], src: str) -> str:
    """Return every live rule with overridable: false."""
    thresholds = data["catalogue"].get("thresholds") or {}
    rows = ["| ID | Rule | Enforced by |", "|---|---|---|"]
    for pack in PACKS:
        for rule in sorted(data["rules"][pack], key=lambda r: r["id"]):
            if rule.get("overridable") is False and rule.get("status") != "retired":
                rows.append(
                    f"| {_link(rule['id'], src)} "
                    f"| {_cell(_rule_text(rule.get('text', ''), thresholds))} "
                    f"| {_cell(rule.get('enforced_by', ''))} |"
                )
    return "\n".join(rows)


def _examples_table(data: dict[str, Any], stack: str | None, src: str) -> str:
    """Return the golden examples, for one stack or all of them."""
    head = "| Example | Demonstrates | Lines |" if stack else "| Stack | Example | Demonstrates |"
    rows = [head, "|---|---|---|"]
    for example in data["examples"]:
        if stack and example["stack"] != stack:
            continue
        links = ", ".join(_link(rid, src) for rid in example["rules"])
        name = f"[`{example['name']}`]({REPO_BLOB}{example['path']})"
        if stack:
            rows.append(f"| {name} | {links} | {example['lines']} |")
        else:
            rows.append(f"| {example['stack']} | {name} | {links} |")
    return "\n".join(rows)


def _skills_table(data: dict[str, Any]) -> str:
    """Return every skill with its stacks, owner and description."""
    rows = ["| Skill | Stacks | Owner | Use when (its description) |", "|---|---|---|---|"]
    for skill in data["skills"]:
        stacks = skill["stacks"]
        shown = "all" if len(stacks) >= 7 else ", ".join(f"`{s}`" for s in stacks)
        rows.append(
            f"| `{skill['name']}` | {shown} | `{skill['owner']}` | {_cell(skill['description'])} |"
        )
    return "\n".join(rows)


def _semgrep_table(data: dict[str, Any]) -> str:
    """Return every Semgrep file with its rule IDs and languages."""
    total = sum(len(item["ids"]) for item in data["semgrep"])
    rows = [
        f"{total} Semgrep rules in {len(data['semgrep'])} files.",
        "",
        "| File | Semgrep rule IDs | Languages |",
        "|---|---|---|",
    ]
    for item in data["semgrep"]:
        ids = "<br>".join(f"`{i}`" for i in item["ids"])
        languages = ", ".join(item["languages"])
        link = f"[`{item['file']}`]({REPO_BLOB}gate/semgrep/{item['file']})"
        rows.append(f"| {link} | {ids} | {languages} |")
    return "\n".join(rows)


def _thresholds_table(data: dict[str, Any]) -> str:
    """Return the thresholds and limits from catalogue.yaml."""
    rows = ["| Name | Value |", "|---|---|"]
    for name, value in (data["catalogue"].get("thresholds") or {}).items():
        rows.append(f"| `{name}` | {value} |")
    for name, value in (data["catalogue"].get("limits") or {}).items():
        rows.append(f"| `limits.{name}` | {value} |")
    return "\n".join(rows)


def _skill_text(data: dict[str, Any], name: str, src: str) -> str:
    """Return the body of one skill for the skills reference page."""
    for skill in data["skills"]:
        if skill["name"] == name:
            return skill["body"]
    raise PluginError(f"rules_pages: unknown skill {name!r} in {src}")


def _expand(match: re.Match[str], data: dict[str, Any], src: str) -> str:
    """Return the table for one marker."""
    args = dict(part.split("=", 1) for part in match.group("args").split())
    name = match.group("name")
    builders = {
        "rules": lambda: _rules_table(data, args.get("pack", ""), src),
        "locked": lambda: _locked_table(data, src),
        "counts": lambda: _counts_table(
            data, posixpath.relpath(RULES_DIR, posixpath.dirname(src) or ".") + "/"
        ),
        "examples": lambda: _examples_table(data, args.get("stack"), src),
        "skills": lambda: _skills_table(data),
        "semgrep": lambda: _semgrep_table(data),
        "thresholds": lambda: _thresholds_table(data),
        "skilltext": lambda: _skill_text(data, args.get("name", ""), src),
    }
    if name not in builders:
        raise PluginError(f"rules_pages: unknown marker ks:{name} in {src}")
    indent = match.group("indent")
    return "\n".join(indent + line if line else "" for line in builders[name]().split("\n"))


def on_files(files: Files, config: Any, **_: Any) -> Files:  # noqa: ANN401
    """Add the generated catalogue pages to the build."""
    data = _load(config)
    files.append(File.generated(config, f"{RULES_DIR}/index.md", content=_index_page(data)))
    for pack in PACKS:
        page = _pack_page(pack, data)
        files.append(File.generated(config, f"{RULES_DIR}/{pack}.md", content=page))
    return files


def on_page_markdown(markdown: str, page: Any, config: Any, **_: Any) -> str:  # noqa: ANN401
    """Replace every ks: marker in a hand-written page with its live table."""
    if "ks:" not in markdown:
        return markdown
    data = _load(config)
    src = page.file.src_uri
    return MARKER.sub(lambda m: _expand(m, data, src), markdown)
