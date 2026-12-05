# Phase II - Track B: Data Analyst - Week 4 - Day 17: Joins and Subqueries

Course Day: Day 17 of 40  
Track: Track B (Data Analyst)  
Focus: `INNER JOIN`, `LEFT JOIN ... IS NULL`, `HAVING`, and Window Functions (`DENSE_RANK()`)  
Project: Nairobi Wholesale Distributor Customer Tier & County Concentration Analysis  

---

## 1. What Each Query Answers & Why a Sales Manager Cares

1. **Orders Joined with Customer Account Tier (`INNER JOIN`)**
   - **Answers:** Which account tier (`gold`, `silver`, `bronze`) placed each recent order and what was the order value?
   - **Why it matters:** Lets dispatch and sales teams prioritize high-tier fulfillment instead of treating all orders identically in a flat spreadsheet.

2. **Repeat Customers with More Than 3 Active Orders (`GROUP BY ... HAVING COUNT(*) > 3`)**
   - **Answers:** Which customers reorder consistently (4+ active orders) and how much total spend do they drive?
   - **Why it matters:** `WHERE` filters individual rows before grouping, whereas `HAVING` filters groups after aggregation. This isolates loyal repeat buyers for volume rebates and credit-line reviews.

3. **Top Customer per County (`CTE + DENSE_RANK() OVER (PARTITION BY county ...)`)**
   - **Answers:** Who is the single largest account in each county, and is revenue concentrated in one region or spread across counties?
   - **Why it matters:** Prevents a single high-volume Nairobi or Mombasa account from hiding key regional anchors in Kisumu, Nakuru, and Eldoret—while `DENSE_RANK()` preserves ties cleanly if two accounts tie for first place.

4. **Diagnostic Bonus: Dormant Customers (`LEFT JOIN ... WHERE o.order_id IS NULL`)**
   - **Answers:** Which registered accounts have placed zero orders?
   - **Why it matters:** Surfaces `Baraka Distributors` (Nairobi, `gold` tier) with zero orders—an immediate outbound reactivation call.

---

## 2. Database & Findings

Schema and seed data live in [`data/schema_and_seed.sql`](data/schema_and_seed.sql) (13 customers and 33 orders across Sep–Oct 2026). All queries run via [`customer_revenue_joins.py`](customer_revenue_joins.py).

- **Tier Concentration:** Gold accounts (`Kamau Stores`, `Hassan Traders`, `Otieno Wholesale`, `Njoroge Supplies`) drive **KES 1,486,200** across 17 active orders, compared to Silver (KES 815,800 across 12 orders) and Bronze (KES 195,450 across 3 orders).
- **Repeat Accounts (>3 active orders):** 4 accounts qualify (`Hassan Traders` at KES 409,750 across 4 orders; `Kamau Stores` at KES 394,250 across 5 orders; `Otieno Wholesale` at KES 379,700 across 4 orders; `Njoroge Supplies` at KES 302,500 across 4 orders). Notice `Ochieng Supplies` placed 4 total orders, but 1 was cancelled, leaving 3 active orders—demonstrating why status filtering before `HAVING` matters.
- **County Leaders:** Top accounts span all 5 active counties rather than clustering in a single county (`Hassan Traders` in Mombasa, `Kamau Stores` in Nairobi, `Otieno Wholesale` in Kisumu, `Njoroge Supplies` in Nakuru, `Kiprono Stores` in Eldoret).

![Tier Revenue and Top County Customers](charts/tier_revenue_and_top_county_customers.png)

---

## 3. Pricing Note

A multi-table SQL CRM reporting setup (normalized schema with foreign keys, tier/repeat-buyer queries, regional ranking, and dormant-account alerts) is scoped at **KES 50,000 one-time setup** plus **KES 12,000/month** for ongoing query maintenance and monthly CRM reconciliation.
