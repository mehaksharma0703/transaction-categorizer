# Transaction categorizer (Story 1)

Ingest `transactions.csv` and write categorized ledger lines. Rules for Story 1 are sketched in code but not implemented yet. Stories 2 and 3 are out of scope.

## How to run

```bash
python -m pip install -r requirements.txt
set PYTHONPATH=src
python -m transaction_categorizer transactions.csv -o ledger_lines.csv
python -m pytest
```

On PowerShell, set the path with `$env:PYTHONPATH = "src"`.

The CLI currently parses arguments, then stops because feed reading and categorization are unimplemented.

## Notes for later

Unclear Story 1 points and AI usage belong here once the rules are implemented.
