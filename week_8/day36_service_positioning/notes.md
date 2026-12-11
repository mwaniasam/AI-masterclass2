# Day 36 Notes: Service Positioning

## Key Positioning Decisions
- **Scope Boundary:** Commit exclusively to audited cleaning pipelines, MoM revenue & churn diagnostics, automated `openpyxl` reporting, SQL query pipelines, and mobile-ready Streamlit dashboards — explicitly excluding unvalidated ML prediction or real-time streaming scopes until backed by production SLA tooling.
- **Target Market Anchor:** Three high-urgency Kenyan verticals (`Wholesale & Distribution`, `Retail & SME Service Hubs`, `NGOs, SACCOs & Schools`) operating on Excel/CSV/SQLite/M-Pesa exports in the `KES 15K–50K` 5-day project tier.
- **Proof Discipline:** Every claim in [`service_positioning.md`](service_positioning.md) maps directly to verified repo assets checked on disk by [`positioning_validator.py`](positioning_validator.py).

![Target Verticals Positioning Matrix](charts/target_market_positioning_matrix.png)
