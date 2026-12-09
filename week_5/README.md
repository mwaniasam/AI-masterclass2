# Week 5: Dashboards and Reporting

Interactive Streamlit dashboards and executive reporting deliverables from Week 5 (Track B: Data Analyst).

---

## Folder Structure

```text
week_5/
|-- README.md
|-- day21_nakuru_attendance_dashboard/
|   |-- data/
|   |   \-- nakuru_daily_attendance.csv
|   |-- app.py
|   \-- notes.md
|-- day22_teacher_attendance_portal/
|   |-- data/
|   |   |-- term3_all_classes.csv
|   |   |-- teacher_form2_north.csv
|   |   \-- teacher_form4_south.csv
|   |-- app.py
|   \-- notes.md
|-- day23_ngo_nutrition_storytelling/
|   |-- data/
|   |   \-- ngo_nutrition_outcomes.csv
|   |-- charts/
|   |   |-- finding1_county_performance.png
|   |   |-- finding2_attendance_vs_weight_gain.png
|   |   \-- finding3_age_group_outcomes.png
|   |-- nutrition_storytelling.py
|   \-- notes.md
|-- day24_automated_ngo_reports/
|   |-- data/
|   |   \-- ngo_nutrition_outcomes.csv
|   |-- charts/
|   |   |-- county_weight_gain.png
|   |   |-- attendance_vs_gain.png
|   |   \-- age_group_weight_gain.png
|   |-- reports/
|   |   |-- report_2026-12-07.html
|   |   \-- report_2026-12-08.html
|   |-- generate_weekly_report.py
|   \-- notes.md
\-- day25_mpesa_business_tracker/
    |-- .streamlit/
    |   \-- config.toml
    |-- data/
    |   \-- mpesa_business_statement.csv
    |-- analytics.py
    |-- app.py
    |-- data_engine.py
    |-- notes.md
    |-- README.md
    |-- requirements.txt
    \-- styles.py
```

---

## Day 21: Building with Streamlit (Nakuru Principal Attendance Dashboard)

Interactive morning attendance monitor across 5 classes (`50` school days / `250` rows, `2026-09-07` to `2026-11-13`) with a sidebar date-range slider defaulting to the last 30 days, three KPI metric cards, and a multi-class trend chart.

- **Last 30 Days (`2026-10-14` to `2026-11-13`)**: `88.6%` overall (`4,485 / 5,060` student-days), best class `Form 1 East` (`95.2%`), worst class `Form 3 Central` (`77.5%`).
- **Expected CSV Columns**: `date`, `class_name`, `students_present`, `students_total`.

```bash
streamlit run week_5/day21_nakuru_attendance_dashboard/app.py
```

---

## Day 22: Advanced Streamlit Components (Class Teacher Attendance Portal)

Extends the attendance dashboard with CSV upload (`st.file_uploader`), class dropdown (`st.selectbox`), date range picker (`st.date_input`), side-by-side trend & class/weekday charts, `@st.cache_data`, and filtered CSV export (`st.download_button`).

- **Tested Datasets**: Default Term 3 multi-class CSV (`89.6%`, `250` rows), `teacher_form2_north.csv` (`Form 2 North`, `87.7%`, `30` rows), and `teacher_form4_south.csv` (`Form 4 South`, `93.8%`, `30` rows).
- **Pricing Model**: **KES 45,000** one-time setup + **KES 6,000/month per school** (per-school flat pricing avoids penalizing teacher onboarding and matches zero marginal hosting cost).

```bash
streamlit run week_5/day22_teacher_attendance_portal/app.py
```

---

## Day 23: Data Storytelling (Nairobi NGO Nutrition Outcomes)

Translates 6-month outcomes across 180 enrollees (`Kajiado`, `Kiambu`, `Turkana`) into three plain-language donor headlines and dedicated 300 DPI charts:

1. **Kajiado clinics delivered the strongest child and maternal recovery gains** (`3.71 kg` vs. Kiambu `3.31 kg` and Turkana `2.67 kg`).
2. **Participants who attended nutrition sessions consistently gained more weight** ($r = 0.797$).
3. **Younger children aged six to twenty-three months responded fastest to support** (`3.73 kg` vs. `3.14 kg` for 24–59 months and `2.82 kg` for Pregnant & Lactating).

```bash
python3 week_5/day23_ngo_nutrition_storytelling/nutrition_storytelling.py
```

---

## Day 24: Automated Reports (Weekly Monday 07:00 HTML Report)

Generates three PNG charts, embeds them as base64 data URIs inside self-contained dated HTML reports (`reports/report_YYYY-MM-DD.html`), and supports Monday 07:00 scheduling via `schedule`:

```bash
python3 week_5/day24_automated_ngo_reports/generate_weekly_report.py
python3 week_5/day24_automated_ngo_reports/generate_weekly_report.py --schedule
```

---

## Day 25: Project — M-Pesa Business Tracker

Modular Light Editorial SaaS workbench (`week5-v1.5`, live at [https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/](https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/)) built on a 90-day Kenyan SME statement (`562` rows, `556` completed, `6` failed excluded) with responsive desktop/mobile left-rail navigation, compact popover filters, inline SVG sparklines, Treasury & Working Capital scorecard, Priority Action Queue, Day×Hour Revenue Matrix, Fee Leakage & Expenses, Customer & Supplier CRM, Anomaly Radar, and 4-sheet Excel export. Full details are in [`day25_mpesa_business_tracker/README.md`](day25_mpesa_business_tracker/README.md).

- **Verified Totals**: Net Cash Flow **+KES 572,064**, Gross Inflows **KES 1,961,232**, Outflows **KES 1,380,758**, M-Pesa Fees **KES 8,411** (`0.43%` of revenue), Closing Float **KES 717,064**, `8` anomalies flagged.

```bash
streamlit run week_5/day25_mpesa_business_tracker/app.py
```

---

## Setup

Install dependencies from the repository root:

```bash
pip install -r requirements.txt
```
