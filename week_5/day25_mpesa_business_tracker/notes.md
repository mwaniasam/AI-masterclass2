# Phase II - Track B: Data Analyst - Week 5 - Day 25: Project — Interactive Dashboard

Course Day: Day 25 of 40  
Track: Track B (Data Analyst)  
Focus: End-to-End Streamlit Portfolio App, M-Pesa Statement Parsing, Multi-Filter Interactivity, and Cloud Deployment Prep  
Project: M-Pesa Business Tracker (Option 1)  

---

## Technical Implementation Notes

- **Status Filtering (`Transaction Status == 'Completed'`):** Raw M-Pesa exports include `Failed` or reversed transactions (`7` of `301` rows in [`data/mpesa_business_statement.csv`](data/mpesa_business_statement.csv)). Filtering strictly to `Completed` before summing `Paid In` and `Withdrawn` avoids inflating revenue.
- **Schema Normalization ([`load_mpesa_statement`](app.py)):** Strips comma formatting from currency strings, parses timestamps, computes `Net Cash Flow = Paid In - Withdrawn`, and infers `Transaction Type` from `Details` when uploading raw Safaricom CSVs without a category column.
- **Caching & Portability:** Uses `@st.cache_data` keyed on `raw_bytes` (`uploaded.getvalue()`) and resolves the bundled CSV via `Path(__file__).resolve().parent` so the app runs identically locally or on Streamlit Community Cloud.
- **Project Report:** See [`README.md`](README.md) for verified figures, deployment steps, and SME pricing.
