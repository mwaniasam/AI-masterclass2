# Day 38: Service Menu, Pricing Matrix & Quote Script

Anchored to Kenyan market rates and referenced against live rate structure at `https://www.mwaaniasam.com/consulting/` (`Tier 01: $150–$400`, `Tier 02: $400–$1,000`, `Tier 03: $1,000–$3,000`, `Retainer: $300–$800/mo`, `129.5 KES/USD`, `50% up front / 50% on delivery`, `100% up front under $200 / KES 25,000`).

---

## 1. Kenyan SME vs. International Consulting Reference Matrix

| Service Offering | Basic | Standard *(Most Chosen)* | Premium | Consulting Ref (`/consulting/`) |
| :--- | :---: | :---: | :---: | :--- |
| **1. Data Cleaning & Audit Pipeline** | `KES 10,000` (`$100`, `2d`) | `KES 18,000` (`$150`, `3d`) | `KES 28,000` (`$250`, `4d`) | `Tier 01` (`$150–$400`) |
| **2. Business Analysis & Executive Report** | `KES 15,000` (`$150`, `4d`) | `KES 25,000` (`$250`, `5d`) | `KES 40,000` (`$350`, `5d`) | `Tier 01–02` (`$150–$400+`) |
| **3. Interactive Streamlit Dashboard & Retainer** | `KES 28,000` (`$250`, `5d`) | `KES 45,000` (`$400`, `7d`) | `KES 12,000/mo` *(SME)* / `$300/mo` *(Global)* | `Tier 02 + Retainer` |

### Why Three Tiers Work
- **Basic (`KES 10K–28K`)** handles strict single-task budgets cleanly (raw CSV/audit note or standalone app) without under-pricing custom hours.
- **Standard (`KES 18K–45K`)** covers the complete decision package (cleaned data, 4-page PDF report, 5-slide deck, charts, Excel action sheet).
- **Premium (`KES 28K–40K` / Monthly Retainer)** mirrors full end-to-end delivery (`inkOS` `KES 40,000` benchmark) plus monthly refresh continuity.

---

## 2. Sample Quote Script (No Hedging, Negotiate Scope Only)

**Inquiry:** *"How much would it cost to analyze 6 months of our sales and M-Pesa data?"*

**Response:**
> "For a 6-month analysis, my standard package is **KES 25,000** (or `$250` for remote billing). That gives you an audited clean dataset with a data quality log, a 4-page executive report, three finding charts, a 5-slide management deck, and a prioritized Excel call list. Turnaround is 5 working days from receiving your files, with 50% up front and 50% on delivery. Should I send a one-page brief confirming scope?"
>
> *(If budget is tighter, e.g. `KES 15,000`: keep the rate intact and narrow scope cleanly to `Basic`: findings + 3 charts + Excel call list without the full slide deck.)*

---

## 3. Four Instant Client Answers

| Question | Prepared Direct Answer |
| :--- | :--- |
| **What do you do?** | I help Kenyan SMEs, distributors, and service teams stop revenue leaks by turning messy Excel, SQL, and M-Pesa exports into audited reports, action lists, and live dashboards. |
| **How much does it cost?** | Data packages start at `KES 10,000` (`Basic`), with most clients picking the `KES 25,000` `Standard` report package or `KES 40,000` full analytics + dashboard build. Full engineering & ML tiers sit at `https://www.mwaaniasam.com/consulting/`. |
| **How long does it take?** | `2–3` days for standalone cleaning pipelines; `5` working days for full analysis, report, deck, and dashboard from receipt of raw files. |
| **Do you have examples?** | Yes: live [M-Pesa Business Tracker](https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/), the `inkOS` 4-page report in [`week_7/`](../../week_7/day34_report_and_presentation/output/1_inkOS_Customer_Risk_Report.pdf), and engineering rates at `https://www.mwaaniasam.com/consulting/`. |
