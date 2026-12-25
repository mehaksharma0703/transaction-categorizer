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


def _project_root() -> Path:
    """Return the folder that contains transactions.csv after unzip."""
    return Path(__file__).resolve().parents[2]


def _resolve_input(path: str, default_name: str) -> Path:
    """Use the given path, or the default file next to the project root."""
    candidate = Path(path)
    if candidate.is_absolute() or candidate.exists():
        return candidate
    rooted = _project_root() / default_name
    if path == default_name and rooted.exists():
        return rooted
    return candidate


def main(argv: list[str] | None = None) -> int:
    """Read the feed, produce ledger lines, and write the output CSV."""
    args = parse_args(argv)
    transactions = read_transactions(_resolve_input(args.input, "transactions.csv"))
    merchant_categories = load_merchant_categories(
        _resolve_input(args.merchants, "merchants.csv")
    )
    output = Path(args.output)
    if not output.is_absolute() and args.output == "ledger_lines.csv":
        output = _project_root() / "ledger_lines.csv"
    lines = process_feed(transactions, merchant_categories)
    write_ledger_lines(output, lines)
    return 0
