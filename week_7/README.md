# Week 7: Client Project — inklessHQ Juja (`inkOS`)

End-to-end client analytics engagement (`Days 31–35`, **KES 40,000 full package**) built on the **inklessHQ Juja (`inkOS`)** Print MIS & Digital Services domain (`orders`, `customers`, `reps` SQLite schema and `config.yaml` unit-cost structure).

---

## Folder Structure

```text
week_7/
|-- README.md
|-- day31_scoping_inkos_project/
|   |-- data/
|   |   \-- inkos_service_catalog.csv
|   |-- charts/
|   |   \-- inkos_service_unit_economics.png
|   |-- client_project_brief.md
|   |-- scope_validator.py
|   |-- notes.md
|   \-- README.md
|-- day32_data_acquisition_and_cleaning/
|   |-- data/
|   |   |-- raw/inkos_orders_raw.xlsx
|   |   \-- clean/
|   |       |-- orders_clean.csv
|   |       \-- cleaning_log.csv
|   |-- charts/
|   |   \-- cleaning_audit_summary.png
|   |-- generate_raw_export.py
|   |-- clean.py
|   |-- data_quality_note.md
|   |-- notes.md
|   \-- README.md
\-- day33_analysis_and_visualization/
    |-- data/
    |   \-- orders_clean.csv
    |-- output/
    |   \-- at_risk_customers.xlsx
    |-- charts/
    |   |-- finding1_lapsed_churn_risk.png
    |   |-- finding2_service_margin_mix.png
    |   \-- finding3_funnel_leak_and_rep_roi.png
    |-- analyze_inkos.py
    |-- notes.md
    \-- README.md
```

---

## Day 31: Scoping Your Data Project

Defines the [`client_project_brief.md`](day31_scoping_inkos_project/client_project_brief.md) (`KES 40,000` full package: cleaning pipeline, deep-dive analysis, 4-page report, 5-slide presentation, formatted Excel workbook, and live Streamlit dashboard), logs three delivery risks (`0`-row production DB fallback, messy WhatsApp/counter logs, scope creep), and validates `inkOS` unit economics (`KRA Nil Returns 95.0%` margin vs `Mono Print 54.8%`; duplex win-win check `KES 57.80 > KES 56.80`).

```bash
python3 week_7/day31_scoping_inkos_project/scope_validator.py
```

---

## Day 32: Data Acquisition & Cleaning

Profiles and cleans a read-only `167`-row `Aug–Sep 2026` operational Excel dump (`skiprows=2`, `5` blank rows + `5` duplicates dropped -> `157` unique orders), backfills `7` missing costs from `config.yaml` unit rules, preserves `4` reprint returns (`is_return`, `KES -2,430.00`) and `10` uncollected/cancelled quotes (`is_funnel_leak`, `KES 3,500.00`), logs every step to [`cleaning_log.csv`](day32_data_acquisition_and_cleaning/data/clean/cleaning_log.csv), and documents residual limits in [`data_quality_note.md`](day32_data_acquisition_and_cleaning/data_quality_note.md).

```bash
python3 week_7/day32_data_acquisition_and_cleaning/clean.py
```

---

## Day 33: Analysis & Visualization

Segments `53` realized customers (`Lapsed`, `Declining`, `Active`, `New`), uncovers how `+70.8%` headline growth (`KES 22,560 -> KES 38,530`) hides a `55.3%` broad-base drop (`KES 21,750 -> KES 9,730`) and `KES 16,730` in lapsed/declining risk masked by top-3 accounts (`74.7%` of Sep), proves Digital & eCitizen services drive `51.4%` of gross profit from `31.5%` of orders, flags `Gate C` (`19.0%` funnel drop-off) and `Rep_Achieng` (`77.3%` conversion), and exports [`at_risk_customers.xlsx`](day33_analysis_and_visualization/output/at_risk_customers.xlsx) (`32` accounts).

```bash
python3 week_7/day33_analysis_and_visualization/analyze_inkos.py
```

---

## Setup

From the repository root:

```bash
python3 -m pip install -r requirements.txt
```
