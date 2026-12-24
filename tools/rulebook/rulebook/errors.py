"""Exit codes and the errors that carry them (MASTER.md section 10.7)."""

from __future__ import annotations

EXIT_OK = 0
EXIT_VIOLATION = 1
EXIT_CONFIG = 2
EXIT_INTERNAL = 3


class RulebookError(Exception):
    """An expected failure that ends the command with a specific exit code and message."""

    code = EXIT_INTERNAL

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class ConfigError(RulebookError):
    """The team's configuration is invalid; the user must fix rulebook.yaml or repo.md."""

    code = EXIT_CONFIG


class CapError(ConfigError):
    """A size cap was exceeded: a config error for sync, a violation for check."""


class Violation(RulebookError):
    """Drift or a rule violation found by check or lint."""

    code = EXIT_VIOLATION
