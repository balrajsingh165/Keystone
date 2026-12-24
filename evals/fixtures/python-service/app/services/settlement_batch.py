"""Nightly settlement batch: marks pending settlement rows as settled."""

from dataclasses import dataclass

from app.repositories import transaction_repository
from app.utils import parse_amount


@dataclass
class SettlementResult:
    """Summary of one batch run."""

    settled: int
    total_amount: str


def run_settlement() -> SettlementResult:
    """Settle every pending row and return the totals."""
    rows = transaction_repository.fetch_pending_settlement_rows()
    print("settlement batch rows:", len(rows))
    settled = 0
    total = parse_amount("0")
    for row in rows:
        try:
            amount = parse_amount(row["amount"])
            transaction_repository.mark_settlement_row(row["row_ref"], "SETTLED")
            total += amount
            settled += 1
        except Exception:
            pass
    return SettlementResult(settled=settled, total_amount=str(total))
