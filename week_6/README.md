# Week 6: Business Data Work

Applied business data cleaning, KPI design, client Excel automation, executive presentation craft, and the Week 6 end-to-end client reporting project (Track B: Data Analyst). Each day lives in its own self-contained folder with datasets, 300 DPI charts, executable scripts, and notes.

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
|-- day27_business_kpis_and_metrics/
|   |-- data/
|   |   |-- retail_outlet_orders.csv
|   |   \-- kpi_summary_table.csv
|   |-- charts/
|   |   \-- kpi_scorecard_dashboard.png
|   |-- kpi_summary.py
|   |-- kpi_executive_summary.html
|   |-- notes.md
|   \-- README.md
|-- day28_excel_integration_for_clients/
|   |-- data/
|   |   \-- atieno_sales_raw.xlsx
|   |-- output/
|   |   \-- atieno_report.xlsx
|   |-- charts/
|   |   \-- atieno_regional_summary.png
|   |-- excel_client_report.py
|   |-- notes.md
|   \-- README.md
|-- day29_presenting_to_clients/
|   |-- data/
|   |   \-- q3_outlet_sales.csv
|   |-- charts/
|   |   |-- slide3_outlet_trajectory.png
|   |   |-- slide4_kisumu_root_cause.png
|   |   \-- slide4_product_contribution.png
|   |-- build_presentation.py
|   |-- client_presentation_deck.html
|   |-- qa_prep_sheet.md
|   |-- notes.md
|   \-- README.md
\-- day30_business_analysis_report/                  # Tagged week6-v1.0
    |-- data/
    |   |-- otieno_wholesale_raw.csv
    |   \-- otieno_wholesale_clean.csv
    |-- charts/
    |   |-- chart1_monthly_county_revenue.png
    |   |-- chart2_customer_concentration.png
    |   \-- chart3_retention_product_mix.png
    |-- report/
    |   |-- otieno_4page_business_report.html
    |   \-- otieno_4page_business_report.md
    |-- presentation/
    |   \-- otieno_5slide_presentation.html
    |-- output/
    |   \-- otieno_executive_workbook.xlsx
    |-- business_analysis_report.py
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

## Day 28: Excel Integration for Clients (Atieno Wholesale Multi-Sheet Report)

Reads a multi-sheet workbook (`Nairobi` `140`, `Mombasa` `70`, `Kisumu` `50` rows = `260` orders) and produces `output/atieno_report.xlsx` with `#1F4E79` navy headers, `#,##0` KES formatting, auto-fitted column widths, frozen headers, and an embedded `openpyxl` `BarChart` (`Nairobi KES 4,564,505`, `Rice 25kg KES 5,202,550`).

```bash
python3 week_6/day28_excel_integration_for_clients/excel_client_report.py
```

---

## Day 29: Presenting to Clients (5-Slide Deck & Q&A Prep)

Builds a 5-slide self-contained HTML presentation (`client_presentation_deck.html`) and backup Q&A pivot sheet (`qa_prep_sheet.md`) across `1,024` Q3 orders (`KES 24,598,815`): `Nakuru` grew `+46.8%`, `Kisumu` fell `-59.6%` due to September stockouts on `Rice 25kg` (`KES -375,200`) and `Cooking Oil 5L` (`KES -293,480`), and those top 2 SKUs drive `93%` (`93.4%`) of revenue.

```bash
python3 week_6/day29_presenting_to_clients/build_presentation.py
```

---

## Day 30: Project — Business Analysis Report (Otieno Wholesale Supplies)

Delivers the complete client analysis package (`week6-v1.0`, `224` raw -> `220` clean Q3 orders, **`KES 13,597,515`**): Sep vs. Aug growth `+11.4%` (`+63.2%` Jul–Sep), `75.0%` multi-month customer retention (`12/16` accounts), and `62.2%` top-3 account concentration risk, packaged into a 4-page HTML/Markdown report, 5-slide HTML deck, and 3-sheet formatted Excel workbook. Full details are in [`day30_business_analysis_report/README.md`](day30_business_analysis_report/README.md).

```bash
python3 week_6/day30_business_analysis_report/business_analysis_report.py
```

---

## Setup

From the repository root:

```bash
python3 -m pip install -r requirements.txt
```
