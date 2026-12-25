"""CSV input and output for Story 1."""

from __future__ import annotations

from pathlib import Path

from transaction_categorizer.models import LedgerLine, Transaction


def read_transactions(path: str | Path) -> list[Transaction]:
    """Read the provider feed CSV into Transaction rows.

    Expected columns: id, sync_batch, date, account, merchant, memo, amount.
    Amounts must be parsed as Decimal. Duplicate ids across sync batches
    are kept; deduplication is a later step.
    """


def write_ledger_lines(path: str | Path, lines: list[LedgerLine]) -> None:
    """Write ledger lines to CSV.

    Columns: transaction_id, date, type, category, amount, needs_review.
    """
        fieldnames = [
        "transaction_id",
        "date",
        "type",
        "category",
        "amount",
        "needs_review"
    ]
    with open(path, 'w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames = fieldnames)
        writer.writeheader()
        for line in lines:
            writer.writerow({
                'transaction_id': line.transaction_id,
                'date': line.date,
                'type': line.type,
                'category': line.category,
                'amount': line.amount,
                'needs_review': line.needs_review,
            })
