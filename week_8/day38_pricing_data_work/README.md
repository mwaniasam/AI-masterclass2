# Day 38: Pricing Data Work

Constructs a complete 3-offering by 3-tier (`9`-package) data analytics pricing menu anchored to Kenyan SME budgets (`KES 10K–45K`) and reconciled cleanly against live published rates on `https://www.mwaaniasam.com/consulting/` (used as reference only).

## Deliverables
- [`service_menu.md`](service_menu.md) — Three offerings (`Data Cleaning & Audit`, `Business Analysis & Report`, `Interactive Dashboard & Retainer`) x three tiers (`Basic`, `Standard`, `Premium`), no-hedging quote script, and four instant qualification answers
- [`pricing_calculator.py`](pricing_calculator.py) — Exports [`data/service_menu_3x3.csv`](data/service_menu_3x3.csv), implements `calculate_consulting_quote()` (`hours * rate * complexity * (1 + buffer)` with `129.5 KES/USD`), and renders [`charts/pricing_tiers_comparison.png`](charts/pricing_tiers_comparison.png)

## Run Command
From repository root:

```bash
python3 week_8/day38_pricing_data_work/pricing_calculator.py
```
