"""Tests for the nightly settlement batch."""

from app.repositories import transaction_repository
from app.services.settlement_batch import run_settlement


def test_settles_well_formed_rows() -> None:
    result = run_settlement()
    assert result.settled == 2
    assert result.total_amount == "1750.50"


def test_settled_rows_are_not_pending_afterwards() -> None:
    run_settlement()
    pending = [row["row_ref"] for row in transaction_repository.fetch_pending_settlement_rows()]
    assert "ROW-0001" not in pending
    assert "ROW-0002" not in pending
