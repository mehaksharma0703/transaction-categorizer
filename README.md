# Transaction categorizer (Story 1)

Ingest `transactions.csv` and write categorized ledger lines. Stories 2 and 3 are out of scope.

## How to run

```bash
python -m pip install -r requirements.txt
set PYTHONPATH=src
python -m transaction_categorizer transactions.csv -o ledger_lines.csv --merchants merchants.csv
python -m pytest
```

On PowerShell, set the path with `$env:PYTHONPATH = "src"`.

Merchant prefixes live in `merchants.csv`, not in Python source, so the catalog can grow without editing `models.py`. Matching is still case-insensitive `startswith`.

## Unclear points

- Transfer detection: the story says the memo will say PAYMENT or TRANSFER, but rent uses `ACH PAYMENT`. Card payments are matched from `ONLINE PAYMENT` / `PAYMENT RECEIVED`; savings moves from `TRANSFER`.
- Unlisted refunds still get `needs_review = true`.
- Later sync batches in this feed are a delta, not a full snapshot.

## AI usage

AI was used to scaffold the project, implement CSV I/O and the Story 1 rules, and draft tests. Transfer matching was overridden so a bare `PAYMENT` memo does not turn rent into a transfer.
