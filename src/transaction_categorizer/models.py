"""Data models for the Story 1 transaction feed and ledger output."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Literal

Account = Literal["card", "bank"]
LedgerType = Literal["purchase", "refund", "deposit", "transfer"]

# Merchant prefix -> category. Matching is case-insensitive and uses
# startswith; store numbers and trailing junk are expected.
MERCHANT_CATEGORIES: tuple[tuple[str, str], ...] = (
    ("SYSCO", "Food & beverage"),
    ("US FOODS", "Food & beverage"),
    ("RESTAURANT DEPOT", "Food & beverage"),
    ("METRO GAS & ELECTRIC", "Utilities"),
    ("CITY WATER DEPT", "Utilities"),
    ("COMCAST BUSINESS", "Utilities"),
    ("HOME DEPOT", "Repairs & maintenance"),
    ("ECOLAB", "Cleaning & supplies"),
    ("WEBSTAURANT STORE", "Smallwares & supplies"),
    ("GUSTO", "Payroll"),
    ("INDEED", "Hiring"),
    ("7SHIFTS", "Software"),
    ("MAINLINE PROPERTIES", "Rent"),
    ("TOAST PAYOUT", "Card sales"),
    ("DOORDASH PAYOUT", "Delivery sales"),
    ("UBER EATS PAYOUT", "Delivery sales"),
)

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
