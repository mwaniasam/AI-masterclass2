# Excel Integration for Clients (Day 28)

Reads a multi-sheet regional workbook (`Nairobi`, `Mombasa`, `Kisumu`) with `pandas` and produces a formatted, executive-ready Excel report (`output/atieno_report.xlsx`) with an embedded `openpyxl` chart so clients can review results immediately without running Python.

## What Was Built

- [`excel_client_report.py`](excel_client_report.py):
  - Generates [`data/atieno_sales_raw.xlsx`](data/atieno_sales_raw.xlsx) (`260` regional orders across `Nairobi`, `Mombasa`, and `Kisumu`, plus `Summary`).
  - Consolidates all regional tabs, computes `revenue_kes = quantity * unit_price`, and builds `Regional Summary` (`Nairobi KES 4,564,505`, `Mombasa KES 1,655,590`, `Kisumu KES 1,066,185`) and `Product Breakdown` (`Rice 25kg` leads at `KES 5,202,550`).
  - Formats [`output/atieno_report.xlsx`](output/atieno_report.xlsx) with `#1F4E79` navy headers, `#,##0` currency formatting, auto-fitted column widths, frozen header rows (`A2`), and an embedded `BarChart` on `Regional Summary`.
  - Saves a 300 DPI companion visual at [`charts/atieno_regional_summary.png`](charts/atieno_regional_summary.png).

## How to Run

From the repository root:

```bash
python3 week_6/day28_excel_integration_for_clients/excel_client_report.py
```

Or inside this folder:

```bash
python3 excel_client_report.py
```

See [`notes.md`](notes.md) for workbook structure and verification checks.
