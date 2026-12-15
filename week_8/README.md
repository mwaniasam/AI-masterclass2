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
|-- day37_data_portfolio/
|   |-- data/
|   |   \-- portfolio_inventory.csv
|   |-- charts/
|   |   \-- portfolio_readiness_scorecard.png
|   |-- portfolio_audit.py
|   |-- portfolio_showcase.md
|   |-- notes.md
|   \-- README.md
|-- day38_pricing_data_work/
|   |-- data/
|   |   \-- service_menu_3x3.csv
|   |-- charts/
|   |   \-- pricing_tiers_comparison.png
|   |-- pricing_calculator.py
|   |-- service_menu.md
|   |-- notes.md
|   \-- README.md
|-- day39_finding_data_clients/
|   |-- data/
|   |   \-- outreach_targets.csv
|   |-- output/
|   |   \-- client_outreach_pipeline.xlsx
|   |-- charts/
|   |   \-- outreach_funnel_projection.png
|   |-- outreach_playbook.md
|   |-- pipeline_tracker.py
|   |-- notes.md
|   \-- README.md
\-- day40_launch_day/
    |-- data/
    |   |-- track_b_completion_inventory.csv
    |   \-- ninety_day_roadmap.csv
    |-- charts/
    |   \-- ninety_day_launch_roadmap.png
    |-- launch_kit.md
    |-- launch_readiness_audit.py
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

## Day 38: Pricing Data Work

Constructs a `3`-offering by `3`-tier (`9`-package) service menu (`KES 10K–45K`, `KES 12K/mo` retainer) aligned against `https://www.mwaaniasam.com/consulting/` (`Tier 01–02`, `129.5 KES/USD`), pairs a no-hedging quote script and four instant qualification answers in [`service_menu.md`](day38_pricing_data_work/service_menu.md), and validates effective hourly margins inside [`pricing_calculator.py`](day38_pricing_data_work/pricing_calculator.py).

```bash
python3 week_8/day38_pricing_data_work/pricing_calculator.py
```

---

## Day 39: Finding Data Clients

Maps five Kenyan business verticals without in-house analysts, drafts five observation-first outreach templates (`KES 136,000` staged pipeline), defines a weekly `5`-touchpoint outreach cadence (`20/month` -> `KES 25K–75K` modeled yield), and builds the formatted CRM queue [`client_outreach_pipeline.xlsx`](day39_finding_data_clients/output/client_outreach_pipeline.xlsx).

```bash
python3 week_8/day39_finding_data_clients/pipeline_tracker.py
```

---

## Day 40: Launch Day (`Track B Complete`)

Finalizes pre-launch checklists, LinkedIn/X launch post, community live-demo showcase (`M-Pesa Business Tracker`), three warm referral WhatsApp templates, and `90`-day commercial targets (`KES 25K -> KES 40K -> KES 52K -> KES 92K` anchor) inside [`launch_kit.md`](day40_launch_day/launch_kit.md), while [`launch_readiness_audit.py`](day40_launch_day/launch_readiness_audit.py) audits all `8` completed weeks (`44` scripts, `40` PNG charts, `7` Excel workbooks, `8` PDFs).

```bash
python3 week_8/day40_launch_day/launch_readiness_audit.py
```

---

## Setup

From the repository root:

```bash
python3 -m pip install -r requirements.txt
```
