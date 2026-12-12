# Day 38 Notes: Pricing Data Work

## Alignment With `mwaaniasam.com/consulting/` (Reference Only)
- Local Kenyan SME analytics tiers (`KES 10,000 – KES 45,000`, `KES 12,000/mo` retainer) fit cleanly alongside Samuel Mwania's published USD/multi-currency consulting rate card (`Tier 01: $150–$400`, `Tier 02: $400–$1,000`, `Tier 03: $1,000–$3,000`, `Retainer: $300–$800/mo`, `129.5 KES/USD`).
- Applied the Week 7 retrospective finding (`30%` buffer) inside `calculate_consulting_quote()` so fixed-price scopes hold `KES 2,143 – KES 2,947/hr` effective floor locally (`$40/hr` international base).
- **Pricing Rule:** Negotiate scope (drop slides, drop Streamlit hosting, or phase across 2 months), never the rate; enforce `50%` up front / `50%` on delivery (`100%` up front under `$200` / `KES 25,000`).

*(Note: In [`charts/pricing_tiers_comparison.png`](charts/pricing_tiers_comparison.png), the third bar under `3. Dashboard & Retainer` represents a recurring monthly `KES 12K/mo` refresh fee rather than a higher one-time build.)*

![Day 38 Service Menu Pricing Comparison](charts/pricing_tiers_comparison.png)
