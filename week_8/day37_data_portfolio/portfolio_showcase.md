# Day 37: Client-Facing Data Portfolio & Profile Showcase

## 1. Three Strongest Lead Portfolio Items (Outcome-Focused)

### Lead Item 1: M-Pesa Business Tracker (Live Streamlit SaaS Workbench)
- **Problem:** Kenyan SME owners receive long Safaricom M-Pesa statements that hide Safaricom tariff leakage, peak sales windows, duplicate payouts, and whether daily net cash flow is actually rising or drifting negative.
- **Approach:** Built a modular Python + Streamlit + Plotly web application (`data_engine.py`, `analytics.py`, `styles.py`) with resilient CSV/Excel uploaders, mobile-first Light Editorial CSS, `@st.cache_data` caching, anomaly flagging, and a 4-sheet `openpyxl` bookkeeping export.
- **Finding:** Across a 90-day statement (`556` completed transactions), the tracker audited `KES 1,961,232` in gross inflows, `+KES 572,064` net cash flow, `KES 8,411` in M-Pesa fee leakage (`0.43%` of inflows), and automatically surfaced `8` duplicate/outlier anomalies.
- **Impact:** Gives non-technical SME owners a zero-login live link they can open on a phone in 30 seconds to audit fees, prioritize collections, and hand clean spreadsheets to their accountant.
- **Links:** Live App: `https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/` | GitHub Code: [`week_5/day25_mpesa_business_tracker/`](../../week_5/day25_mpesa_business_tracker/README.md)

### Lead Item 2: inklessHQ Juja (`inkOS`) Customer Churn, Margin & Funnel Engagement
- **Problem:** A campus print and digital-services operator saw healthy top-line print bursts in September yet suspected repeat walk-ins were slipping away and WhatsApp quotes were stalling unpaid.
- **Approach:** Built an audited Python cleaning pipeline (`audit_raw()` + `clean_orders()`, preserving negative returns and uncollected quotes via explicit flags), defined `Lapsed`/`Declining` rules up front, priced service margins from `config.yaml` direct costs, and packaged a 4-page PDF report, 5-slide deck, `32`-account Excel follow-up list, and mobile Streamlit explorer.
- **Finding:** Headline realized revenue rose `+70.8%` (`KES 22,560 -> KES 38,530`), masking a `55.3%` collapse across non-top-3 accounts and `KES 16,730/mo` in churn risk across `32` of `53` accounts; meanwhile Digital & eCitizen services (`CV Design` `93.8%`, `KRA Nil Returns` `95.0%`) drove `51.4%` of gross profit from `31.5%` of orders, and `Gate C` leaked `19.0%` of quotes (`KES 1,900`).
- **Impact:** Delivered a sorted 32-account WhatsApp win-back sheet ready for immediate rep outreach plus clear owner-and-deadline actions to tighten quote conversion.
- **Links:** Client Delivery Package: [`week_7/day35_delivery_and_retrospective/delivery_inkos/`](../../week_7/day35_delivery_and_retrospective/delivery_inkos/) | Dashboard App: [`week_7/day34_report_and_presentation/dashboard/app.py`](../../week_7/day34_report_and_presentation/dashboard/app.py)

### Lead Item 3: Otieno Wholesale Supplies Q3 Risk Report & Automated Excel Suite
- **Problem:** Wholesale managers manually stitched monthly spreadsheets together and missed silent customer attrition and county-level revenue concentration until quarterly targets were already lost.
- **Approach:** Implemented reproducible ingestion (`224` raw -> `220` clean orders), cohort retention diagnostics, and automated multi-sheet `openpyxl` report builders (`SUMMARY`, `MONTHLY TREND`, `CUSTOMER TIER`, embedded `BarChart`, `#,##0` KES currency formatting) paired with 4-page HTML/Markdown reports and 5-slide decks.
- **Finding:** Audited `KES 13,597,515` across Q3 (`+11.4%` Sep vs. Aug, `75.0%` multi-month retention) and exposed that the top `3` accounts hold `62.2%` of total business (`Atieno` companion pipeline separately isolated `Nairobi KES 4,564,505` and `Rice 25kg KES 5,202,550`).
- **Impact:** Replaces 45+ minutes of error-prone weekly copy-paste spreadsheet formatting with a single command that produces executive-ready `.xlsx` workbooks and decision slides.
- **Links:** Report & Excel Package: [`week_6/day30_business_analysis_report/`](../../week_6/day30_business_analysis_report/README.md) | Companion Excel Pipeline: [`week_6/day28_excel_integration_for_clients/`](../../week_6/day28_excel_integration_for_clients/README.md)

---

## 2. Ready-to-Paste External Profile Copy (GitHub, LinkedIn, Upwork)

> Note: External profile updates require your manual login to GitHub, LinkedIn, and Upwork. Copy these verified blocks directly into your profiles.

### GitHub Profile README / Bio
```text
Samuel Mwania — Python Systems & Data Analytics Engineer (Kenya)
Python | SQLite/PostgreSQL | Pandas | Streamlit | OpenPyXL

I turn messy Excel, M-Pesa, and SQL operational exports into audited KPI reports, win-back call lists, and mobile-ready dashboards for Kenyan SMEs, distributors, and service teams.

Featured Work:
1. M-Pesa Business Tracker (Live): https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/
2. inkOS Customer Churn & Margin Package: https://github.com/mwaniasam/AI-masterclass2/tree/main/week_7
3. Wholesale Churn & Excel Automation Suite: https://github.com/mwaniasam/AI-masterclass2/tree/main/week_6/day30_business_analysis_report
```

### LinkedIn Headline & About Section
- **Headline:** `Python Backend & Data Analytics Engineer | Turning Excel, SQL & M-Pesa Data Into Decision-Ready Dashboards | Pandas • Streamlit • PostgreSQL`
- **About:**
```text
I help Kenyan SMEs, wholesale distributors, and growing service businesses see where revenue is leaking and which customers are slipping away—without buying expensive BI licenses.

Using Python, SQL, automated Excel (openpyxl), and Streamlit, I take raw order books, Safaricom M-Pesa statements, or SQLite/PostgreSQL exports and deliver in 5 working days:
- An audited, repeatable cleaning pipeline (zero silent row drops)
- Customer retention, margin-mix, and concentration diagnostics
- A prioritized Excel action list your team can call today
- A mobile-ready interactive dashboard anyone can open without logging in

Live demo: https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/
Portfolio repo: https://github.com/mwaniasam/AI-masterclass2
```

### Upwork Overview & 3 Portfolio Cards
- **Title:** `Python Data Analyst | Streamlit Dashboards, Excel Automation & SQL Reporting`
- **Overview:** Focus on 5-day turnkey delivery (`raw export -> audited clean data -> executive PDF/deck + Excel action sheet + Streamlit link`), transparent fixed-price scoping (`$150–$400` / `KES 15K–50K` equivalent), and attach the 3 lead items above using rendered screenshots of the live M-Pesa dashboard and Day 33/Day 30 charts.
