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
|-- day17_joins_and_subqueries/
|   |-- data/
|   |   |-- distributor_crm.db
|   |   \-- schema_and_seed.sql
|   |-- charts/
|   |   \-- tier_revenue_and_top_county_customers.png
|   |-- customer_revenue_joins.py
|   \-- notes.md
|-- day18_connecting_python_to_database/
|   |-- data/
|   |   |-- distributor_sales.db
|   |   \-- schema_and_seed.sql
|   |-- charts/
|   |   \-- october_county_product_revenue.png
|   |-- county_report_automation.py
|   \-- notes.md
|-- day19_writing_analytical_queries/
|   |-- data/
|   |   |-- distributor_analytics.db
|   |   \-- schema_and_seed.sql
|   |-- charts/
|   |   \-- cfo_analytical_trends.png
|   |-- analytical_queries.py
|   \-- notes.md
\-- day20_kisumu_fish_market/
    |-- data/
    |   |-- kisumu_fish_market.db
    |   \-- schema_and_seed.sql
    |-- charts/
    |   \-- kisumu_fish_market_summary.png
    |-- fish_market_analysis.py
    |-- notes.md
    \-- README.md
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

## Day 18: Connecting Python to a Database (Automated County Reports)

Automates weekly SQL reporting via `get_county_report(county, start_date, end_date)` using `?` parameterized queries, empty-state handling, and `DataFrame.to_sql("orders_enriched")`:

```python
get_county_report("Nairobi", "2026-10-01", "2026-10-31")
```

```text
                    product  total_orders  total_quantity  total_revenue_kes
              Rice 25kg Bag             1              40           128000.0
Maize Flour 2kg Bale (12pk)             1              50            84000.0
 Bar Soap 1kg Carton (25pc)             1              18            61200.0
Wheat Flour 2kg Bale (12pk)             1              25            48000.0
```

- **October Active Totals**: Nairobi KES 321,200 (4 orders), Mombasa KES 270,700 (4 orders), Kisumu KES 229,200 (3 orders), Nakuru KES 164,550 (3 orders), Turkana (0 orders, handled cleanly).

```bash
python3 week_4/day18_connecting_python_to_database/county_report_automation.py
```

---

## Day 19: Writing Analytical Queries (CFO Board Report)

Answers three board-level trend questions across 4 months (`Jul-Oct 2026`) using conditional aggregation, `LAG()` window streaks, cumulative `SUM() OVER`, and `EXPLAIN QUERY PLAN` index checks:

- **County Fulfillment Mix**: Kisumu and Mombasa lead fulfillment at 71.4% completed orders (14.3% pending, 14.3% cancelled across 7 orders each), whereas Nairobi (66.7% completed, 22.2% pending, 11.1% cancelled), Nakuru (66.7% completed, 16.7% pending, 16.7% cancelled), and Eldoret (66.7% completed, 33.3% pending) carry higher unfinished order exposure.
- **Consecutive MoM Growth (`LAG`)**: Three gold-tier accounts (`Hassan Traders`, `Kamau Stores`, and `Otieno Wholesale`) expanded order values for two or more consecutive months—led by `Hassan Traders` growing continuously from KES 64,000 in July to KES 144,000 in October—confirming reliable organic up-sell momentum among core regional buyers.
- **Cumulative Revenue Running Total**: Active cumulative revenue expanded steadily from KES 50,400 on July 6 to KES 1,883,300 by October 25, adding KES 651,950 in October alone as key wholesale accounts scaled reorder sizes.
- **Query Plan Optimization**: Adding `idx_customers_county` converts `SCAN customers` into `SEARCH customers USING INDEX idx_customers_county (county=?)`.

```bash
python3 week_4/day19_writing_analytical_queries/analytical_queries.py
```

---

## Day 20: Project — Kisumu Fish Market Association (Q3 2026)

Combines 60 digital sales records (`3,192.0 kg`, `KES 1,243,025.00`) across 8 market vendors in a county sponsor report (`week4-v1.0`). Full report, summary tables, pricing comparison, and 3-panel chart are in [`day20_kisumu_fish_market/README.md`](day20_kisumu_fish_market/README.md).

- **Top 3 Vendors**: `Achieng Fish Depot` (KES 316,115.00, 25.4%), `Odhiambo Catch Traders` (KES 218,720.00, 17.6%), and `Anyango Fresh Fisheries` (KES 188,835.00, 15.2%) account for **58.2%** of revenue.
- **Retail vs. Wholesale Profitability**: Retail earns **KES 434.67/kg** weighted average (simple mean KES 442.00/kg) vs. **KES 379.12/kg** for wholesale (+14.7% per-kg margin premium across every species).
- **Q3 Revenue Trajectory**: Monthly revenue grew **+92.8%** from July (KES 284,225.00) to August (KES 410,860.00, +44.6%) and September (KES 547,940.00, +33.4%).

```bash
python3 week_4/day20_kisumu_fish_market/fish_market_analysis.py
```

---

## Setup

Install dependencies from the repository root:

```bash
pip install -r requirements.txt
```
