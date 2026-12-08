# Phase II - Track B: Data Analyst - Week 4 - Day 20: Project — Database Analysis

Course Day: Day 20 of 40  
Track: Track B (Data Analyst)  
Focus: End-to-End SQLite + pandas Analysis, Weighted Per-Kg Metrics, 300 DPI Multi-Panel Charting, and Executive Reporting  
Project: Kisumu Fish Market Association Q3 2026 Sponsor Report  

---

## Technical Implementation Notes

- **Database Design ([`data/schema_and_seed.sql`](data/schema_and_seed.sql)):** Stores 60 validated transactions (`CHECK (kg_sold > 0)`, `CHECK (price_per_kg > 0)`, `CHECK (buyer_type IN ('retail', 'wholesale'))`) with indexes on `vendor_name`, `buyer_type`, and `sale_date`.
- **SQL + pandas Split ([`fish_market_analysis.py`](fish_market_analysis.py)):** SQL performs server-side grouping (`SUM(kg_sold * price_per_kg)`, `COUNT(*)`, `strftime('%Y-%m', sale_date)`), while pandas computes revenue share percentages (`revenue_share_pct`) and month-over-month percentage changes (`pct_change() * 100`).
- **Weighted vs. Unweighted Averages (Simpson's Paradox Guard):** A simple `AVG(price_per_kg)` treats a 15 kg retail sale and a 120 kg wholesale batch equally. Computing `SUM(kg_sold * price_per_kg) / SUM(kg_sold)` yields the true revenue-per-kg realized (`KES 434.67/kg` retail vs. `KES 379.12/kg` wholesale), and breaking down by `fish_type` confirms retail pays more per kg across every species individually.
- **Full Report:** See [`README.md`](README.md) for the sponsor-ready executive report, data tables, and pricing comparison.
