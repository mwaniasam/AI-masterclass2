# Phase II - Track B: Data Analyst - Week 5 - Day 21: Building with Streamlit

Course Day: Day 21 of 40  
Track: Track B (Data Analyst)  
Focus: Streamlit Layout (`st.columns`, `st.metric`), Sidebar Date-Range Slider, Multi-Class Line Charts, and `@st.cache_data`  
Project: Nakuru Secondary School Principal's Daily Attendance Dashboard  

---

## 1. How to Run

From the repository root:

```bash
streamlit run week_5/day21_nakuru_attendance_dashboard/app.py
```

Or from inside `week_5/day21_nakuru_attendance_dashboard/`:

```bash
streamlit run app.py
```

---

## 2. Expected CSV Format

The dashboard reads [`data/nakuru_daily_attendance.csv`](data/nakuru_daily_attendance.csv) (250 rows covering 10 weeks / 50 school days from `2026-09-07` to `2026-11-13` across 5 classes). Any replacement CSV must include these four columns:

| Column | Type | Description | Example |
|:---|:---|:---|:---|
| `date` | `YYYY-MM-DD` | School calendar date | `2026-10-14` |
| `class_name` | `text` | Class identifier | `Form 3 Central` |
| `students_present` | `integer` | Headcount marked present | `34` |
| `students_total` | `integer` | Total enrolled class size | `42` |

---

## 3. Verified Dashboard Findings

- **Last 30 Days Default Window (`2026-10-14` to `2026-11-13`):**
  - **Overall Attendance Rate:** `88.6%` (`4,485 / 5,060` student-days)
  - **Best-Attending Class:** `Form 1 East` (`95.2%`)
  - **Worst-Attending Class:** `Form 3 Central` (`77.5%` — clear downward trend visible on the daily line chart)
- **Full 10-Week Window (`2026-09-07` to `2026-11-13`):**
  - **Overall Attendance Rate:** `89.6%` (`9,852 / 11,000` student-days)
  - **Best-Attending Class:** `Form 1 East` (`94.8%`)
  - **Worst-Attending Class:** `Form 3 Central` (`82.2%`)
- **Weighted Rate Rule:** Class and overall rates are calculated as `SUM(students_present) / SUM(students_total)` rather than averaging daily percentages, preventing small-class days from skewing school-wide figures.
