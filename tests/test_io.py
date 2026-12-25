"""Tests for Story 1 CSV ingest and ledger output."""

from decimal import Decimal
from pathlib import Path

import pytest

from transaction_categorizer.io import (
    load_merchant_categories,
    read_transactions,
    write_ledger_lines,
)
from transaction_categorizer.models import LedgerLine

ROOT = Path(__file__).resolve().parents[1]
FEED_PATH = ROOT / "transactions.csv"
MERCHANTS_PATH = ROOT / "merchants.csv"


def test_read_transactions_parses_feed_without_deduping() -> None:
    rows = read_transactions(FEED_PATH)

    assert len(rows) == 60
    assert rows[0].id == "txn_1001"
    assert rows[0].amount == Decimal("1842.17")
    assert isinstance(rows[0].amount, Decimal)
    assert rows[0].account == "card"
    assert [row.id for row in rows].count("txn_1020") == 2


def test_read_transactions_keeps_signed_amounts() -> None:
    rows = {(row.id, row.sync_batch): row for row in read_transactions(FEED_PATH)}

    assert rows[("txn_1002", 1)].amount == Decimal("-2210.45")
    assert rows[("txn_1020", 1)].amount == Decimal("1.00")
    assert rows[("txn_1020", 2)].amount == Decimal("62.40")


def test_write_ledger_lines_matches_expected_format(tmp_path: Path) -> None:
    output = tmp_path / "ledger_lines.csv"
    write_ledger_lines(
        output,
        [
            LedgerLine(
                transaction_id="txn_1001",
                date="2026-08-03",
                type="purchase",
                category="Food & beverage",
                amount=Decimal("1842.17"),
                needs_review=False,
            ),
            LedgerLine(
                transaction_id="txn_1002",
                date="2026-08-03",
                type="deposit",
                category="Delivery sales",
                amount=Decimal("-2210.45"),
                needs_review=False,
            ),
            LedgerLine(
                transaction_id="txn_1006",
                date="2026-08-04",
                type="purchase",
                category="Uncategorized",
                amount=Decimal("84.12"),
                needs_review=True,
            ),
            LedgerLine(
                transaction_id="txn_1010",
                date="2026-08-06",
                type="purchase",
                category="Cleaning & supplies",
                amount=Decimal("233.00"),
                needs_review=False,
            ),
        ],
    )

    assert output.read_text(encoding="utf-8").splitlines() == [
        "transaction_id,date,type,category,amount,needs_review",
        "txn_1001,2026-08-03,purchase,Food & beverage,1842.17,false",
        "txn_1002,2026-08-03,deposit,Delivery sales,-2210.45,false",
        "txn_1006,2026-08-04,purchase,Uncategorized,84.12,true",
        "txn_1010,2026-08-06,purchase,Cleaning & supplies,233.00,false",
    ]


def test_load_merchant_categories_reads_story_list() -> None:
    categories = load_merchant_categories(MERCHANTS_PATH)
    by_merchant = dict(categories)

    assert len(categories) == 16
    assert by_merchant["SYSCO"] == "Food & beverage"
    assert by_merchant["UBER EATS PAYOUT"] == "Delivery sales"


def test_load_merchant_categories_rejects_duplicates(tmp_path: Path) -> None:
    catalog = tmp_path / "merchants.csv"
    catalog.write_text(
        "merchant,category\nSYSCO,Food & beverage\nsysco,Utilities\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="duplicate merchant"):
        load_merchant_categories(catalog)


def test_read_transactions_rejects_unknown_account(tmp_path: Path) -> None:
    feed = tmp_path / "bad.csv"
    feed.write_text(
        "id,sync_batch,date,account,merchant,memo,amount\n"
        "txn_1,1,2026-08-03,savings,SYSCO,SYSCO,10.00\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="invalid account"):
        read_transactions(feed)
