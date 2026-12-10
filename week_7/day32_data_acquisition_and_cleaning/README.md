# Day 32: Data Acquisition & Cleaning (`inklessHQ Juja` / `inkOS`)

First hands-on delivery phase of the Week 7 client engagement: auditing a messy two-month (`Aug–Sep 2026`) operational Excel export, documenting explicit cleaning decisions instead of silently deleting anomalies, and producing a validated analysis-ready dataset for Day 33.

## Deliverables
- [`data/raw/inkos_orders_raw.xlsx`](data/raw/inkos_orders_raw.xlsx) — Read-only messy workbook (`Orders` sheet with 2 header rows + `Notes` sheet)
- [`generate_raw_export.py`](generate_raw_export.py) — Deterministic schema-matched raw workbook generator (`2547XX***XXX` masked phones)
- [`clean.py`](clean.py) — Audited, decision-logged cleaning pipeline with post-clean assertions and audit chart
- [`data/clean/orders_clean.csv`](data/clean/orders_clean.csv) — Validated dataset (`157` unique orders partitioned via `is_realized`, `is_funnel_leak`, `is_return`)
- [`data/clean/cleaning_log.csv`](data/clean/cleaning_log.csv) — Step-by-step audit log (`8` logged rules)
- [`data_quality_note.md`](data_quality_note.md) — Formal data quality assessment and residual caveats
- [`charts/cleaning_audit_summary.png`](charts/cleaning_audit_summary.png) — 300 DPI summary of raw defects resolved and post-clean row breakdown

## Run Commands
From repository root:

```bash
python3 week_7/day32_data_acquisition_and_cleaning/clean.py
```

Or directly inside this folder:

```bash
python3 clean.py
```
