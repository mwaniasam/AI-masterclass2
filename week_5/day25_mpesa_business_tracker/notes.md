# Phase II - Track B: Data Analyst - Week 5 - Day 25: Project — Interactive Dashboard

Course Day: Day 25 of 40  
Track: Track B (Data Analyst)  
Focus: Modular Streamlit Fintech Architecture (`styles.py`, `data_engine.py`, `analytics.py`, `app.py`), Dark Fintech Slate Theme, Plotly Analytics, CRM, Anomaly Detection, and Multi-Sheet Excel Export  
Project: M-Pesa Business Tracker (Option 1)  

---

## Technical Implementation Notes

- **Modular Separation:** Splits visual system ([`styles.py`](styles.py)), ingestion & demo generation ([`data_engine.py`](data_engine.py)), and cached KPI/chart/anomaly logic ([`analytics.py`](analytics.py)) cleanly from layout routing ([`app.py`](app.py)).
- **Safaricom Tariff & Categorization Engine:** Estimates realistic tiered M-Pesa withdrawal and Paybill/Send Money fees when raw CSVs omit a `Fee` column, and maps counterparties to accounting categories via `DEFAULT_CATEGORY_RULES`.
- **Verified 90-Day Demo Output (`562` rows, `556` Completed, `6` Failed):**
  - Gross Inflows: `KES 1,961,232` (`+9.4%` 2nd half vs. 1st half) | Outflows: `KES 1,380,758` | M-Pesa Fees: `KES 8,411` (`0.43%` of revenue) | Net Cash Flow: `+KES 572,064`.
  - Anomalies flagged: `8` (`5` large outflows > 2.5 SD, `2` after-hours withdrawals, `1` duplicate payout within 10 minutes).
  - Fee optimization: `36` small withdrawals <= KES 2,500 costing `KES 1,044` (`KES 304` estimated savings when batched).
- **Full Documentation:** See [`README.md`](README.md) and live app at [https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/](https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/).
