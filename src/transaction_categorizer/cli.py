"""Command-line entry point for Story 1."""

from __future__ import annotations

import argparse
from pathlib import Path

from transaction_categorizer.io import (
    load_merchant_categories,
    read_transactions,
    write_ledger_lines,
)
from transaction_categorizer.pipeline import process_feed


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments for the Story 1 categorizer."""
    parser = argparse.ArgumentParser(
        description="Categorize a transaction feed into ledger lines.",
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="transactions.csv",
        help="Path to the provider feed CSV (default: transactions.csv)",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="ledger_lines.csv",
        help="Path to write ledger lines (default: ledger_lines.csv)",
    )
    parser.add_argument(
        "--merchants",
        default="merchants.csv",
        help="Path to the merchant category CSV (default: merchants.csv)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Read the feed, produce ledger lines, and write the output CSV."""
    args = parse_args(argv)
    transactions = read_transactions(Path(args.input))
    merchant_categories = load_merchant_categories(Path(args.merchants))
    lines = process_feed(transactions, merchant_categories)
    write_ledger_lines(Path(args.output), lines)
    return 0
