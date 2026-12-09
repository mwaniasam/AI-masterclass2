# M-Pesa Business Tracker: Executive Dark Fintech Dashboard

An executive-grade, Dark Fintech Slate Streamlit workbench built for Kenyan SMEs (`Savannah Fresh Mart · Till 847291` 90-day demo dataset plus resilient CSV/Excel upload for live Safaricom statements).

- **Live Deployment:** [https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/](https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/)
- **Release Tag:** `week5-v1.3`

---

## Architecture

- `.streamlit/config.toml` — Dark Fintech Slate theme (`#0A0E17` canvas, `#121826` surface, `#00B359` M-Pesa Emerald)
- [`styles.py`](styles.py) — `Inter` typography, `tabular-nums`, sleek pill tabs, and custom HTML KPI cards
- [`data_engine.py`](data_engine.py) — 90-day Kenyan SME transaction generator (`SJK48X9P2Q`-style receipt codes, tiered Safaricom fees, keyword auto-categorization) and resilient CSV/Excel uploader
- [`analytics.py`](analytics.py) — Period-over-period KPIs, Plotly charts (velocity, Day×Hour heatmap, ticket brackets, channel donut, fee & category bars), repeat customer/supplier CRM, anomaly radar, and 4-sheet Excel export
- [`app.py`](app.py) — Global sidebar controls + 5 focused analytical tabs
- [`requirements.txt`](requirements.txt) — Standalone deployment dependencies (`streamlit`, `pandas`, `numpy`, `plotly`, `openpyxl`)

---

## Five Analytical Workspaces

1. **Executive Overview:** 4-column KPI strip (`Net Cash Flow +KES 572,064`, `Gross Inflows KES 1,961,232`, `Total Outflows KES 1,380,758`, `M-Pesa Fees KES 8,411` — each with period momentum badges), automated Cash Health banner, and Cash Flow Velocity chart with Weekly/Daily cadence switcher.
2. **Sales & Peak-Hours:** Day-of-Week × Hour-of-Day revenue heatmap, ticket-size distribution (`AOV KES 4,647`), and inflow channel split donut (`Buy Goods Till`, `Paybill`, `Pochi la Biashara`, `Direct Send Money`).
3. **Fee Leakage & Expenses:** Hidden Safaricom fee tracker (`0.43%` of gross revenue), category expense breakdown (`Inventory/Suppliers`, `Staff/Wages`, `Rent`, `Utilities & KPLC`, `Fuliza/Loans`, `Airtime/Data`, `Personal Drawings`), keyword rulebook, and small-withdrawal batching flags (`36` withdrawals <= KES 2.5k).
4. **Customer & Supplier CRM:** Repeat vs. one-time revenue split (`52.8%` repeat across `10` core buyers out of `220` payers), top repeat customers leaderboard, and top outgoing suppliers/payees.
5. **Anomaly Radar & Export:** Flags duplicate payouts within 10 minutes, outflows above `2.5 SD`, and after-hours withdrawals (`8` flags in demo), paired with a searchable ledger and 1-click CSV + 4-sheet Excel (`Summary P&L`, `Category Summary`, `Categorized Transactions`, `Anomaly Flags`) exports.

---

## Run Locally

```bash
pip install -r week_5/day25_mpesa_business_tracker/requirements.txt
streamlit run week_5/day25_mpesa_business_tracker/app.py
```

---

## Commercial Pricing Note

- **Setup Package:** **KES 20,000 one-time** (within the KES 15,000–25,000 SME range: covers custom M-Pesa statement parser rules, brand theming, Streamlit Cloud deployment, and a 30-minute owner/bookkeeper walkthrough).
- **Optional Monthly Support:** **KES 5,000/month** for Safaricom statement format updates and monthly category/reconciliation rule tuning.
