# Week 6: Business Data Work

Applied business data cleaning and analytics workflows from Week 6 (Track B: Data Analyst). Each day lives in its own self-contained folder with raw/cleaned datasets, 300 DPI charts, executable scripts, and decision notes.

---

## Folder Structure

```text
week_6/
|-- README.md
|-- day26_messy_business_data/
|   |-- data/
|   |   |-- messy_orders_cp1252.csv
|   |   |-- cleaned_orders.csv
|   |   \-- cleaning_audit_report.csv
|   |-- charts/
|   |   \-- cleaning_impact_summary.png
|   |-- cleaning_pipeline.py
|   |-- notes.md
|   \-- README.md
\-- day27_business_kpis_and_metrics/
    |-- data/
    |   |-- retail_outlet_orders.csv
    |   \-- kpi_summary_table.csv
    |-- charts/
    |   \-- kpi_scorecard_dashboard.png
    |-- kpi_summary.py
    |-- kpi_executive_summary.html
    |-- notes.md
    \-- README.md
```

---

## Day 26: Messy Business Data (Repeatable SME Cleaning Pipeline)

Ingests a `cp1252`-encoded SME export (`40` rows) with mixed date formats, currency text (`KES`, `Ksh.`, `/-`), county abbreviations, invisible whitespace, and duplicate order logs; emits `34` validated rows (`KES 1,392,650.50`), a `6`-row audit quarantine log (`4` invalid/reversal amounts + `2` duplicates), and a 300 DPI consolidation chart.

```bash
python3 week_6/day26_messy_business_data/cleaning_pipeline.py
```

---

## Day 27: Business KPIs and Metrics (Multi-Outlet Executive Scorecard)

Computes Monthly Revenue (`KES 791,780`, `+17.5% MoM`), Revenue Growth Rate (`17.5%`, `-3.3 pp`), cohort Customer Churn Rate (`10.9%`, `+3.7 pp`), and Average Order Value (`KES 3,599`, `+4.1%`) across `590` `Sep–Nov 2026` orders, emitting a green/red `Styler.map()` HTML scorecard (`kpi_executive_summary.html`) and a 300 DPI outlet-driver chart.

```bash
python3 week_6/day27_business_kpis_and_metrics/kpi_summary.py
```

---

## Setup

From the repository root:

```bash
python3 -m pip install -r requirements.txt
```
