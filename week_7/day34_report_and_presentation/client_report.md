# Customer Risk, Margin & Funnel Report: inklessHQ Juja (`inkOS`)

Prepared by Samuel Mwania | Period: August 1 – September 30, 2026 (`157` clean unique orders, `53` realized accounts)

> **Executive Summary:** Thirty-two of your `53` August–September accounts (`32/53`) are slipping away: `28` regular August accounts placed zero orders in September and `4` cut spend by more than half, putting **`KES 16,730`** in monthly revenue at immediate risk. Headline realized revenue rose **`+70.8%`** (`KES 22,560` to `KES 38,530`) only because three September anchor accounts grew to **`74.7%`** of total September sales, masking a **`55.3%`** contraction across all other customers (`KES 21,750` down to `KES 9,730`). Messaging the `28` lapsed accounts this week and closing the **`KES 3,500`** quoted funnel leak led by `Gate C` (`19.0%` drop-off) are the fastest levers to stabilize cash flow.

---

## Page 1: Context & Five-Line Data Quality Summary
1. Source dump (`167` raw rows, `Aug–Sep 2026`) was cleaned reproducibly: `5` blank rows and `5` counter duplicates removed (`157` unique orders).
2. `98` mixed timestamps, `32` `"KES ..."` text revenues, and `29` raw service spellings were standardized; `7` missing costs were backfilled via `config.yaml` unit rules.
3. `4` negative reprint returns (`KES -2,430.00`) and `10` unpaid `quoted`/`cancelled` rows (`KES 3,500.00`) are retained with boolean flags, excluded from realized revenue (`143` realized orders = `KES 61,090.00` gross, `KES 58,660.00` net after returns).
4. Student phone identifiers are masked (`2547XX***XXX`); variable costs exclude fixed shop rent and salaried base pay.
5. Seasonality limit: findings cover August and September 2026 only; full academic-year calendar variation cannot be ruled out without prior-year logs.

---

## Page 2: Findings & Ranked Action Plan

| # | Headline | Evidence (Aug–Sep 2026) | So What |
| :---: | :--- | :--- | :--- |
| **1** | Headline growth (`+70.8%`) masks a `55.3%` broad-base drop and `KES 16,730` churn risk | `Sep` rose `KES 22,560 -> KES 38,530`, yet top-3 accounts took `74.7%` (`KES 28,800`). Broad base fell `KES 21,750 -> KES 9,730`; `28` lapsed + `4` declining accounts. | Message the prioritized `32`-account Excel list via WhatsApp this week before concentration risk worsens. |
| **2** | Digital & eCitizen services generate `51.4%` of gross profit from `31.5%` of orders | `CV Design` (`93.8%`), `KRA Nil Returns` (`95.0%`), and `eCitizen` (`93.0%`) produced `KES 24,930` of `KES 48,507` gross profit; `Mono Print` took `19.6%` of orders for `5.8%` of profit. | Prompt reps and counter staff to cross-sell `CV`/`KRA` bundles at print pickup rather than discounting `Mono Print`. |
| **3** | `KES 3,500` sits stuck in `quoted`/`cancelled` jobs, led by `Gate C` (`19.0%` drop-off) | `10` unpaid quotes stalled: `Gate C` lost `KES 1,900` (`19.0%` drop-off) and `Rep_Achieng` converted `77.3%` vs. `Rep_Kariuki` at `95.7%`. | Trigger a 2-hour WhatsApp quote reminder on `Gate C` jobs and audit courier turnaround. |

### Ranked Recommendations
1. **Call/WhatsApp all `32` Lapsed & Declining accounts (`Shop Ops Lead + Rep_Kariuki`, Within 7 days, `KES 16,730/mo`):** Record why each stopped ordering (`delivery delay`, `pricing`, `term schedule`).
2. **Automate 2-hour WhatsApp quote nudge + fix `Gate C` handoff bottleneck (`Rep_Achieng`, Within 14 days, `KES 3,500` funnel leak):** Clear stalled PDF quotes before walk-ins switch competitors.
3. **Bundle Duplex + `CV`/`KRA` services across 10 mid-tier finalist/engineering reps (`inklessHQ Founder`, Q4 2026, Bring top-3 share below `50%`):** Diversify beyond 3 anchor accounts.

---

## Pages 3–4: Visual Charts & Companion Exports
- Full printable 4-page PDF: [`output/1_inkOS_Customer_Risk_Report.pdf`](output/1_inkOS_Customer_Risk_Report.pdf)
- Five-slide management presentation: [`output/2_inkOS_Findings_Deck.pdf`](output/2_inkOS_Findings_Deck.pdf) and [`output/2_inkOS_Findings_Deck.pptx`](output/2_inkOS_Findings_Deck.pptx)
- Supporting Day 33 visuals: [Finding 1](../day33_analysis_and_visualization/charts/finding1_lapsed_churn_risk.png), [Finding 2](../day33_analysis_and_visualization/charts/finding2_service_margin_mix.png), [Finding 3](../day33_analysis_and_visualization/charts/finding3_funnel_leak_and_rep_roi.png)
- Action call list: [at_risk_customers.xlsx](../day33_analysis_and_visualization/output/at_risk_customers.xlsx)
