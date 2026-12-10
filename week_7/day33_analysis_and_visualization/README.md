# Day 33: Analysis & Visualization (`inklessHQ Juja` / `inkOS`)

Commercial deep-dive on Day 32's cleaned `inkOS` dataset (`157` unique records): sizing lapsed-customer revenue risk, isolating margin engines vs. low-margin print volume, pinning quote-to-paid funnel leaks by zone/rep, exporting a formatted Excel follow-up list, and producing three finding-led 300 DPI visuals.

## Deliverables
- [`data/orders_clean.csv`](data/orders_clean.csv) — Self-contained copy synced from Day 32's validated export
- [`analyze_inkos.py`](analyze_inkos.py) — Segmentation engine, risk sizing, `openpyxl` exporter, and Matplotlib visual generator
- [`output/at_risk_customers.xlsx`](output/at_risk_customers.xlsx) — `32` `Lapsed` and `Declining` accounts sorted by August KES spend (`At-Risk Follow-up` + `Segment Summary` tabs)
- [`charts/finding1_lapsed_churn_risk.png`](charts/finding1_lapsed_churn_risk.png) — Headline `+70.8%` growth vs. `KES 16,730` hidden churn & `74.7%` top-3 September concentration
- [`charts/finding2_service_margin_mix.png`](charts/finding2_service_margin_mix.png) — High-margin Digital & eCitizen services (`51.4%` gross profit from `31.5%` of orders)
- [`charts/finding3_funnel_leak_and_rep_roi.png`](charts/finding3_funnel_leak_and_rep_roi.png) — `KES 3,500` uncollected quote/cancel leak led by `Gate C` (`19.0%` drop-off) & `Rep_Achieng` (`77.3%` conversion)
- [`notes.md`](notes.md) — Explicit segment definitions, three `Headline / Evidence / So what` findings, and seasonality caveats

## Run Commands
From repository root:

```bash
python3 week_7/day33_analysis_and_visualization/analyze_inkos.py
```

Or directly inside this folder:

```bash
python3 analyze_inkos.py
```
