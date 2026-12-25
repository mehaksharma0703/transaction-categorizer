"""Tests for Story 1 data models. Business-rule tests stay skipped."""

from decimal import Decimal

from transaction_categorizer.models import (
    MERCHANT_CATEGORIES,
    TRANSFER_CATEGORY,
    UNCATEGORIZED,
    LedgerLine,
    Transaction,
)


def test_transaction_holds_decimal_amount() -> None:
    row = Transaction(
        id="txn_1001",
        sync_batch=1,
        date="2026-08-03",
        account="card",
        merchant="SYSCO PHILA 8827",
        memo="SYSCO PHILA 8827",
        amount=Decimal("1842.17"),
    )
    assert row.amount == Decimal("1842.17")
    assert isinstance(row.amount, Decimal)


def test_ledger_line_fields() -> None:
    line = LedgerLine(
        transaction_id="txn_1001",
        date="2026-08-03",
        type="purchase",
        category="Food & beverage",
        amount=Decimal("1842.17"),
        needs_review=False,
    )
    assert line.transaction_id == "txn_1001"
    assert line.type == "purchase"
    assert line.needs_review is False


def test_merchant_list_includes_story_categories() -> None:
    names = [name for name, _category in MERCHANT_CATEGORIES]
    assert "SYSCO" in names
    assert "TOAST PAYOUT" in names
    assert UNCATEGORIZED == "Uncategorized"
    assert TRANSFER_CATEGORY == "Transfer"
