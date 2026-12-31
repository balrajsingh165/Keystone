"""Team rules: rules a team adds on top of the central packs (MASTER.md section 10.17).

Rules come in up to three layers, merged in order: an org file and a team file named in
``keystone.yaml`` under ``rules``, then the repository's own ``.keystone/rules/team.yaml``. A
layer may add rules and may tighten a central Should rule to Must. It may never weaken a rule
from an earlier layer: a Must stays Must, a rule with ``overridable: false`` stays as written,
and only an overridable Should may be disabled.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match

from keystone import header as H
from keystone.errors import ConfigError
from keystone.source import Source

TEAM_FILE = ".keystone/rules/team.yaml"
LAYERS = ("org", "team", "repo")
TEAM_PREFIX = "TEAM-"
MANUAL = frozenset({"", "reviewer"})


@dataclass(frozen=True)
class TeamRules:
    """The merged team rules for one repository and the central rules they tighten."""

    rules: tuple[dict[str, Any], ...]
    tightened: frozenset[str]

    def active(self, stacks: list[str]) -> list[dict[str, Any]]:
        """Return the active rules that apply to any of ``stacks``, in ID order."""
        return [
            rule
            for rule in self.rules
            if rule.get("status", "active") == "active"
            and (not rule.get("applies_to") or set(rule["applies_to"]) & {*stacks, "generic"})
        ]


def layer_paths(repo: Path, cfg: dict[str, Any]) -> list[tuple[str, Path]]:
    """Return (layer, path) for each rules file the repository uses, org first."""
    refs = cfg.get("rules") or {}
    found = [(layer, _resolve(repo, refs[layer])) for layer in LAYERS[:2] if refs.get(layer)]
    return [*found, ("repo", repo / TEAM_FILE)]


def _resolve(repo: Path, ref: str) -> Path:
    path = Path(ref)
    return path if path.is_absolute() else repo / path


def read_layer(path: Path, src: Source, required: bool = False) -> dict[str, Any]:
    """Read and validate one rules file; a missing optional file reads as empty."""
    if not path.is_file():
        if required:
            raise ConfigError(f"Config error: rules file {path.as_posix()} not found.")
        return {}
    try:
        data = yaml.safe_load(H.normalise(path.read_text(encoding="utf-8"))) or {}
    except yaml.YAMLError as exc:
        raise ConfigError(f"Config error: {path.name} is not valid YAML ({exc})") from exc
    validator = Draft202012Validator(src.schema("team-rules.schema.json"))
    error = best_match(validator.iter_errors(data))
    if error is not None:
        where = "/".join(str(part) for part in error.absolute_path) or "(root)"
        raise ConfigError(f"Config error: {path.name}: {where}: {error.message}")
    for rule in data.get("rules") or []:
        if rule.get("ai") == "gate-only" and rule.get("enforced_by", "") in MANUAL:
            raise ConfigError(
                f"Config error: {path.name}: {rule['id']} is gate-only but no tool checks it."
            )
    return data


def weakening(old: dict[str, Any], new: dict[str, Any]) -> str:
    """Return how ``new`` would weaken ``old`` from an earlier layer, or "" when it does not."""
    if old.get("overridable", True) is False:
        same = {k: v for k, v in new.items() if k != "severity"}
        if same != {k: v for k, v in old.items() if k not in ("severity", "layer")}:
            return "it cannot be overridden"
    if old["severity"] == "must" and new["severity"] == "should":
        return "a Must rule cannot become Should"
    disabling = new.get("status") == "disabled" and old.get("status", "active") == "active"
    if disabling and (old["severity"] == "must" or old.get("overridable", True) is False):
        return "only an overridable Should rule can be disabled"
    return ""


def _merge(merged: dict[str, dict[str, Any]], rule: dict[str, Any], layer: str) -> None:
    earlier = merged.get(rule["id"])
    problem = weakening(earlier, rule) if earlier and earlier["layer"] != layer else ""
    if problem:
        raise ConfigError(
            f"Config error: the {layer} rules file weakens {rule['id']} from the "
            f"{earlier['layer']} layer: {problem}."
        )
    merged[rule["id"]] = {**rule, "layer": layer}


def _tightened(entries: list[dict[str, Any]], central: dict[str, dict[str, Any]]) -> set[str]:
    found: set[str] = set()
    for entry in entries:
        rule = central.get(entry["id"])
        if rule is None or rule["status"] not in ("active", "trial"):
            raise ConfigError(f"Config error: tighten: {entry['id']} is not a live central rule.")
        found.add(entry["id"])
    return found


def load_team_rules(repo: Path, cfg: dict[str, Any], src: Source) -> TeamRules:
    """Merge every rules layer for the repository, refusing any layer that weakens another."""
    central = {r["id"]: r for rules in src.all_rules().values() for r in rules}
    merged: dict[str, dict[str, Any]] = {}
    tightened: set[str] = set()
    for layer, path in layer_paths(repo, cfg):
        data = read_layer(path, src, required=layer != "repo")
        for rule in data.get("rules") or []:
            _merge(merged, rule, layer)
        tightened |= _tightened(data.get("tighten") or [], central)
    disabled = {e.get("id") for e in (cfg.get("overrides") or {}).get("disabled_rules") or []}
    clash = sorted(tightened & disabled)
    if clash:
        raise ConfigError(f"Config error: {clash[0]} is both tightened and disabled.")
    return TeamRules(tuple(merged[k] for k in sorted(merged)), frozenset(tightened))
