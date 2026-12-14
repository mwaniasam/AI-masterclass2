# Day 39: Client Outreach Playbook & Weekly Pipeline System

## 1. Five Data-Rich Kenyan Business Segments Without Full-Time Analysts

| Segment | Priority | Operational Pain Point | Matching Portfolio Proof |
| :--- | :---: | :--- | :--- |
| **Wholesale & Distribution (Nairobi / Kiambu / Kisumu)** | `HIGH` | Multi-branch Excel order books hide lapsed buyers and SKU stockouts | [Otieno Wholesale Report](../../week_6/day30_business_analysis_report/README.md) & [Atieno Excel Pipeline](../../week_6/day28_excel_integration_for_clients/README.md) |
| **SACCOs, Microfinance & LPO Financiers** | `HIGH` | Paper/spreadsheet checks miss repayment drift and borrower risk | `https://www.mwaaniasam.com/aegisveritas/` & `https://www.mwaaniasam.com/consulting/` |
| **NGOs & Development Organizations** | `HIGH` | Field clinic and beneficiary CSVs consume days for donor reporting | [NGO Nutrition Automation](../../week_5/day24_automated_ngo_reports/notes.md) |
| **SME Retail, Clinics & Digital Print Hubs** | `MEDIUM` | M-Pesa statements & counter logs hide fee leakage and quote drop-offs | [M-Pesa Tracker Live](https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/) & [`inkOS` Case Study](../../week_7/README.md) |
| **Schools & Training Institutions** | `MEDIUM` | Paper/Excel attendance & fee tracking delays early intervention | [Nakuru Attendance Portal](../../week_5/day22_teacher_attendance_portal/notes.md) |

---

## 2. Specific Observation-First Outreach Templates (Five Ready Slots)

**Rule:** Never send `"Hi, I am a data analyst looking for work."` Every message names one specific operational bottleneck observed on their post, role, or company page.

### Target 1 — LinkedIn DM (Finance / Credit Manager at a SACCO or LPO Lender)
> "Hi [Name], I noticed [SACCO/Firm] actively funds SME working capital and LPOs. I recently built an automated procurement/borrower verification engine in Python + PostgreSQL (with M-Pesa cash-flow health checks) and packaged fixed-scope SME reporting tools here: `https://www.mwaaniasam.com/consulting/`. Happy to share a 2-minute walkthrough on how teams flag slipping accounts early?"

### Target 2 — Facebook Group Reply / DM (`Biashara Kenya` or `Kenya Business Network` Owner Posting About Monday Excel Work)
> "Hello [Name], saw your post about spending Monday mornings reconciling branch Excel sheets and M-Pesa Till statements. I built a lightweight M-Pesa Business Tracker (`https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/`) that flags Safaricom fee leakage, repeat customers, and anomaly payouts automatically from CSV exports. Would you like me to run a quick sample view on anonymized numbers?"

### Target 3 — Upwork Proposal (Nairobi / Remote NGO Data Cleaning & Reporting Job)
> "Your listing mentions inconsistent dates, mixed currency text, and manual donor charts across monthly field spreadsheets. In a recent engagement ([`week_7/clean.py`](../../week_7/day32_data_acquisition_and_cleaning/clean.py)), I built a decision-logged Python cleaning pipeline that audits raw defects before touching a row, preserves reversals cleanly via flags, and outputs both a 4-page PDF brief and formatted Excel workbook within 5 days (`https://www.mwaaniasam.com/consulting/`). Available to audit a sample sheet today."

### Target 4 — LinkedIn DM (Operations Lead at a Multi-County Wholesale Distributor)
> "Hi [Name], I follow [Company]'s distribution expansion across Nairobi and regional depots. When distributors pass ~200 monthly orders, top 3 accounts often mask quiet churn across smaller stockists. I put together an automated multi-sheet Excel + Streamlit churn pipeline that exports a weekly priority win-back list in 60 seconds. Worth sending over a 1-page sample PDF?"

### Target 5 — WhatsApp Business Owners Group Follow-Up (Retail / SME Operator)
> "Hi [Name], saw the discussion on tracking repeat walk-ins vs. one-time M-Pesa buyers. I built a zero-login mobile dashboard (`https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/`) for Kenyan SMEs that splits net cash flow, M-Pesa charges, and peak business hours straight from your Safaricom statement. Happy to share a 30-second video clip or test sheet."

---

## 3. Community Visibility Plan (2 LinkedIn + 2 Facebook Groups)
- **Groups to Engage Weekly:** `Kenya Business Network` (Facebook), `Biashara Kenya` (Facebook), `NGO Kenya Network` (LinkedIn), `Kenya SACCO Leaders` (LinkedIn).
- **Friday Value Post Rule:** Share one concrete diagnostic insight once per week (no direct pitch) — e.g., *"Why a `+70%` September revenue jump can still hide a `55%` drop in regular repeat buyers when 3 anchor accounts carry the month"* — linking gently to the methodology in `README` or `mwaaniasam.com/consulting/`.

---

## 4. Weekly Repeatable Outreach System (5 Touchpoints / Week)

| Day | Action | Volume | Monthly Run-Rate |
| :--- | :--- | :---: | :---: |
| **Monday** | Find 2 LinkedIn/FB operators posting operational Excel/M-Pesa pain; send 2 observation DMs | `2` | `8` DMs/mo |
| **Wednesday** | Follow up on Monday DMs + submit 2 tailored Upwork / remote proposals referencing live proof | `2` | `8` proposals/mo |
| **Friday** | Publish 1 useful data-insight post/comment inside target Kenyan SME or NGO group | `1` | `4` group posts/mo |
| **Total System** | **Steady cadence (`5` touchpoints/week -> `20/month` -> `1–2` closed scopes at `5–10%` conversion)** | **`5/wk`** | **`20/mo`** |
