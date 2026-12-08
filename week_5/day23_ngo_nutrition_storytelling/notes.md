# Phase II - Track B: Data Analyst - Week 5 - Day 23: Data Storytelling

Course Day: Day 23 of 40  
Track: Track B (Data Analyst)  
Focus: Plain-Language Donor Headlines, Chart Selection, Narrative Context, and Rehearsed Q&A Gaps  
Project: Nairobi NGO 6-Month Nutrition Program Donor Presentation  

---

## 1. Three Donor-Ready Headlines (Plain Language, Zero Jargon)

1. **County Performance:**
   > **Kajiado clinics delivered the strongest child and maternal recovery gains**
   - *Context:* We expected all three counties to track near the 3.0 kg six-month benchmark. Kajiado averaged `3.71 kg` and Kiambu averaged `3.31 kg`, whereas Turkana averaged `2.67 kg`—highlighting a need for targeted field support in Turkana.
   - ![County Performance](charts/finding1_county_performance.png)

2. **Attendance vs. Outcomes:**
   > **Participants who attended nutrition sessions consistently gained more weight**
   - *Context:* Across all 180 enrollees, session attendance shows a strong positive relationship with total weight gain ($r = 0.797$), confirming that retention and follow-up visits directly translate into recovery.
   - ![Attendance vs Weight Gain](charts/finding2_attendance_vs_weight_gain.png)

3. **Age Group Differences:**
   > **Younger children aged six to twenty-three months responded fastest to support**
   - *Context:* Infants and toddlers aged `6-23 months` gained an average of `3.73 kg`, outpacing `24-59 months` (`3.14 kg`) and `Pregnant & Lactating` mothers (`2.82 kg`), which supports prioritizing early-window enrollment.
   - ![Age Group Outcomes](charts/finding3_age_group_outcomes.png)

---

## 2. Rehearsal Q&A: Questions Raised That Need Follow-Up Data

During a 5-minute spoken rehearsal with a non-technical listener, three questions came up that the current 5-column CSV cannot answer directly:

1. *"Did Turkana participants start out more severely malnourished, or did clinics there run out of supplements?"* — Our CSV tracks `weight_gain_kg` and `sessions_attended`, not baseline starting weight or clinic stockout logs.
2. *"Why did some families attend fewer than six sessions—distance to the clinic or seasonal migration?"* — Requires adding a `distance_km` or `dropout_reason` column in next quarter's intake form.
3. *"Are weight gains sustained three months after graduation?"* — Requires a post-exit 90-day follow-up check.

---

## 3. Pricing Note (NGO 6-Month Program Analysis)

- **Six-Month Donor Impact Analysis Package:** **KES 75,000 one-time** (covers data cleaning across field clinic sheets, statistical verification, three donor-ready charts, a plain-language executive deck/brief, and one live dry-run rehearsal with the program director).
