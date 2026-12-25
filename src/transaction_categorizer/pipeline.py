"""Story 1 categorization pipeline.

Stories 2 and 3 are out of scope.
"""

from __future__ import annotations

from collections.abc import Sequence

from transaction_categorizer.models import (
    TRANSFER_CATEGORY,
    UNCATEGORIZED,
    LedgerLine,
    LedgerType,
    MerchantCategory,
    Transaction,
)

# Bare "PAYMENT" is not enough: rent memos include "ACH PAYMENT".
_CARD_PAYMENT_MARKERS = (
    "ONLINE PAYMENT",
    "PAYMENT RECEIVED",
    "PAYMENT TO CARD",
)


def keep_latest_sync(transactions: list[Transaction]) -> list[Transaction]:
    """Return one transaction per id, keeping the highest sync_batch.

    The feed re-syncs. The same id can appear in more than one batch,
    sometimes with a different memo or amount (pending vs posted).
    One id produces one ledger line. The kept row is the full latest
    version, so later categorization uses that memo and amount.

    Output order follows the first appearance of each id in the feed.
    If two rows share the same id and sync_batch, the later row wins.
    """
    latest_by_id: dict[str, Transaction] = {}
    first_seen_ids: list[str] = []

    for transaction in transactions:
        current = latest_by_id.get(transaction.id)
        if current is None:
            first_seen_ids.append(transaction.id)
            latest_by_id[transaction.id] = transaction
            continue
        if transaction.sync_batch >= current.sync_batch:
            latest_by_id[transaction.id] = transaction

    return [latest_by_id[transaction_id] for transaction_id in first_seen_ids]


def prepare_merchant_prefixes(
    merchant_categories: Sequence[MerchantCategory],
) -> tuple[MerchantCategory, ...]:
    """Return merchant prefixes uppercased and sorted longest first.

    Longest-first matching keeps a short name from stealing a longer one
    if the catalog grows and prefixes start to overlap.
    """
    return tuple(
        sorted(
            ((name.upper(), category) for name, category in merchant_categories),
            key=lambda item: len(item[0]),
            reverse=True,
        )
    )


def match_category(
    merchant: str,
    merchant_prefixes: Sequence[MerchantCategory],
) -> tuple[str, bool]:
    """Map a merchant name to (category, needs_review).

    Match if merchant starts with a name on the merchant list, ignoring
    case. Store numbers and other junk at the end are normal. If the
    merchant is not on the list, return (Uncategorized, True).
    """
    merchant_upper = merchant.upper()
    for name, category in merchant_prefixes:
        if merchant_upper.startswith(name):
            return category, False
    return UNCATEGORIZED, True


def is_transfer(transaction: Transaction) -> bool:
    """Return True when the row is money moving between own accounts.

    Includes card payments from the bank account and moves to and from
    savings, on both legs. The story says the memo will say PAYMENT or
    TRANSFER. Transfers are not an expense and not income.

    A memo containing TRANSFER is treated as a savings movement. Card
    payments are recognized from ONLINE PAYMENT / PAYMENT RECEIVED /
    PAYMENT TO CARD. A generic PAYMENT substring is not used, because
    rent is paid with an ACH PAYMENT memo.
    """
    memo = transaction.memo.upper()
    merchant = transaction.merchant.upper()

    if "TRANSFER" in memo or "TRANSFER" in merchant:
        return True

    return any(
        marker in memo or marker in merchant for marker in _CARD_PAYMENT_MARKERS
    )


def classify_type(transaction: Transaction) -> LedgerType:
    """Return purchase, refund, deposit, or transfer for one transaction.

    A transfer is own-account movement. A negative amount on the card
    that is not a card payment is a refund. A negative amount on the
    bank account that is not a transfer is a deposit. Everything else
    is a purchase.
    """
    if is_transfer(transaction):
        return "transfer"
    if transaction.account == "card" and transaction.amount < 0:
        return "refund"
    if transaction.account == "bank" and transaction.amount < 0:
        return "deposit"
    return "purchase"


def to_ledger_line(
    transaction: Transaction,
    merchant_prefixes: Sequence[MerchantCategory],
) -> LedgerLine:
    """Turn one deduplicated transaction into a ledger line.

    Transfers use category Transfer and needs_review False.
    Refunds keep the category the purchase would get and are not income.
    Unlisted merchants use Uncategorized and needs_review True.
    """
    ledger_type = classify_type(transaction)
    if ledger_type == "transfer":
        category = TRANSFER_CATEGORY
        needs_review = False
    else:
        category, needs_review = match_category(
            transaction.merchant,
            merchant_prefixes,
        )

    return LedgerLine(
        transaction_id=transaction.id,
        date=transaction.date,
        type=ledger_type,
        category=category,
        amount=transaction.amount,
        needs_review=needs_review,
    )


def process_feed(
    transactions: list[Transaction],
    merchant_categories: Sequence[MerchantCategory],
) -> list[LedgerLine]:
    """Deduplicate the feed and produce one ledger line per transaction id."""
    merchant_prefixes = prepare_merchant_prefixes(merchant_categories)
    return [
        to_ledger_line(transaction, merchant_prefixes)
        for transaction in keep_latest_sync(transactions)
    ]
