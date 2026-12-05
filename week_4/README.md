# Week 4: SQL for Data

SQLite and Python database reporting projects from Week 4 (Track B: Data Analyst). Each day lives in its own self-contained folder with SQL schema/seed scripts, SQLite databases, 300 DPI charts, executable Python scripts, and notes.

---

## Folder Structure

```text
week_4/
|-- README.md
|-- day16_sql_basics/
|   |-- data/
|   |   |-- distributor_orders.db
|   |   \-- schema_and_seed.sql
|   |-- charts/
|   |   \-- county_revenue_summary.png
|   |-- wholesale_orders_analysis.py
|   \-- notes.md
\-- day17_joins_and_subqueries/
    |-- data/
    |   |-- distributor_crm.db
    |   \-- schema_and_seed.sql
    |-- charts/
    |   \-- tier_revenue_and_top_county_customers.png
    |-- customer_revenue_joins.py
    \-- notes.md
```

---

## Day 16: SQL Basics (Nairobi Wholesale Distributor Orders)

Replaces a 45-minute Monday morning Excel workflow with 5 parameterized SQL queries against a 24-row SQLite `orders` database (`distributor_orders.db`):

- **Mombasa County Orders**: 4 orders totaling KES 333,150.
- **Top County Revenue (Active Orders)**: Nairobi leads at KES 388,750 (6 orders), followed by Kisumu at KES 340,350 (4 active orders) and Mombasa at KES 333,150 (4 orders).
- **High-Value Pending Orders (> KES 50,000)**: 6 pending orders led by Ochieng Supplies (KES 117,600) and Njoroge Supplies (KES 85,500).
- **Top 3 SKUs by Units Sold**: `Maize Flour 2kg Bale (12pk)` (255 bales), `Cooking Oil 5L Jerrycan` (180 jerrycans), and `Sugar 2kg Bale (10pk)` (128 bales).

```bash
python3 week_4/day16_sql_basics/wholesale_orders_analysis.py
```

---

## Day 17: Joins and Subqueries (Customer Tiers & County Leaders)

Normalizes distributor tracking into `customers` and `orders` tables with foreign-key enforcement (`PRAGMA foreign_keys = ON`) to answer multi-table sales questions:

- **Tier Revenue Breakdown**: Gold accounts generate KES 1,486,200 (17 orders) vs Silver (KES 815,800) and Bronze (KES 195,450).
- **Repeat Accounts (>3 active orders)**: 4 gold accounts qualify (`Hassan Traders` KES 409,750; `Kamau Stores` KES 394,250; `Otieno Wholesale` KES 379,700; `Njoroge Supplies` KES 302,500).
- **County Leaders**: Window ranking (`DENSE_RANK() OVER (PARTITION BY county ...)`) confirms top accounts are distributed across all 5 active counties rather than concentrated in one hub.
- **Dormant Account Alert (`LEFT JOIN ... IS NULL`)**: Surfaces `Baraka Distributors` (Nairobi, `gold`) with zero orders.

```bash
python3 week_4/day17_joins_and_subqueries/customer_revenue_joins.py
```

---

## Setup

Install dependencies from the repository root:

```bash
pip install -r requirements.txt
```
