# Transaction categorizer (Story 1)

Ingest `transactions.csv` and write categorized ledger lines. Stories 2 and 3 are out of scope.

## How to run

Extract the zip, open a terminal in the `transaction-categorizer` folder, and run one command:

```bash
python categorize.py
```

That reads `transactions.csv` and `merchants.csv`, then writes `ledger_lines.csv`. No `PYTHONPATH` setup is required.

### Tests

Tests are optional for running the categorizer. If `pytest` is not installed:

```bash
python -m pip install -r requirements.txt
python -m pytest
```


Merchant prefixes live in `merchants.csv`, not in Python source, so the catalog can grow without editing `models.py`. Matching is still case-insensitive `startswith`.

## Design decisions

- Transfers are money moving between the operator's own accounts: card payments and savings moves, both legs. Payments to external merchants are expenses. `txn_1022` is rent because `MAINLINE PROPERTIES` is on the merchant list as Rent. The memo `ACH PAYMENT MAINLINE PROPERTIES` does not make that row a transfer.
- Card-payment legs are recognized from `ONLINE PAYMENT` / `PAYMENT RECEIVED` / `PAYMENT TO CARD`. Savings moves are recognized from `TRANSFER`. A bare `PAYMENT` substring is not used, because that would also match the rent memo.
- Merchant not on the list is `Uncategorized` with `needs_review = true`. A refund keeps the category the purchase would get, so an unlisted refund such as `txn_1037` is `refund`, `Uncategorized`, `needs_review = true`.
- Dedup is per id: keep the highest `sync_batch`. Ids that appear only in an earlier batch stay in the output. In this feed, batch 2 is a partial resync, not a full replacement of the month.

## Unclear points

None remaining for Story 1. The transfer, refund-review, and resync items above are covered by the written rules and the supplied feed.

## AI usage

I used AI as a coding assistant. I set the scope, asked for each step, reviewed the output against the story and the sample files, and decided what to keep.

My involvement:
- Set up the local repo and Python environment.
- Asked for a requirements review before any implementation, and kept Stories 2 and 3 out of scope.
- Directed the work in stages: project skeleton first, then CSV I/O, then highest-`sync_batch` dedup, then the full Story 1 pipeline.
- Improved type safety: changed `Transaction.account` from `str` to `Account` in `models.py`, and changed `classify_type` to return `LedgerType` instead of `str` in `pipeline.py`.
- Asked how prefix matching works, what happens if the merchant list grows, and whether Stories 2 and 3 require Story 1 changes now.
- Ran the categorizer and tests, inspected `ledger_lines.csv`, and questioned why `txn_1022` was not a transfer.
- Required the rent row to be checked against the actual feed and `expected_first_15.csv`, then directed the README to treat transfers as own-account movements and `MAINLINE PROPERTIES` as Rent.

AI involvement:
- Reviewed the story, feed, and expected first 15 rows.
- Created the package skeleton, then implemented CSV I/O, dedup, categorization, merchant-list loading from `merchants.csv`, and tests.
- Drafted README notes, including an earlier claim that `ACH PAYMENT` made transfer detection unclear.

Where I overrode AI:
- I did not accept a bare `PAYMENT` memo as a transfer. The story defines transfers as own-account movement, and `MAINLINE PROPERTIES` is mapped to Rent.
- I kept Story 1 limited to ingest and ledger lines. No split logic, review queue, or trie matcher was added.
- I improved type safety in the scaffold AI generated: `account: str` became `account: Account` in `models.py`, and `classify_type(...) -> str` became `classify_type(...) -> LedgerType` in `pipeline.py`.
