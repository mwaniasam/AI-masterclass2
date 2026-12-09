# M-Pesa Business Tracker: Executive Treasury & Cash Flow Workbench

A commercial-grade, Light Editorial Fintech Streamlit SaaS workbench built for Kenyan SMEs (`Savannah Fresh Mart · Till 847291` 90-day demo dataset plus resilient CSV/Excel upload for live Safaricom statements).

- **Live Deployment:** [https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/](https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/)
- **Release Tag:** `week5-v1.5`

---

## Architecture

- `.streamlit/config.toml` — Light Editorial Fintech theme (`#F8FAFC` canvas, `#FFFFFF` elevated cards, `#059669` M-Pesa Emerald, `#0F172A` ink, minimal toolbar)
- [`styles.py`](styles.py) — `Plus Jakarta Sans` & `Inter` typography (`tabular-nums`), hidden prototype chrome, left-rail SaaS navigation, inline SVG sparklines, and custom HTML executive widgets
- [`data_engine.py`](data_engine.py) — 90-day Kenyan SME transaction generator (`SJK48X9P2Q`-style receipt codes, tiered Safaricom fees, keyword auto-categorization) and resilient CSV/Excel uploader
- [`analytics.py`](analytics.py) — Period-over-period KPIs, Working Capital scorecard, Priority Action Queue, Recent Activity Feed, Channel Mix, Plotly charts, split-column Customer CRM, Anomaly Radar, and 4-sheet Excel export
- [`app.py`](app.py) — Left-rail navigation shell, top period segmented controls, compact `st.popover` filters, and 5 dedicated analytical pages
- [`requirements.txt`](requirements.txt) — Standalone deployment dependencies (`streamlit`, `pandas`, `numpy`, `plotly`, `openpyxl`)

---

## Five Workspace Views

1. **Executive Overview:** 4 KPI cards with inline SVG sparklines (`Net Cash Flow +KES 572,064`, `Gross Inflows KES 1,961,232`, `Operating Outflows KES 1,380,758`, `Safaricom Fees KES 8,411`), Treasury & Working Capital scorecard (Closing Float `KES 717,064`, Est. Working Capital Limit `KES 294,000`), Cash Flow Trajectory (`Net Curve` area / `Cash In / Out` bars), Priority Action Queue, and Recent Completed Activity feed.
2. **Sales & Peak Hours:** Day-of-Week × Hour-of-Day revenue matrix (`AOV KES 4,647`, peak window `16:00 - 17:00`), Payment Channel Mix horizontal stacked breakdown (`Buy Goods Till`, `Paybill`, `Pochi la Biashara`, `Direct Send Money`), and Ticket Size Brackets.
3. **Fee Leakage & Expenses:** Safaricom tariff tracker (`0.43%` of gross inflows), hierarchical category expense bars (`Inventory/Suppliers 56%`), channel fee breakdown, small-withdrawal batching flags (`36` withdrawals <= KES 2.5k saving ~`KES 304`), and keyword rulebook.
4. **Customers & Payees:** Repeat vs. one-time revenue split (`52.8%` repeat across `10` core buyers out of `220` unique payers), clean `Customer Name` / `M-Pesa ID` leaderboard, and Top Suppliers & Outgoing Payees table.
5. **Audit & Reconciliation:** Severity-filterable Anomaly & Leakage Radar (`8` flags in demo), searchable transaction ledger with optional failed-attempt toggle, and 1-click CSV + 4-sheet Excel (`Summary P&L`, `Category Summary`, `Categorized Transactions`, `Anomaly Flags`) exports.

---

## Run Locally

```bash
pip install -r week_5/day25_mpesa_business_tracker/requirements.txt
streamlit run week_5/day25_mpesa_business_tracker/app.py
```

---

## Commercial Pricing Note

- **Setup Package:** **KES 20,000 one-time** (within the KES 15,000–25,000 SME range: covers custom M-Pesa statement parser rules, merchant branding, Streamlit Cloud deployment, and a 30-minute owner/bookkeeper walkthrough).
- **Optional Monthly Support:** **KES 5,000/month** for Safaricom statement format updates and monthly category/reconciliation rule tuning.
