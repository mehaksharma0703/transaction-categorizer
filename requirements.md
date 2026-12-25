Case study: categorize a transaction feed


This case study should not take more than 3 hours to complete. If you hit the limit, feel free to stop there and write down what you would do next.


Context


We're building a bookkeeper for restaurant operators. An operator has a corporate card and a business bank account. We pull transactions from both and turn each one into a ledger line with a category. A person reviews the ones we're not sure about.


This is a small, made-up slice of that. Below is an epic written the way we write them, with the first story spelled out. You're building story 1. Stories 2 and 3 are there so you know where it's going. Don't build them.

EXP-412: Categorize transactions from the feed (v1)
Take the raw transaction feed for one operator and produce categorized ledger lines. Rules-based for now. The LLM step comes later.

Story 1: Ingest the feed and produce ledger lines

Story 2: Split one transaction across two categories

Story 3: Review queue for lines with needs_review = true

Story 1
Input: transactions.csv. One row per transaction, as the provider sends it. Columns: id, sync_batch, date, account, merchant, memo, amount

Output: ledger_lines.csv. Columns: transaction_id, date, type, category, amount, needs_review

type is one of purchase, refund, deposit, transfer.

Rules

The feed re-syncs. The same id can show up in more than one sync_batch, sometimes with a different memo or amount (pending vs posted). One id, one ledger line. Keep the version from the highest sync_batch.

Amounts: positive is money leaving the operator, negative is money coming in. Same convention on both accounts.

Category comes from the merchant list below. Match if the merchant field starts with a name on the list, ignoring case. Store numbers and other junk at the end are normal. Merchant not on the list: category Uncategorized, needs_review = true.

Money moving between the operator's own accounts is a transfer. Card payments from the bank account, moves to and from savings, both legs. Category Transfer, needs_review = false. Not an expense, not income. The memo will say PAYMENT or TRANSFER.

A negative amount on the card that isn't a card payment is a refund. Same category the purchase would get. Not income.

A negative amount on the bank account that isn't a transfer is a deposit. Sales payouts, mostly.

Everything else is a purchase.

expected_first_15.csv has the correct output for the first 15 rows of the feed so you can check your format. The rest is on you.


Merchant list

Merchant

Category

SYSCO

Food & beverage

US FOODS

Food & beverage

RESTAURANT DEPOT

Food & beverage

METRO GAS & ELECTRIC

Utilities

CITY WATER DEPT

Utilities

COMCAST BUSINESS

Utilities

HOME DEPOT

Repairs & maintenance

ECOLAB

Cleaning & supplies

WEBSTAURANT STORE

Smallwares & supplies

GUSTO

Payroll

INDEED

Hiring

7SHIFTS

Software

MAINLINE PROPERTIES

Rent

TOAST PAYOUT

Card sales

DOORDASH PAYOUT

Delivery sales

UBER EATS PAYOUT

Delivery sales


What to send back
A repo or zip we can run with one command against transactions.csv. Any language. Ruby is our stack but it's not required here.

Tests. Whatever you'd normally write for something like this.

A short README. Half a page is plenty. Three things in it:

how to run it

anything in the story you found unclear or wrong, and what you'd ask before merging

where you used AI and where you overrode it

Use whatever tools you normally use, AI included. We want to hear what you did with them.