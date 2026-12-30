# PDF invoice extractor

Reads a folder of text-based PDF invoices (English and German) and writes one Excel row per
invoice: date, vendor, total, currency, and **OK** or **Needs review** with the reason.
Everything runs locally. All invoices in this repository are made up.

![Upload page](docs/screenshot.png)

## Setup (Windows, Python 3.13 from python.org)

```
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

## Use

```
.venv\Scripts\python -m extractor samples\dev -o invoices.xlsx
.venv\Scripts\python -m web.app          (then open http://127.0.0.1:5000)
.venv\Scripts\python -m pytest
.venv\Scripts\python -m scripts.evaluate samples\holdout
```

## Example output

| File | Date | Vendor | Total | Currency | Status | Reason |
|---|---|---|---|---|---|---|
| 01_en_simple.pdf | 14.03.2026 | Brightwater Supplies Ltd | 1,240.50 | GBP | OK | |
| 06_de_missing_total.pdf | 09.07.2026 | Nordlicht Elektro GmbH | | | Needs review | no total found |
| 08_en_ambiguous_date.pdf | | Summit Tools Ltd | 310.00 | GBP | Needs review | date is unclear: 03/04/2026 |

## Accuracy

Each test set has 10 invoices written by an AI agent that did not see the extractor's code
or development samples. "Correct" includes fields rightly left empty. "Missed" means left
empty although there was a value. "Wrong" means filled in incorrectly.

**Second set, run once after the rules were finished** (`samples/holdout`):

| Field | Correct | Missed | Wrong |
|---|---|---|---|
| Date | 5 | 5 | 0 |
| Vendor | 6 | 4 | 0 |
| Total | 7 | 2 | 1 |
| Currency | 7 | 2 | 1 |

25 of 40 fields correct, 13 missed, 2 wrong (both on one invoice, marked "Needs review").

**First set** (`samples/round1`): the first version of the rules got 21 of 40 correct and
6 wrong. I then improved the rules using these failures, so its current score (38 of 40) is
**not** a fair measure of accuracy.

## Design decisions

- **Rules instead of an AI model:** free, local, fast, and every result can be traced to a rule.
- **Empty rather than guessed:** unclear dates, conflicting totals and a bare `$` stay empty.
- **`Decimal` for money:** avoids floating-point rounding errors while reading and comparing.
- **Vendor only from the first or last three lines:** reduces the risk of picking the customer.

## Limitations

- No scanned invoices (no OCR).
- Vendors without a company ending (GmbH, Ltd, LLC, ...) are left empty.
- Unfamiliar labels for dates or totals are missed.
- Only single amounts with two decimals; no credit notes or negative totals.
- Two-digit years such as `7.11.26` are read as 20xx.
- A customer company near the top without a "Bill to" label can be mistaken for the vendor.
- "OK" means the rules found nothing unclear, not that the values are guaranteed correct.
- Tested only on made-up invoices.
