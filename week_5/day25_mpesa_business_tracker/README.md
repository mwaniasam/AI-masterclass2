# M-Pesa Business Tracker: Savannah Fresh Mart (Till 847291)

An executive cash-flow and reconciliation workbench built on a 12-week Kenyan M-Pesa Till/Paybill statement (`329` transactions from September 1 to November 24, 2026). Designed for SME owners and accountants to monitor M-Pesa float liquidity, weekly inflows vs. outflows, peak trading weekdays, payment channels, exact balance reconciliation, failed-transaction revenue at risk, and large payout sign-offs.

---

## Live Deployment & Portfolio Entry

- **Project Title:** M-Pesa Cash Flow & Reconciliation Workbench — Savannah Fresh Mart
- **Summary:** Tracks M-Pesa closing float vs. a KES 50,000 buffer, period-over-period inflow momentum, weekly inflows vs. supplier/bank payouts, peak trading days, channel mix, exact opening-to-closing balance reconciliation (`KES 0.00` variance), failed-attempt revenue at risk, and searchable bookkeeper CSV exports.
- **Live Dashboard URL:** [https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/](https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/)
- **GitHub Folder:** [`week_5/day25_mpesa_business_tracker/`](./)
- **Release Tag:** `week5-v1.2`

---

## Key Verified Metrics (12-Week Sample Statement)

| Metric | Value | Notes |
|:---|---:|:---|
| **Completed Transactions** | 319 | Excluded 10 `Failed` entries (`KES 30,140` inflow attempts) |
| **Gross Inflows (Paid In)** | KES 1,676,350 | Across 259 completed customer receipts |
| **Total Outflows (Withdrawn)** | KES 1,249,790 | Across 60 supplier, utility, and float-sweep payouts |
| **Net Cash Flow** | +KES 426,560 | `25.4%` cash retention margin |
| **Opening -> Closing Float** | KES 125,000 -> KES 551,560 | Low point `KES 88,120`; `KES 0.00` reconciliation variance |
| **Top Inflow Channel** | Paybill Settlement | `KES 883,880` (followed by Buy Goods Till at `KES 580,780`) |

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

## Commercial Pricing Note

- **Setup Package:** **KES 20,000 one-time** (within the KES 15,000–25,000 SME range: covers custom M-Pesa statement parser rules, brand theming, Streamlit Cloud deployment, and a 30-minute owner/bookkeeper walkthrough).
- **Optional Monthly Support:** **KES 5,000/month** for format updates if Safaricom changes statement headers plus monthly reconciliation template adjustments.
