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
\-- day22_teacher_attendance_portal/
    |-- data/
    |   |-- term3_all_classes.csv
    |   |-- teacher_form2_north.csv
    |   \-- teacher_form4_south.csv
    |-- app.py
    \-- notes.md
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

## Setup

Install dependencies from the repository root:

```bash
pip install -r requirements.txt
```
