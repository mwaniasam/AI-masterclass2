# Phase II - Track B: Data Analyst - Week 5 - Day 25: Project — Interactive Dashboard

Course Day: Day 25 of 40  
Track: Track B (Data Analyst)  
Focus: End-to-End Streamlit Financial Workbench, Chronological Balance Reconciliation, Anomaly Detection, and Cloud Deployment  
Project: M-Pesa Cash Flow & Reconciliation Workbench (Option 1)  

---

## Technical Implementation Notes

- **Chronological Reconciliation (`KES 0.00` Variance):** [`data/mpesa_business_statement.csv`](data/mpesa_business_statement.csv) stores `329` chronologically ordered entries (`319` Completed, `10` Failed). Opening Float (`KES 125,000.00`) + Completed Paid In (`KES 1,676,350.00`) - Completed Withdrawn (`KES 1,249,790.00`) equals the statement Closing Balance (`KES 551,560.00`) with zero variance.
- **Exception Auditing:** Separates `Failed` transactions (`KES 30,140` in uncompleted customer attempts) from revenue KPIs while surfacing them in the Reconciliation tab alongside payouts exceeding `1.5x` median payout (`KES 31,860+`).
- **Executive UX:** Uses `.streamlit/config.toml` (`#00875A` / `#059669` accent on a clean `#F7F8FA` surface), a quiet single-row filter strip, 4 Stripe-style metric cards with real period momentum deltas, and 3 focused tabs (`Cash Flow & Float`, `Reconciliation & Exceptions`, `Transactions & Export`).
- **Project Report:** See [`README.md`](README.md) for verified figures, live Streamlit URL, and SME pricing.
