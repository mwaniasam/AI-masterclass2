# Phase II - Track B: Data Analyst - Week 4 - Day 16: SQL Basics

Course Day: Day 16 of 40  
Track: Track B (Data Analyst)  
Focus: `SELECT`, `WHERE`, `GROUP BY`, Aggregates, `ORDER BY`, `LIMIT`, and `pandas.read_sql_query`  
Project: Nairobi Wholesale Distributor Monday Morning SQL Report  

---

## 1. Core Concepts

- **SQL Clause Evaluation Order**: Even though we write `SELECT ... FROM ... WHERE ... GROUP BY ... ORDER BY ... LIMIT`, the database evaluates `FROM` -> `WHERE` -> `GROUP BY` -> aggregates/`SELECT` -> `ORDER BY` -> `LIMIT`.
- **Derived Metrics in SQL**: Rather than storing a redundant `total_value` column that can go stale if `quantity` or `unit_price` is edited, compute `(quantity * unit_price) AS total_value` inside the query.
- **Cancelled Order Handling**: Revenue and unit-volume aggregations filter `WHERE status != 'cancelled'` so cancelled transactions do not inflate county or product totals.
- **Parameterized Queries**: Values such as `'Mombasa'`, `'pending'`, `50000`, and `LIMIT ?` are bound via `?` placeholders in `pd.read_sql_query(..., params=...)` rather than string formatting.

---

## 2. Database & Query Summary

Schema and seed data live in [`data/schema_and_seed.sql`](data/schema_and_seed.sql) and populate `data/distributor_orders.db` with 24 wholesale orders across 6 counties (`Nairobi`, `Mombasa`, `Kisumu`, `Nakuru`, `Eldoret`, `Machakos`) and 6 staple product SKUs.

The reporting script [`wholesale_orders_analysis.py`](wholesale_orders_analysis.py) answers all five weekly manager questions:

1. **Mombasa County Orders**: 4 orders totaling KES 333,150 across 4 coastal accounts (2 delivered, 2 pending).
2. **Top 10 Orders by Total Value**: Led by Hassan Traders in Mombasa (`Rice 25kg Bag`, KES 144,000) and Ochieng Supplies in Kisumu (`Maize Flour 2kg Bale`, KES 117,600).
3. **Total Revenue per County (Active Orders)**: Nairobi leads at KES 388,750 (6 orders), followed by Kisumu at KES 340,350 (4 active orders; 1 cancelled order excluded) and Mombasa at KES 333,150 (4 orders).
4. **Pending Orders Over KES 50,000**: 6 high-value pending orders led by Ochieng Supplies (KES 117,600) and Njoroge Supplies (KES 85,500) that require dispatch/payment follow-up.
5. **Top 3 Best-Selling Products by Quantity**: `Maize Flour 2kg Bale (12pk)` leads in volume (255 bales), followed by `Cooking Oil 5L Jerrycan` (180 jerrycans) and `Sugar 2kg Bale (10pk)` (128 bales).

![Active Revenue by County](charts/county_revenue_summary.png)

---

## 3. Pricing Note (Commercial Scoping)

Separating one-time implementation from recurring support protects engineering time and gives the distributor predictable operating costs:

- **One-Time Setup Fee (KES 35,000)**: Schema design, CSV/Excel-to-SQLite migration pipeline, validation constraints (`CHECK` rules), the 5 parameterized weekly SQL reports, and a 1-hour staff handover session.
- **Monthly Support Retainer (KES 8,000 / month)**: Weekly data ingestion check, database backup verification, minor filter/threshold adjustments, and up to 2 ad-hoc query additions per month.
