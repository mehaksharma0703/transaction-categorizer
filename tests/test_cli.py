"""CLI argument parsing."""

from transaction_categorizer.cli import parse_args


def test_parse_args_defaults() -> None:
    args = parse_args([])
    assert args.input == "transactions.csv"
    assert args.output == "ledger_lines.csv"
    assert args.merchants == "merchants.csv"


def test_parse_args_explicit_paths() -> None:
    args = parse_args(["feed.csv", "-o", "out.csv", "--merchants", "catalog.csv"])
    assert args.input == "feed.csv"
    assert args.output == "out.csv"
    assert args.merchants == "catalog.csv"
