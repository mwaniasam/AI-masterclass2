# Phase II - Track B: Data Analyst - Week 5 - Day 25: Project — Interactive Dashboard

Course Day: Day 25 of 40  
Track: Track B (Data Analyst)  
Focus: End-to-End Streamlit Portfolio App, M-Pesa Statement Parsing, Multi-Filter Interactivity, and Cloud Deployment Prep  
Project: M-Pesa Business Tracker (Option 1)  

---

## Technical Implementation Notes

- **Status Filtering (`Transaction Status == 'Completed'`):** Raw M-Pesa exports include `Failed` or reversed transactions (`7` of `301` rows in [`data/mpesa_business_statement.csv`](data/mpesa_business_statement.csv)). Filtering strictly to `Completed` before summing `Paid In` and `Withdrawn` avoids inflating revenue.
- **Schema Normalization ([`load_mpesa_statement`](app.py)):** Strips comma formatting from currency strings, parses timestamps, computes `Net Cash Flow = Paid In - Withdrawn`, and infers `Transaction Type` from `Details` when uploading raw Safaricom CSVs without a category column.
- **Executive UX & Visual Storytelling:** Uses `.streamlit/config.toml` emerald theming (`#059669`), custom fintech KPI cards, one-click time window presets (`Last 7 Days`, `Last 30 Days`, `Full Period`, `Custom`), a top-bar `Upload CSV` popover, 7-day rolling inflow/outflow trendlines in Plotly, and a searchable bookkeeper export tab.
- **Project Report:** See [`README.md`](README.md) for verified figures, live Streamlit URL, and SME pricing.
