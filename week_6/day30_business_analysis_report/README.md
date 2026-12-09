# Business Analysis Report: Otieno Wholesale Supplies (Day 30)

End-to-end client analysis package (`week6-v1.0`) combining raw data cleaning, actionable KPI calculation, three 300 DPI question-driven charts, a 4-page executive report, a 5-slide summary presentation, and a formatted Excel workbook.

## Key Findings (`220` Clean Q3 Orders · `KES 13,597,515`)

- **Accelerating Q3 Trajectory:** Monthly revenue grew `+63.2%` from July (`KES 3.32M`) to September (`KES 5.42M`, `+11.4%` vs August), led by **Mombasa** (`KES 5,279,370`, `39%`).
- **High Account Concentration (`62.2%`):** Just three buyers (`Hassan Traders` `32.8%`, `Kiprono Hardware & Agro` `14.8%`, `Nairobi Mega Mart` `14.6%`) drive `KES 8,460,195` of Q3 sales.
- **Strong Repeat Base (`75.0%` Retention):** `12` of `16` wholesale accounts reordered across multiple months, with `Rice 25kg` generating `78%` of total revenue.

## Deliverables

- [`business_analysis_report.py`](business_analysis_report.py) — Reproducible pipeline from raw CSV to all client deliverables.
- [`report/otieno_4page_business_report.html`](report/otieno_4page_business_report.html) & [`report/otieno_4page_business_report.md`](report/otieno_4page_business_report.md) — 4-page client report (Context, Findings, Charts, Ranked Recommendations).
- [`presentation/otieno_5slide_presentation.html`](presentation/otieno_5slide_presentation.html) — 5-slide executive summary presentation.
- [`output/otieno_executive_workbook.xlsx`](output/otieno_executive_workbook.xlsx) — 3-sheet styled Excel workbook with embedded `BarChart`.
- Charts: [`chart1_monthly_county_revenue.png`](charts/chart1_monthly_county_revenue.png), [`chart2_customer_concentration.png`](charts/chart2_customer_concentration.png), [`chart3_retention_product_mix.png`](charts/chart3_retention_product_mix.png).

## How to Run

From the repository root:

```bash
python3 week_6/day30_business_analysis_report/business_analysis_report.py
```

Or inside this folder:

```bash
python3 business_analysis_report.py
```

## Commercial Pricing Note

- **Full Business Analysis Package:** **KES 35,000 one-time** (covers data cleaning pipeline, KPI scorecard, 4-page report, 5-slide executive deck, formatted Excel workbook, and 45-minute management walkthrough).
- **Optional Monthly Refresh Retainer:** **KES 8,000/month** for updated monthly reporting and anomaly monitoring.
