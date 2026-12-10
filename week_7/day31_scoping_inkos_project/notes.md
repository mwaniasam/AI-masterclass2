# Phase II - Track B: Data Analyst - Week 7 - Day 31: Scoping Your Data Project

Course Day: Day 31 of 40  
Track: Track B (Data Analyst)  
Client Target: **inklessHQ Juja (`inkOS`)** — Campus Print MIS & Digital Services (`/home/mwaniasamuel/inkOS/`)  
Package Scope & Price: **KES 40,000** full analytics, live Streamlit dashboard, report, deck & Excel package  

---

## Scoping Decisions & Unit Economics Baseline

1. **Why inkOS:** Grounded directly in the `inkOS` SQLite schema (`orders`, `customers`, `reps`) and `config.yaml` unit economics (`paper KSh 1.10/sheet`, `mono toner KSh 0.96`, `colour ink KSh 2.50`, `electricity KSh 2.00/order`).
2. **Core Business Questions Locked Before Coding:**
   - Which service lines drive true net margin (`revenue - cost`) and where do `quoted` jobs drop off before `paid`?
   - Does repeat buyer retention meet the `40%` shop survival threshold (`core/db.py`), which `reps` bring high-margin paid orders vs. unpaid balances, and which customers are churning?
3. **Verified Unit Economics ([`scope_validator.py`](scope_validator.py)):**
   - Digital & tax services carry the highest margins (`KRA Nil Returns 95.0%`, `CV Design 93.8%`, `eCitizen Passport App 93.0%`), followed by finishing (`Spiral Binding 85.0%`, `A4 Lamination 82.5%`).
   - Verified `inkOS` duplex invariant: 20-page Mono Duplex (`-10%` price = `KES 90`) yields **`KES 57.80`** margin vs. **`KES 56.80`** single-sided (`KES 100`) because duplex halves paper sheet cost.
4. **Full Project Brief:** See [`client_project_brief.md`](client_project_brief.md) and [`charts/inkos_service_unit_economics.png`](charts/inkos_service_unit_economics.png).
