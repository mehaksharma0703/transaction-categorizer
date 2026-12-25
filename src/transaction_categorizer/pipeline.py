"""Story 1 categorization pipeline.

Core business logic is intentionally unimplemented in this skeleton.
Stories 2 and 3 are out of scope.
"""

from __future__ import annotations

from transaction_categorizer.models import LedgerLine, LedgerType, Transaction


def keep_latest_sync(transactions: list[Transaction]) -> list[Transaction]:
    """Return one transaction per id, keeping the highest sync_batch.

    The feed re-syncs. The same id can appear in more than one batch,
    sometimes with a different memo or amount (pending vs posted).
    One id produces one ledger line.
    """
    raise NotImplementedError


def match_category(merchant: str) -> tuple[str, bool]:
    """Map a merchant name to (category, needs_review).

    Match if merchant starts with a name on MERCHANT_CATEGORIES,
    ignoring case. Store numbers and other junk at the end are normal.
    If the merchant is not on the list, return (Uncategorized, True).
    """
    raise NotImplementedError


def is_transfer(transaction: Transaction) -> bool:
    """Return True when the row is money moving between own accounts.

    Includes card payments from the bank account and moves to and from
    savings, on both legs. The story says the memo will say PAYMENT or
    TRANSFER. Transfers are not an expense and not income.
    """
    raise NotImplementedError


def classify_type(transaction: Transaction) -> LedgerType:
    """Return purchase, refund, deposit, or transfer for one transaction.

    A transfer is own-account movement. A negative amount on the card
    that is not a card payment is a refund. A negative amount on the
    bank account that is not a transfer is a deposit. Everything else
    is a purchase.
    """
    raise NotImplementedError


def to_ledger_line(transaction: Transaction) -> LedgerLine:
    """Turn one deduplicated transaction into a ledger line.

    Transfers use category Transfer and needs_review False.
    Refunds keep the category the purchase would get and are not income.
    Unlisted merchants use Uncategorized and needs_review True.
    """
    raise NotImplementedError


def process_feed(transactions: list[Transaction]) -> list[LedgerLine]:
    """Deduplicate the feed and produce one ledger line per transaction id."""
    raise NotImplementedError
