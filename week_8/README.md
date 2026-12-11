# Week 8: Launch Your Data Analysis Service

Commercial positioning, client-facing portfolio curation, tiered pricing, outreach, and launch readiness (`Days 36–40`, Track B: Data Analyst).

---

## Folder Structure

```text
week_8/
|-- README.md
|-- day36_service_positioning/
|   |-- data/
|   |   \-- target_industries.csv
|   |-- charts/
|   |   \-- target_market_positioning_matrix.png
|   |-- service_positioning.md
|   |-- positioning_validator.py
|   |-- notes.md
|   \-- README.md
\-- day37_data_portfolio/
    |-- data/
    |   \-- portfolio_inventory.csv
    |-- charts/
    |   \-- portfolio_readiness_scorecard.png
    |-- portfolio_audit.py
    |-- portfolio_showcase.md
    |-- notes.md
    \-- README.md
```

---

## Day 36: Your Service Positioning

Defines Samuel Mwania's honest capability scope boundary (`churn`, `MoM concentration`, `Streamlit`, `openpyxl Excel`, `audited cleaning`), primary positioning statement for Kenyan SMEs & distributors, three target verticals (`KES 15K–50K`, 5-day turnaround), `"How I Work"` profile paragraph, and validates live/repo proof paths in [`service_positioning.md`](day36_service_positioning/service_positioning.md).

```bash
python3 week_8/day36_service_positioning/positioning_validator.py
```

---

## Day 37: Building Your Data Portfolio

Audits `6` repository projects (`Week 4–Week 7`) on disk, scores business evidence (`M-Pesa Business Tracker` `4/4`, `inkOS Client Engagement` `3/4`, `Otieno Wholesale Report` `3/4`), and packages outcome-focused showcase narratives + copy-ready GitHub, LinkedIn, and Upwork profile copy in [`portfolio_showcase.md`](day37_data_portfolio/portfolio_showcase.md).

```bash
python3 week_8/day37_data_portfolio/portfolio_audit.py
```

---

## Setup

From the repository root:

```bash
python3 -m pip install -r requirements.txt
```
