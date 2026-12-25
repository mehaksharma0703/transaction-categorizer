"""Story 1 business-rule tests."""

import csv
from decimal import Decimal
from pathlib import Path

from transaction_categorizer.io import load_merchant_categories, read_transactions
from transaction_categorizer.models import Transaction
from transaction_categorizer.pipeline import (
    classify_type,
    keep_latest_sync,
    match_category,
    prepare_merchant_prefixes,
    process_feed,
    to_ledger_line,
)

ROOT = Path(__file__).resolve().parents[1]
FEED_PATH = ROOT / "transactions.csv"
MERCHANTS_PATH = ROOT / "merchants.csv"
EXPECTED_FIRST_15 = ROOT / "expected_first_15.csv"
MERCHANT_PREFIXES = prepare_merchant_prefixes(load_merchant_categories(MERCHANTS_PATH))


def _feed_by_id() -> dict[str, Transaction]:
    return {row.id: row for row in keep_latest_sync(read_transactions(FEED_PATH))}


def test_keeps_highest_sync_batch_for_duplicate_id() -> None:
    """Same id in more than one sync_batch yields one row from the latest batch."""
    collapsed = keep_latest_sync(read_transactions(FEED_PATH))
    by_id = {row.id: row for row in collapsed}

    assert len(collapsed) == 56
    assert len(by_id) == 56
    assert [row.id for row in collapsed].count("txn_1020") == 1

    pending_posted = by_id["txn_1020"]
    assert pending_posted.sync_batch == 2
    assert pending_posted.amount == Decimal("62.40")
    assert pending_posted.memo == "SHELL OIL 57318"

    memo_only = by_id["txn_1035"]
    assert memo_only.sync_batch == 2
    assert memo_only.amount == Decimal("890.00")
    assert memo_only.memo == "US FOODS 2201"

    amount_changed = by_id["txn_1046"]
    assert amount_changed.sync_batch == 2
    assert amount_changed.amount == Decimal("518.35")
    assert amount_changed.memo == "RESTAURANT DEPOT 0093"


def test_keep_latest_sync_preserves_ids_that_appear_in_only_one_batch() -> None:
    collapsed_ids = [row.id for row in keep_latest_sync(read_transactions(FEED_PATH))]

    assert collapsed_ids[0] == "txn_1001"
    assert "txn_1048" in collapsed_ids
    assert "txn_1056" in collapsed_ids
    assert collapsed_ids.index("txn_1020") < collapsed_ids.index("txn_1049")


def test_keep_latest_sync_uses_highest_batch_even_if_it_appears_first() -> None:
    older = Transaction(
        id="txn_1",
        sync_batch=1,
        date="2026-08-10",
        account="card",
        merchant="SHELL OIL 57318",
        memo="PENDING - SHELL OIL",
        amount=Decimal("1.00"),
    )
    newer = Transaction(
        id="txn_1",
        sync_batch=2,
        date="2026-08-10",
        account="card",
        merchant="SHELL OIL 57318",
        memo="SHELL OIL 57318",
        amount=Decimal("62.40"),
    )

    collapsed = keep_latest_sync([newer, older])

    assert len(collapsed) == 1
    assert collapsed[0].sync_batch == 2
    assert collapsed[0].amount == Decimal("62.40")


def test_merchant_prefix_match_ignores_case_and_store_numbers() -> None:
    assert match_category("SYSCO PHILA 8827", MERCHANT_PREFIXES) == (
        "Food & beverage",
        False,
    )
    assert match_category("sysco phila 8827", MERCHANT_PREFIXES) == (
        "Food & beverage",
        False,
    )
    assert match_category("HOME DEPOT #4102", MERCHANT_PREFIXES) == (
        "Repairs & maintenance",
        False,
    )
    assert match_category("MAINLINE PROPERTIES LLC", MERCHANT_PREFIXES) == (
        "Rent",
        False,
    )


def test_longest_merchant_prefix_wins_when_names_overlap() -> None:
    prefixes = prepare_merchant_prefixes(
        [("HOME", "Office"), ("HOME DEPOT", "Repairs & maintenance")]
    )

    assert match_category("HOME DEPOT #4102", prefixes) == (
        "Repairs & maintenance",
        False,
    )


def test_unknown_merchant_is_uncategorized_and_needs_review() -> None:
    line = to_ledger_line(_feed_by_id()["txn_1006"], MERCHANT_PREFIXES)

    assert line.category == "Uncategorized"
    assert line.needs_review is True
    assert line.type == "purchase"


def test_card_payment_legs_are_transfers() -> None:
    by_id = _feed_by_id()
    bank_leg = to_ledger_line(by_id["txn_1016"], MERCHANT_PREFIXES)
    card_leg = to_ledger_line(by_id["txn_1017"], MERCHANT_PREFIXES)

    assert bank_leg.type == "transfer"
    assert card_leg.type == "transfer"
    assert bank_leg.category == "Transfer"
    assert card_leg.category == "Transfer"
    assert bank_leg.needs_review is False
    assert card_leg.needs_review is False


def test_savings_movements_are_transfers() -> None:
    by_id = _feed_by_id()

    assert classify_type(by_id["txn_1027"]) == "transfer"
    assert classify_type(by_id["txn_1040"]) == "transfer"


def test_rent_ach_payment_is_not_a_transfer() -> None:
    line = to_ledger_line(_feed_by_id()["txn_1022"], MERCHANT_PREFIXES)

    assert line.type == "purchase"
    assert line.category == "Rent"
    assert line.needs_review is False


def test_negative_card_amount_that_is_not_a_payment_is_a_refund() -> None:
    line = to_ledger_line(_feed_by_id()["txn_1018"], MERCHANT_PREFIXES)

    assert line.type == "refund"
    assert line.category == "Food & beverage"
    assert line.amount == Decimal("-184.20")
    assert line.needs_review is False


def test_unlisted_refund_keeps_uncategorized_review_flag() -> None:
    line = to_ledger_line(_feed_by_id()["txn_1037"], MERCHANT_PREFIXES)

    assert line.type == "refund"
    assert line.category == "Uncategorized"
    assert line.needs_review is True


def test_negative_bank_amount_that_is_not_a_transfer_is_a_deposit() -> None:
    line = to_ledger_line(_feed_by_id()["txn_1002"], MERCHANT_PREFIXES)

    assert line.type == "deposit"
    assert line.category == "Delivery sales"
    assert line.amount == Decimal("-2210.45")


def test_posted_shell_purchase_uses_latest_amount() -> None:
    line = to_ledger_line(_feed_by_id()["txn_1020"], MERCHANT_PREFIXES)

    assert line.type == "purchase"
    assert line.category == "Uncategorized"
    assert line.amount == Decimal("62.40")
    assert line.needs_review is True


def test_expected_first_15_format() -> None:
    lines = process_feed(
        read_transactions(FEED_PATH),
        load_merchant_categories(MERCHANTS_PATH),
    )[:15]
    with EXPECTED_FIRST_15.open(newline="", encoding="utf-8") as file:
        expected = list(csv.DictReader(file))

    assert len(lines) == 15
    for line, row in zip(lines, expected, strict=True):
        assert line.transaction_id == row["transaction_id"]
        assert line.date == row["date"]
        assert line.type == row["type"]
        assert line.category == row["category"]
        assert line.amount == Decimal(row["amount"])
        assert line.needs_review is (row["needs_review"] == "true")
