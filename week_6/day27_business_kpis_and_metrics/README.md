# Business KPIs and Metrics Scorecard (Day 27)

Calculates the four core SME business KPIs across a 3-month multi-outlet Kenyan retail dataset (`Sep–Nov 2026`, `590` orders across `Nakuru`, `Nairobi`, and `Eldoret`), pairs every metric with its prior-month baseline and direction, and writes a color-coded executive scorecard.

## What Was Built

- [`kpi_summary.py`](kpi_summary.py):
  - Generates [`data/retail_outlet_orders.csv`](data/retail_outlet_orders.csv) (`Sep–Nov 2026`, `590` deterministic orders).
  - Computes **Monthly Revenue** (`KES 791,780`, `+17.5% MoM`), **Revenue Growth Rate** (`17.5%`, `-3.3 pp`), **Customer Churn Rate** (`10.9%`, `+3.7 pp`), and **Average Order Value** (`KES 3,599`, `+KES 143 / +4.1%`).
  - Uses `pandas.Styler.map()` to color-code business direction strictly green (`Improved`) or red (`Declined`) with plain-language takeaways in [`kpi_executive_summary.html`](kpi_executive_summary.html) and [`data/kpi_summary_table.csv`](data/kpi_summary_table.csv).
  - Saves a 300 DPI dual-panel visual summary at [`charts/kpi_scorecard_dashboard.png`](charts/kpi_scorecard_dashboard.png).

## How to Run

From the repository root:

```bash
python3 week_6/day27_business_kpis_and_metrics/kpi_summary.py
```

Or inside this folder:

```bash
python3 kpi_summary.py
```

See [`notes.md`](notes.md) for metric formulas and inverse-polarity notes.
