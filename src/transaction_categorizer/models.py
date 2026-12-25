"""Data models for the Story 1 transaction feed and ledger output."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Literal

Account = Literal["card", "bank"]
LedgerType = Literal["purchase", "refund", "deposit", "transfer"]
MerchantCategory = tuple[str, str]

UNCATEGORIZED = "Uncategorized"
TRANSFER_CATEGORY = "Transfer"


@dataclass(frozen=True)
class Transaction:
    """One row from the provider feed, as sent in transactions.csv.

    Amounts use the operator convention: positive is money leaving,
    negative is money coming in. The same convention applies to card
    and bank accounts.
    """

    id: str
    sync_batch: int
    date: str
    account: Account # since we only have two accounts, we can use a literal type
    merchant: str
    memo: str
    amount: Decimal


@dataclass(frozen=True)
class LedgerLine:
    """One categorized ledger line for a single transaction id.

    type is one of purchase, refund, deposit, transfer.
    """

    transaction_id: str
    date: str
    type: LedgerType
    category: str
    amount: Decimal
    needs_review: bool
