# Messy Business Data Cleaning Pipeline (Day 26)

A repeatable Python/pandas data cleaning pipeline built for messy Kenyan SME order exports (`Rift Valley Distributors`, `40` raw `cp1252` rows).

## What Was Built

- [`cleaning_pipeline.py`](cleaning_pipeline.py):
  - Detects and decodes mixed encodings (`utf-8-sig`, `utf-8`, `cp1252`, `latin-1`).
  - Normalizes non-breaking spaces (`\xa0`), inconsistent casing, and Kenyan county abbreviations (`nrb`, `msa`, `ksm`, `eld`, `nkr`, `thk`).
  - Converts mixed Kenyan Shilling text (`"KES 45,000"`, `"Ksh. 28,500"`, `"42,000/-"`) to numeric `float` (`amount_kes`).
  - Standardizes mixed date formats (`YYYY-MM-DD`, `DD/MM/YYYY`, `DD-Mon-YYYY`) to ISO `YYYY-MM-DD`.
  - Applies explicit missing-data & deduplication policies (`Walk-in Customer`, `Unknown` county, quarantined invalid amounts/reversals, and duplicate log removal).
  - Exports [`data/cleaned_orders.csv`](data/cleaned_orders.csv) (`34` rows, `KES 1,392,650.50`), [`data/cleaning_audit_report.csv`](data/cleaning_audit_report.csv) (`6` quarantined rows with reasons), and a 300 DPI summary chart [`charts/cleaning_impact_summary.png`](charts/cleaning_impact_summary.png).

## How to Run

From the repository root:

```bash
python3 week_6/day26_messy_business_data/cleaning_pipeline.py
```

Or inside this folder:

```bash
python3 cleaning_pipeline.py
```

See [`notes.md`](notes.md) for the full rule-by-rule policy log.
