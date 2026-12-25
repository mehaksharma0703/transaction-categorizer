"""CSV input and output for Story 1."""

from __future__ import annotations

import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import cast

from transaction_categorizer.models import (
    Account,
    LedgerLine,
    MerchantCategory,
    Transaction,
)

FEED_COLUMNS = (
    "id",
    "sync_batch",
    "date",
    "account",
    "merchant",
    "memo",
    "amount",
)
MERCHANT_COLUMNS = ("merchant", "category")
LEDGER_COLUMNS = (
    "transaction_id",
    "date",
    "type",
    "category",
    "amount",
    "needs_review",
)
ALLOWED_ACCOUNTS = frozenset({"card", "bank"})


def read_transactions(path: str | Path) -> list[Transaction]:
    """Read the provider feed CSV into Transaction rows.

    Expected columns: id, sync_batch, date, account, merchant, memo, amount.
    Amounts must be parsed as Decimal. Duplicate ids across sync batches
    are kept; deduplication is a later step.
    """
    transactions: list[Transaction] = []

    with open(path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        _require_columns(reader.fieldnames, FEED_COLUMNS, path)

        for line_number, row in enumerate(reader, start=2):
            account = row["account"]
            if account not in ALLOWED_ACCOUNTS:
                raise ValueError(
                    f"{path}:{line_number}: invalid account {account!r}; "
                    "expected 'card' or 'bank'"
                )

            try:
                sync_batch = int(row["sync_batch"])
                amount = Decimal(row["amount"])
            except (TypeError, ValueError, InvalidOperation) as exc:
                raise ValueError(
                    f"{path}:{line_number}: could not parse sync_batch or amount"
                ) from exc

            transactions.append(
                Transaction(
                    id=row["id"],
                    sync_batch=sync_batch,
                    date=row["date"],
                    account=cast(Account, account),
                    merchant=row["merchant"],
                    memo=row["memo"],
                    amount=amount,
                )
            )

    return transactions


def load_merchant_categories(path: str | Path) -> list[MerchantCategory]:
    """Load merchant prefixes and categories from CSV.

    Expected columns: merchant, category. Matching later uses startswith
    on merchant, ignoring case. Duplicate merchant names are rejected so
    a growing catalog cannot silently map one prefix to two categories.
    """
    categories: list[MerchantCategory] = []
    seen: dict[str, str] = {}

    with open(path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        _require_columns(reader.fieldnames, MERCHANT_COLUMNS, path)

        for line_number, row in enumerate(reader, start=2):
            merchant = (row["merchant"] or "").strip()
            category = (row["category"] or "").strip()
            if not merchant or not category:
                raise ValueError(
                    f"{path}:{line_number}: merchant and category are required"
                )

            key = merchant.upper()
            if key in seen:
                raise ValueError(
                    f"{path}:{line_number}: duplicate merchant {merchant!r}"
                )
            seen[key] = category
            categories.append((merchant, category))

    if not categories:
        raise ValueError(f"{path}: merchant list is empty")

    return categories


def write_ledger_lines(path: str | Path, lines: list[LedgerLine]) -> None:
    """Write ledger lines to CSV.

    Columns: transaction_id, date, type, category, amount, needs_review.
    Amounts keep their sign. Booleans are written as true/false to match
    expected_first_15.csv.
    """
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=LEDGER_COLUMNS)
        writer.writeheader()
        for line in lines:
            writer.writerow(
                {
                    "transaction_id": line.transaction_id,
                    "date": line.date,
                    "type": line.type,
                    "category": line.category,
                    "amount": format(line.amount, ".2f"),
                    "needs_review": "true" if line.needs_review else "false",
                }
            )


def _require_columns(
    fieldnames: list[str] | None,
    required: tuple[str, ...],
    path: str | Path,
) -> None:
    """Raise ValueError if the CSV header is missing required columns."""
    if not fieldnames:
        raise ValueError(f"{path}: missing CSV header")

    missing = [column for column in required if column not in fieldnames]
    if missing:
        raise ValueError(f"{path}: missing columns: {', '.join(missing)}")
