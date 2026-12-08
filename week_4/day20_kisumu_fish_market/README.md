# Kisumu Fish Market Association: Q3 2026 Digital Sales Analysis

Database analysis of the Kisumu Fish Market Association's first three months of digital sales records (July to September 2026, 60 transactions totaling 3,192.0 kg and KES 1,243,025.00 across 8 vendors), prepared for county government sponsor review.

---

## Executive Report for County Government Sponsor

Across the first 90 days of digital record-keeping (`60` transactions, `3,192.0 kg`, **KES 1,243,025.00**), the Kisumu Fish Market Association demonstrated strong commercial concentration and steady quarter-over-quarter growth.

1. **Top Three Revenue Vendors:** Market turnover is anchored by three high-volume traders who together generate **58.2%** (KES 723,670.00) of total association sales: **Achieng Fish Depot** leads at **KES 316,115.00** (25.4% share, 707.0 kg), followed by **Odhiambo Catch Traders** at **KES 218,720.00** (17.6% share, 537.0 kg) and **Anyango Fresh Fisheries** at **KES 188,835.00** (15.2% share, 455.0 kg).
2. **Retail vs. Wholesale Profitability per kg:** **Retail sales are significantly more profitable per kilogram**, earning a volume-weighted average of **KES 434.67/kg** (simple mean KES 442.00/kg) versus **KES 379.12/kg** for wholesale (simple mean KES 373.43/kg)—a **+14.7% per-kg margin premium** (KES +55.55/kg) that holds across all four fish species (`Nile Perch`: KES 537.50 vs. 435.29/kg; `Tilapia`: KES 471.07 vs. 374.44/kg; `Catfish`: KES 373.33 vs. 286.00/kg; `Omena`: KES 296.25 vs. 217.50/kg). Wholesale still provides the bulk of total market cash flow (79.3% of revenue and 2,600.0 kg), making it essential for inventory turnover.
3. **Revenue Trajectory:** Total monthly revenue is **trending strongly upward**, climbing **+92.8%** across the quarter from **KES 284,225.00** in July (789.0 kg) to **KES 410,860.00** in August (+44.6% MoM, 1,050.0 kg) and **KES 547,940.00** in September (+33.4% MoM, 1,353.0 kg).

**Recommendation:** County sponsor funding should co-invest in a **shared cold-chain retail display counter and digital weighing station** at the main market frontage so mid-tier vendors can shift 15–20% of their `Nile Perch` and `Tilapia` volume from bulk wholesale into higher-margin retail packs without spoilage loss—capturing an extra ~KES 75–100/kg on preserved stock.

---

## Summary Tables

### Top Vendors (Q3 2026)

| Rank | Vendor | Transactions | Total Volume (kg) | Total Revenue (KES) | Share (%) | Weighted Price (KES/kg) |
|:---:|:---|---:|---:|---:|---:|---:|
| 1 | **Achieng Fish Depot** | 9 | 707.0 | **316,115.00** | 25.4% | 447.12 |
| 2 | **Odhiambo Catch Traders** | 8 | 537.0 | **218,720.00** | 17.6% | 407.30 |
| 3 | **Anyango Fresh Fisheries** | 9 | 455.0 | **188,835.00** | 15.2% | 415.02 |
| 4 | Dunga Beach Co-op | 8 | 413.0 | 141,785.00 | 11.4% | 343.31 |
| 5 | Nyabera Tilapia Hub | 7 | 298.0 | 114,945.00 | 9.2% | 385.72 |
| 6 | Ouma Lakefront Supplies | 6 | 357.0 | 108,750.00 | 8.7% | 304.62 |
| 7 | Kibuye Nile Traders | 7 | 178.0 | 78,780.00 | 6.3% | 442.58 |
| 8 | Winam Bay Fishmongers | 6 | 247.0 | 75,095.00 | 6.0% | 304.03 |

### Monthly Revenue Progression

| Month | Transactions | Total Volume (kg) | Total Revenue (KES) | Weighted Price (KES/kg) | MoM Growth |
|:---|---:|---:|---:|---:|---:|
| 2026-07 | 18 | 789.0 | 284,225.00 | 360.23 | -- |
| 2026-08 | 20 | 1,050.0 | 410,860.00 | 391.30 | +44.6% |
| 2026-09 | 22 | 1,353.0 | 547,940.00 | 404.98 | +33.4% |

---

## Visualization

![Kisumu Fish Market Q3 2026 Summary](charts/kisumu_fish_market_summary.png)

---

## Pricing Note (Consulting Firm vs. Solo Analyst Delivery)

- **Traditional Consulting Firm:** A regional consulting practice typically quotes **KES 180,000 – KES 250,000** for a county-sponsor database diagnostic, schema cleanup, analytical modeling, visual charts, and formatted executive briefing (with 2–3 week turnaround and partner overhead).
- **My Fixed-Price Delivery:** **KES 65,000 one-time** (50% deposit on kickoff, 50% on sponsor-ready report handover within 4 working days), with an optional **KES 12,000/month** retainer for ongoing monthly SQLite ingestion, vendor scorecards, and quarterly county reporting.

---

## How to Run

```bash
python3 week_4/day20_kisumu_fish_market/fish_market_analysis.py
```
