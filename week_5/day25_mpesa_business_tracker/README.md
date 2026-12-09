# M-Pesa Business Tracker: Savannah Fresh Mart (Till 847291)

An interactive Streamlit dashboard built on a 12-week Kenyan M-Pesa Till/Paybill business statement (`301` transactions from September to November 2026). Designed for SME owners and accountants to monitor daily inflows vs. supplier payouts, rank top payment channels, track weekly net cash flow, and export filtered reconciliation statements.

---

## Live Deployment & Portfolio Entry

- **Project Title:** M-Pesa Business Tracker — Savannah Fresh Mart
- **Summary:** Tracks daily M-Pesa inflows, supplier/utility withdrawals, top transaction channels, and weekly net cash flow with sidebar filters for transaction type, cash flow direction, and date window, plus drag-and-drop CSV upload for live client statements.
- **Live Dashboard URL:** [https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/](https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/)
- **GitHub Folder:** [`week_5/day25_mpesa_business_tracker/`](./)
- **Release Tag:** `week5-v1.0`

---

## Key Verified Metrics (12-Week Sample Statement)

| Metric | Value | Notes |
|:---|---:|:---|
| **Total Completed Transactions** | 294 | Excluded 7 `Failed` entries from revenue totals |
| **Total Paid In** | KES 1,517,610 | Across 242 completed inflow transactions |
| **Total Withdrawn** | KES 1,014,358 | Across 52 supplier, utility, and float-sweep payouts |
| **Net Cash Flow** | +KES 503,252 | Positive net cash retention over Q4 sample |
| **Avg Inflow Ticket** | KES 6,271 | Weighted across Till, Paybill, and C2B inflows |
| **Top Inflow Channel** | Paybill Settlement | KES 898,153 (followed by Buy Goods Till at KES 460,285) |

---

## Expected M-Pesa Statement CSV Format

The bundled sample lives at [`data/mpesa_business_statement.csv`](data/mpesa_business_statement.csv). Uploaded Safaricom/M-Pesa business statement CSVs must include:

- `Receipt No.`
- `Completion Time` (`YYYY-MM-DD HH:MM:SS`)
- `Details`
- `Transaction Status` (`Completed` rows are included in financial KPIs)
- `Paid In`
- `Withdrawn`
- Optional: `Transaction Type` (inferred automatically from `Details` if absent) and `Balance`

---

## Run Locally

```bash
pip install -r requirements.txt
streamlit run week_5/day25_mpesa_business_tracker/app.py
```

---

## Deploy to Streamlit Community Cloud

1. Push the repository to GitHub (including `requirements.txt`).
2. Open [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app**, select `mwaniasam/AI-masterclass2`, branch `main`, and set **Main file path** to:
   `week_5/day25_mpesa_business_tracker/app.py`
4. Click **Deploy** and copy the resulting `*.streamlit.app` URL back into this README.

---

## Commercial Pricing Note

- **Setup Package:** **KES 20,000 one-time** (within the KES 15,000–25,000 SME range: covers custom M-Pesa statement parser rules, brand theming, Streamlit Cloud deployment, and a 30-minute owner/bookkeeper walkthrough).
- **Optional Monthly Support:** **KES 5,000/month** for format updates if Safaricom changes statement headers plus monthly reconciliation template adjustments.
