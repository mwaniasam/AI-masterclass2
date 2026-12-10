# Day 34 Notes: Report, Presentation & Interactive Client App (`inkOS`)

## Delivery Checklist Verification
- **Executive Summary First:** Opening paragraph on Page 1 of [`output/1_inkOS_Customer_Risk_Report.pdf`](output/1_inkOS_Customer_Risk_Report.pdf) carries the entire core finding (`32/53` accounts at risk = `KES 16,730/mo`, `+70.8%` headline masking `-55.3%` broad-base drop, top-3 concentration at `74.7%`).
- **Four-Page Report Structure:**
  1. Context, KPI strip, and 5-line data quality + seasonality summary
  2. Findings table (`Headline / Evidence / So What`) and ranked actions (`Owner`, `Date`, `Value at Stake`)
  3. Charts 1 & 2 (Cohort churn + Service margin mix)
  4. Chart 3 (`Gate C` funnel leak) + Top-8 win-back accounts
- **Five-Slide Management Deck:** [`output/2_inkOS_Findings_Deck.pdf`](output/2_inkOS_Findings_Deck.pdf) & editable [`output/2_inkOS_Findings_Deck.pptx`](output/2_inkOS_Findings_Deck.pptx) follow `Hook -> KPIs -> Main Chart -> Supporting Charts -> Ranked Actions`.
- **Client Q&A & Visual Review Fix:** [`client_qa_prep.md`](client_qa_prep.md) prepares verbatim answers to 5 common client pushbacks. Visual PDF inspection caught dark-on-dark table headers on initial build (switched to white `s_th` header text) and invoice column string overflow (switched to `Paragraph` cell wrapping).
- **Mobile-Responsive Dashboard:** [`dashboard/app.py`](dashboard/app.py) loads [`data/orders_clean.csv`](data/orders_clean.csv) with zone/month/rep/category filters and single-column mobile card stacking (`@media (max-width: 768px)`), verified via Streamlit `AppTest`.
