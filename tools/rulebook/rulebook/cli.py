"""Command-line entry point for ``rulebook`` (MASTER.md section 10.4)."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from rulebook import registry
from rulebook.build import build
from rulebook.check import check
from rulebook.errors import EXIT_INTERNAL, EXIT_OK, EXIT_VIOLATION, RulebookError
from rulebook.init import init
from rulebook.lint import lint
from rulebook.source import find_source
from rulebook.sync import sync


def out(line: str = "") -> None:
    """Write one line of user-facing output (this is CLI output, not logging)."""
    sys.stdout.write(line + "\n")


def err(line: str) -> None:
    """Write one line to stderr."""
    sys.stderr.write(line + "\n")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rulebook", description="AI Code Guardrails rulebook tool"
    )
    parser.add_argument("--source", help="path to the central ai-rulebook repository")
    parser.add_argument(
        "--repo", default=".", help="team repository root (default: current folder)"
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p_init = sub.add_parser("init", help="create rulebook.yaml and .rulebook/repo.md")
    p_init.add_argument("--stacks", help="comma-separated: java,react,python")
    p_init.add_argument("--tools", help="comma-separated: copilot,claude-code,cursor,codex")
    sub.add_parser("sync", help="render all generated files")
    sub.add_parser("check", help="fail if generated files are missing, stale or hand-edited")
    sub.add_parser("lint", help="validate the central repository")
    p_build = sub.add_parser("build", help="render every stack and tool combination into dist/")
    p_build.add_argument("--out", default="dist", help="output folder (default: dist)")
    p_propose = sub.add_parser("propose", help="open an update PR in every registered repository")
    p_propose.add_argument("--since", help="git ref of the previous release, for the change list")
    p_propose.add_argument("--dry-run", action="store_true")
    sub.add_parser("status", help="print the adoption report")
    return parser


def _split(value: str | None) -> list[str] | None:
    return [v.strip() for v in value.split(",") if v.strip()] if value else None


def _report(problems: list[str]) -> int:
    for problem in problems:
        out(problem)
    return EXIT_VIOLATION if problems else EXIT_OK


def _cmd_sync(repo: Path, args: argparse.Namespace) -> int:
    result = sync(repo, find_source(args.source))
    for rel in result.skipped:
        err(f"Not overwritten (no generated header): {rel}. Move it aside and run sync again.")
    out(
        f"{len(result.written)} written, {len(result.unchanged)} unchanged, "
        f"{len(result.deleted)} deleted."
    )
    return EXIT_VIOLATION if result.skipped else EXIT_OK


def _cmd_build(args: argparse.Namespace) -> int:
    src = find_source(args.source)
    for path, lines in build(src, Path(args.out)):
        out(f"{path}: {lines} lines")
    return EXIT_OK


def _cmd_status(args: argparse.Namespace) -> int:
    rows = registry.status(find_source(args.source))
    if not rows:
        out("No repositories registered.")
    for row in rows:
        out(" | ".join(f"{k}: {v}" for k, v in row.items()))
    return EXIT_OK


def _dispatch(args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    if args.command == "init":
        created = init(repo, find_source(args.source), _split(args.stacks), _split(args.tools))
        out("Created " + ", ".join(created) + ". Fill them in, then run rulebook sync.")
        return EXIT_OK
    if args.command == "sync":
        return _cmd_sync(repo, args)
    if args.command == "check":
        return _report(check(repo, find_source(args.source)))
    if args.command == "lint":
        return _report(lint(find_source(args.source)))
    if args.command == "build":
        return _cmd_build(args)
    if args.command == "propose":
        for line in registry.propose(find_source(args.source), args.since, args.dry_run):
            out(line)
        return EXIT_OK
    return _cmd_status(args)


def main(argv: Sequence[str] | None = None) -> int:
    """Run one command and return its exit code: 0 clean, 1 drift, 2 config, 3 internal."""
    args = _parser().parse_args(argv)
    try:
        return _dispatch(args)
    except RulebookError as exc:
        err(exc.message)
        return exc.code
    except Exception as exc:  # noqa: BLE001 - the single boundary handler maps crashes to exit 3
        err(f"Internal error: {exc!r}")
        return EXIT_INTERNAL


if __name__ == "__main__":
    sys.exit(main())
