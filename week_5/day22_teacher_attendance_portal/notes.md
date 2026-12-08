# Phase II - Track B: Data Analyst - Week 5 - Day 22: Advanced Streamlit Components

Course Day: Day 22 of 40  
Track: Track B (Data Analyst)  
Focus: `st.file_uploader`, `st.selectbox`, `st.date_input`, Side-by-Side `st.columns(2)` Charts, `@st.cache_data`, and `st.download_button`  
Project: Nakuru School Class Teacher Self-Service Attendance Portal  

---

## 1. How to Run

From the repository root:

```bash
streamlit run week_5/day22_teacher_attendance_portal/app.py
```

Expected CSV columns: `date`, `class_name`, `students_present`, `students_total`.

---

## 2. Verified Component & Multi-File Tests

Tested [`app.py`](app.py) using Streamlit `AppTest` and headless Chrome browser rendering across the default dataset and two separate teacher CSV uploads:

1. **Default Term 3 Dataset ([`data/term3_all_classes.csv`](data/term3_all_classes.csv), 250 rows):**
   - `All` classes: `89.6%` overall attendance rate, `39.4` average students present/day, lowest day `71.4%` (`Form 3 Central` on `2026-11-13`).
   - Class dropdown filtered to `Form 3 Central`: `82.2%` overall (`50` daily records), `34.5` average students present/day.
2. **Teacher Upload #1 ([`data/teacher_form2_north.csv`](data/teacher_form2_north.csv), 30 rows):**
   - Single-class CSV (`Form 2 North`, Oct–Nov): `87.7%` attendance rate; right-hand bar chart automatically switches to weekday breakdown (`Monday`–`Friday`) when only one class is present.
3. **Teacher Upload #2 ([`data/teacher_form4_south.csv`](data/teacher_form4_south.csv), 30 rows):**
   - Single-class CSV (`Form 4 South`, Oct–Nov): `93.8%` attendance rate; download button exports the filtered CSV cleanly.

---

## 3. Pricing Note (Per-School vs. Per-Teacher)

- **Recommended Model — Price Per School (Flat Institutional License):** Charge **KES 45,000 one-time** to build, configure CSV validation, and deploy to Streamlit Community Cloud, plus **KES 6,000/month** per school (covering hosting support, schema updates, and term-reset onboarding).
- **Why Per-School Beats Per-Teacher:** Pricing per teacher (e.g., KES 1,000/teacher/month) creates procurement friction and discourages the principal from rolling the tool out to all 15–25 class teachers. A flat per-school price aligns incentives around school-wide adoption, keeps billing simple for the school bursar, and preserves healthy engineering margins since Streamlit serves additional teachers on the same deployment at near-zero marginal cost.
