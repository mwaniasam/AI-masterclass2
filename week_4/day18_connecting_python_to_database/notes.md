# Phase II - Track B: Data Analyst - Week 4 - Day 18: Connecting Python to a Database

Course Day: Day 18 of 40  
Track: Track B (Data Analyst)  
Focus: `sqlite3` + `pandas.read_sql_query`, Parameterized Queries (`?`), Empty-State Handling, and `DataFrame.to_sql`  
Project: Automated County & Date-Range Monday Report  

---

## 1. Core Concepts

- **SQLite + pandas Integration**: `pd.read_sql_query(query, conn, params=...)` executes parameterized SQL inside SQLite and loads the result straight into a pandas DataFrame.
- **SQL Injection Defense (`?` Placeholders)**: User-supplied inputs (`county`, `start_date`, `end_date`) are passed as a tuple via `params=(county.strip(), start_date, end_date)` rather than f-strings, preventing SQL injection and special-character breakages.
- **Graceful Empty-Result Handling**: When a county or date range has zero matching rows (`Turkana`, `2026-10-01` to `2026-10-31`), `get_county_report()` returns an empty DataFrame with canonical column names (`product`, `total_orders`, `total_quantity`, `total_revenue_kes`) and prints a clear status message instead of failing.
- **Round-Trip Persistence (`DataFrame.to_sql`)**: Enriches all 27 orders with a `revenue_tier` classification (`high`, `mid`, `standard`) and writes the processed table back to `orders_enriched` in `distributor_sales.db`.

---

## 2. Example Call & Verified Output

Example call inside [`county_report_automation.py`](county_report_automation.py):

```python
df = get_county_report("Nairobi", "2026-10-01", "2026-10-31")
```

Output (excluding 1 cancelled order `#3016` on `2026-10-28`):

```text
--- County Report: Nairobi (2026-10-01 to 2026-10-31) ---
                    product  total_orders  total_quantity  total_revenue_kes
              Rice 25kg Bag             1              40           128000.0
Maize Flour 2kg Bale (12pk)             1              50            84000.0
 Bar Soap 1kg Carton (25pc)             1              18            61200.0
Wheat Flour 2kg Bale (12pk)             1              25            48000.0
Total -> Orders: 4 | Units: 133 | Revenue: KES 321,200.00
```

Additional verified test windows:
- **Mombasa (`2026-10-01` to `2026-10-31`)**: 4 active orders, 120 units, **KES 270,700.00**.
- **Kisumu (`2026-09-01` to `2026-11-30`)**: 6 active orders, 237 units, **KES 437,250.00** (October only: 3 active orders, **KES 229,200.00**).
- **Nakuru (`2026-10-01` to `2026-10-31`)**: 3 active orders, 100 units, **KES 164,550.00**.
- **Turkana (`2026-10-01` to `2026-10-31`)**: Handled cleanly (`No active orders found for 'Turkana' between 2026-10-01 and 2026-10-31.`).

![October Active Revenue by County](charts/october_county_product_revenue.png)

---

## 3. Pricing & Automation ROI Note

Manual Monday reporting in a database viewer or Excel takes ~45 minutes per week (~39 hours/year) and risks copy-paste or forgotten-filter errors (such as accidentally summing cancelled orders). Automating this parameterized script reduces report generation to under 1 second and pays back a **KES 40,000 one-time automation build** (plus optional **KES 8,000/month** maintenance) within the first quarter through reclaimed operations hours and zero reporting mistakes.
