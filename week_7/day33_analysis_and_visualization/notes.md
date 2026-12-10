# Day 33 Notes: Analysis & Visualization (`inkOS`)

## 1. Agreed Segment Rules (Locked Before Aggregation)
Using realized orders (`is_realized == True`, excluding `4` flagged returns and `10` uncollected/cancelled quotes):
- **Lapsed:** `>= 1` realized order in `2026-08` AND `0` realized orders in `2026-09`
- **Declining:** `>= 1` realized order in `2026-08` AND `0 < Sep spend < 50% of Aug spend`
- **Active:** `>= 1` realized order in `2026-08` AND `Sep spend >= 50% of Aug spend`
- **New (Sep Only):** `0` realized orders in `2026-08` AND `>= 1` realized order in `2026-09`

## 2. Three Evidence-Backed Findings

### Finding 1: Headline Growth (`+70.8%`) Masks a `55.3%` Collapse in the Broad Customer Base
- **Evidence:** Monthly realized revenue rose from `KES 22,560` (`Aug`) to `KES 38,530` (`Sep`), yet `28` August customers (`KES 11,690` Aug spend) placed zero orders in September and `4` more dropped by `KES 5,040`. Excluding the top-3 September accounts (`KES 28,800`, or `74.7%` of September revenue), broad-base revenue fell from `KES 21,750` to `KES 9,730`.
- **So what:** Relying on top-line totals hides acute concentration risk. Work directly down the `32`-account [`output/at_risk_customers.xlsx`](output/at_risk_customers.xlsx) WhatsApp win-back sheet starting with the multi-order regulars.

![Finding 1: Headline Revenue vs Lapsed Churn Risk](charts/finding1_lapsed_churn_risk.png)

### Finding 2: Digital & eCitizen Services Deliver `51.4%` of Gross Profit From `31.5%` of Orders
- **Evidence:** Across `143` realized orders (`KES 61,090` gross revenue; `KES 48,507` direct gross profit at `79.4%` margin), `CV Design` (`KES 11,625`, `93.8%` margin), `KRA Nil Returns` (`KES 9,120`, `95.0%` margin), and `eCitizen Passport` (`KES 4,185`, `93.0%` margin) generated `KES 24,930` (`51.4%` of profit) across `45` orders. By contrast, `Mono Print` consumed `19.6%` of order volume (`28` orders) while returning `5.8%` of profit (`KES 2,794.80`, `54.8%` margin).
- **So what:** Train campus reps and counter staff to cross-sell `CV Design` and `KRA Nil Returns` at print pickup rather than competing on raw single-sided print price.

![Finding 2: Service Volume Share vs Gross Profit Share](charts/finding2_service_margin_mix.png)

### Finding 3: `KES 3,500` Stuck in Quoted/Cancelled Funnel, Concentrated in `Gate C` and `Rep_Achieng`
- **Evidence:** `10` non-return orders (`KES 3,500`) remain stalled in `quoted` or `cancelled`. `Gate C` suffered a `19.0%` drop-off rate (`KES 1,900` leaked across `4` of `21` orders), while `Rep_Achieng` converted `77.3%` (`17/22`) vs. `Rep_Kariuki` at `95.7%` (`45/47`) and `Direct` at `98.4%` (`63/64`). Meanwhile, `4` reprint returns cost `KES 2,430` net (`KES 61,090 -> KES 58,660`).
- **So what:** Add an automated 2-hour WhatsApp follow-up trigger on unpaid `quoted` jobs in `Gate C` and audit courier handoff delays in `Gate C` before onboarding more reps.

![Finding 3: Funnel Leakage by Zone and Rep Conversion](charts/finding3_funnel_leak_and_rep_roi.png)

## 3. Data Limitations & Caveats
- **Two-Month Window (`Aug–Sep 2026`):** Reflects start-of-semester printing bursts (`JKUAT` class reps / societies) vs. normal course weeks, not full-year academic holiday seasonality.
- **Variable Cost Scope:** `cost_kes` captures paper, toner, ink, binding coils, lamination pouches, and per-order electricity (`config.yaml`), excluding fixed Juja shop rent and salaried staff pay.
- **Repeat-Rate Context:** Overall repeat-buyer rate sits at `47.2%` (`25/53` customers with `>= 2` orders, above `inkOS`'s `40%` floor), yet `28` August customers (`52.8%`) churned before September, showing repeat activity was front-loaded within August rather than retained month-over-month.
