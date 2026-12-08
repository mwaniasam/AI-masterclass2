# Phase II - Track B: Data Analyst - Week 4 - Day 19: Writing Analytical Queries

Course Day: Day 19 of 40  
Track: Track B (Data Analyst)  
Focus: Conditional Aggregation, Window Functions (`LAG`, Cumulative `SUM() OVER`), Avoiding `SELECT *`, and `EXPLAIN QUERY PLAN`  
Project: Nairobi Wholesale Distributor CFO Board-Level Trend Analysis  

---

## 1. Board Report Findings (Executive Interpretation)

1. **County Order Fulfillment Mix (Completed vs. Pending vs. Cancelled):**
   > Kisumu and Mombasa lead fulfillment at 71.4% completed orders (14.3% pending, 14.3% cancelled across 7 orders each), whereas Nairobi (66.7% completed, 22.2% pending, 11.1% cancelled), Nakuru (66.7% completed, 16.7% pending, 16.7% cancelled), and Eldoret (66.7% completed, 33.3% pending) carry higher unfinished order exposure.

2. **Consecutive Month-on-Month Account Growth (`LAG` Window Analysis):**
   > Three gold-tier accounts (`Hassan Traders`, `Kamau Stores`, and `Otieno Wholesale`) expanded order values for two or more consecutive months—led by `Hassan Traders` growing continuously from KES 64,000 in July to KES 144,000 in October—confirming reliable organic up-sell momentum among core regional buyers.

3. **Cumulative Active Revenue Trajectory (`SUM() OVER (ORDER BY ...)`):**
   > Active cumulative revenue expanded steadily from KES 50,400 on July 6 to KES 1,883,300 by October 25, adding KES 651,950 in October alone as key wholesale accounts scaled reorder sizes.

---

## 2. Technical & Optimization Notes

- **Explicit Column Selection:** Every query names only required columns instead of `SELECT *`, minimizing memory overhead and protecting scripts from schema changes.
- **Window Functions Without Row Collapse:** `LAG(order_value, 1)` and `LAG(order_value, 2)` partitioned by `customer_id` inspect prior monthly orders directly in SQL, verifying both strictly adjacent calendar months (`month_idx = prev_month_idx + 1`) and strictly rising order values.
- **Query Plan Optimization (`EXPLAIN QUERY PLAN`):** Adding `idx_customers_county` converts a full table scan (`SCAN customers`) into an indexed lookup (`SEARCH customers USING INDEX idx_customers_county (county=?)`).

![CFO Analytical Trends](charts/cfo_analytical_trends.png)
