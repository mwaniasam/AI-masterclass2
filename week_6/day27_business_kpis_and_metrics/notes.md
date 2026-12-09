# Phase II - Track B: Data Analyst - Week 6 - Day 27: Business KPIs and Metrics

Course Day: Day 27 of 40  
Track: Track B (Data Analyst)  
Focus: Calculating Monthly Revenue, Revenue Growth Rate, Customer Churn Rate, and Average Order Value (AOV) with period comparisons, green/red directional styling (`Styler.map`), and plain-language executive commentary  

---

## Metric Definitions & Polarity Rules

1. **Monthly Revenue (`KES 791,780` in Nov vs `KES 673,890` in Oct, `+17.5%` MoM):** Sum of order values per month; positive change is `Improved` (green). Driven primarily by the **Nakuru** outlet (`+KES 100,770` MoM).
2. **Revenue Growth Rate (`17.5%` in Nov vs `20.8%` in Oct, `-3.3 pp`):** Month-over-month percentage growth (`pct_change() * 100`). Although total revenue climbed, growth pace cooled by `3.3` percentage points vs. October (`Declined`, red).
3. **Customer Churn Rate (`10.9%` in Nov vs `7.3%` in Oct, `+3.7 pp`):** Share of month $t-1$ active buyers who placed zero orders in month $t$. Because higher churn means losing more buyers, `+3.7 pp` carries **inverse polarity** (`Declined`, red).
4. **Average Order Value (`KES 3,599` in Nov vs `KES 3,456` in Oct, `+KES 143` / `+4.1%`):** Mean order spend (`revenue / order_count`); higher spend per basket is `Improved` (green).

---

## Engineering Notes

- Replaced deprecated `pandas.DataFrame.style.applymap` with `Styler.map()` in [`kpi_summary.py`](kpi_summary.py) for clean pandas 2.3+ compatibility without deprecation warnings.
- Artifacts: [`data/retail_outlet_orders.csv`](data/retail_outlet_orders.csv), [`data/kpi_summary_table.csv`](data/kpi_summary_table.csv), [`kpi_executive_summary.html`](kpi_executive_summary.html), and [`charts/kpi_scorecard_dashboard.png`](charts/kpi_scorecard_dashboard.png).
