"""The secret check measured on the labelled set in ``secret_corpus``.

The set records what the check finds today. A change that loses a secret, or that starts
reporting a look-alike, fails here, and so does a change that finds a known miss: move that
case out of KNOWN_MISSES so the gain is kept.
"""

from __future__ import annotations

from keystone.scan_secrets import KEY_RULE, MASK, scan_secrets

from .secret_corpus import CASES, measure

KNOWN_MISSES = {"two line concatenation"}
MINIMUM_SECRETS = 100
MINIMUM_LOOKALIKES = 75


def test_the_set_is_large_enough_to_mean_something() -> None:
    secrets = [case for case in CASES if case.secret]
    assert len(secrets) >= MINIMUM_SECRETS
    assert len(CASES) - len(secrets) >= MINIMUM_LOOKALIKES
    assert len({case.name for case in CASES}) == len(CASES)


def test_every_secret_in_the_set_is_found_except_the_known_misses() -> None:
    missed, _ = measure()
    assert {case.name for case in missed} == KNOWN_MISSES


def test_no_lookalike_in_the_set_is_reported() -> None:
    _, flagged = measure()
    assert [case.name for case in flagged] == []


def test_every_finding_on_the_set_shows_its_line_masked() -> None:
    for case in (c for c in CASES if c.secret):
        original = case.text.splitlines()
        for finding in scan_secrets(case.path, case.text):
            shown = {line.number: line.text for line in finding.snippet}
            assert any(MASK in text for text in shown.values()), case.name
            body = [n for n in shown if n > finding.line] if finding.rule_id == KEY_RULE else []
            for number in [*body[:1], *([] if body else [finding.line])]:
                assert shown[number] != original[number - 1], case.name
