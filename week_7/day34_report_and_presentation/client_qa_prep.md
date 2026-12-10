# Client Q&A Preparation & Peer Review Log (`inkOS`)

## 1. Written Answers to Five Likely Client Questions

| Likely Client Question | Prepared Data-Backed Answer |
| :--- | :--- |
| **1. How did you decide which customers are "at risk"?** | Using the explicit rule set before analysis: `Lapsed` = ordered in August with zero orders in September (`28` accounts, `KES 11,690` Aug spend); `Declining` = September spend below `50%` of August (`4` accounts, `KES 5,040` drop). |
| **2. Is September simply a slower semester month?** | Possibly in part. Two months (`Aug–Sep 2026`) cannot rule out academic-calendar seasonality. If `inklessHQ Juja` provides prior-year Aug–Sep logs, we can run the same `clean.py` pipeline to compare year-over-year retention. |
| **3. Can we trust these figures when the raw Excel sheet had blanks and duplicate rows?** | Yes. [`output/4_inkOS_Data_Quality_Note.pdf`](output/4_inkOS_Data_Quality_Note.pdf) and Day 32's [`cleaning_log.csv`](../day32_data_acquisition_and_cleaning/data/clean/cleaning_log.csv) log every fix (`5` spacer blanks and `5` duplicates dropped; `7` costs backfilled via `config.yaml`; `4` returns + `10` quotes flagged rather than hidden). Net realized revenue reconciles cleanly at `KES 58,660.00`. |
| **4. Why did those `28` August students stop coming back?** | Transaction logs show *that* they stopped and *which zone/service* they used last, not *why*. Recommendation #1 asks reps to log the exact stop reason (speed, price, competitor, or end of attachment/exams) during this week's WhatsApp calls. |
| **5. What is the single highest-ROI thing to do tomorrow morning?** | Open [`at_risk_customers.xlsx`](../day33_analysis_and_visualization/output/at_risk_customers.xlsx) and message the top `4` `Declining` + top multi-order `Lapsed` accounts (`Amina Hassan`, `Patrick Njoroge`, `Lydia Muthoni`, `George Kamau`, `Brian Mwangi`, `Faith Wanjiku`, `Kevin Ochieng`) while nudging the `KES 1,900` unpaid `Gate C` quotes. |

---

## 2. Peer-Review & Pre-Delivery Checklist Fixes
- **Contrast Fix Caught During Visual Review:** Initial PDF table headers on `kpi_tbl`, `findings_tbl`, and `Top-8 Priority Accounts` used dark navy font over a dark navy header fill; switched to crisp white `s_th` header text and widened the `Rank` column (`11mm -> 13mm`) so `"Rank"` never wraps awkwardly.
- **Verification Matrix:**
  - Every metric in the 4-page PDF report, 5-slide deck, and Streamlit dashboard is computed programmatically from the identical `orders_clean.csv` source.
  - All 3 charts carry finding-led titles rather than topic labels.
  - All 3 recommendations assign explicit owners, target dates, and KES amounts at stake.
  - Seasonality limit is stated on Page 1 of [`1_inkOS_Customer_Risk_Report.pdf`](output/1_inkOS_Customer_Risk_Report.pdf).
  - Dashboard renders cleanly without authentication and uses mobile-first CSS breakpoints (`<= 768px`).
