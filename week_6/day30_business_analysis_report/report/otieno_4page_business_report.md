# Business Analysis Report: Otieno Wholesale Supplies (Q3 2026)

## Page 1: Context, Scope & Data Quality

- **Client:** Otieno Wholesale Supplies (5 Kenyan counties: Nairobi, Mombasa, Eldoret, Nakuru, Kisumu).
- **Period Covered:** Q3 2026 (`2026-07-01` to `2026-09-30`).
- **Data Cleaning Policy:** Ingested `224` raw records, standardized mixed county casings/abbreviations (`nrb` -> `Nairobi`) and `KES` text strings, and removed `4` invalid records (blank revenue, missing county, zero/negative voids), leaving **`220` validated orders** totaling **`KES 13,597,515`**.

## Page 2: Key Findings & KPI Scorecard

| Metric | Q3 Result | Business Interpretation |
|:---|---:|:---|
| Sep vs. Aug Revenue Growth | `+11.4%` (`KES 5,416,680` vs `KES 4,862,060`) | Strong Q3 acceleration (`+63.2%` from Jul to Sep) |
| Customer Retention Rate | `75.0%` (`12/16` accounts) | Wholesale base is sticky across Q3 months |
| Top-3 Revenue Concentration | `62.2%` (`KES 8,460,195`) | High dependency on `Hassan Traders`, `Kiprono Hardware & Agro`, `Nairobi Mega Mart` |

1. **Finding 1 — Momentum & Regional Hub:** Monthly sales expanded `+63.2%` across Q3 (`KES 3,318,775` -> `KES 5,416,680`), with `Mombasa` leading at `KES 5,279,370`.
2. **Finding 2 — Account Concentration Risk:** Just three accounts (`Hassan Traders`, `Kiprono Hardware & Agro`, `Nairobi Mega Mart`) generate `62.2%` of total sales. Losing one account would cut quarterly revenue sharply.
3. **Finding 3 — Product Dependency:** `Rice 25kg` alone accounts for `78.1%` of Q3 wholesale revenue.

## Page 3: Visual Analysis

1. Monthly & County Trajectory: [`../charts/chart1_monthly_county_revenue.png`](../charts/chart1_monthly_county_revenue.png)
2. Top-3 Revenue Concentration: [`../charts/chart2_customer_concentration.png`](../charts/chart2_customer_concentration.png)
3. Customer Retention & SKU Mix: [`../charts/chart3_retention_product_mix.png`](../charts/chart3_retention_product_mix.png)

## Page 4: Prioritized Recommendations (Ranked by Impact)

1. **Protect Top-3 Key Accounts With Quarterly Rebates (Owner: Sales Director · Week 1):** Lock `{top1['customer']}`, `{top2['customer']}`, and `{top3['customer']}` onto 90-day supply agreements with 2% volume rebates so `{a['top3_concentration_pct']:.1f}%` of revenue stays insulated.
2. **Cross-Sell Cooking Oil 5L Into Mid-Tier Accounts (Owner: Regional Reps · Week 2–4):** Bundle `Cooking Oil 5L` alongside `Rice 25kg` orders for mid-tier Nairobi and Nakuru buyers to diversify concentration below `45%`.
3. **Enforce Mandatory Fields at Order Entry (Owner: Operations Lead · Immediate):** Make `county` and positive numeric `revenue` required in POS/sheet templates to eliminate the 2% invalid-row leakage seen in raw exports.
