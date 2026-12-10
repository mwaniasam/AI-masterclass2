# Scoping Your Data Project: inklessHQ Juja (`inkOS`) (Day 31)

Scopes the Week 7 end-to-end client analytics project around **inklessHQ Juja (`inkOS`)** — a real campus Print MIS and Digital Services platform (`orders`, `customers`, `reps` SQLite schema + `config.yaml` unit-cost rules) — priced at **KES 40,000** for the full delivery package (cleaning pipeline, analysis, 4-page report, 5-slide deck, Excel workbook, and live Streamlit Cloud dashboard).

## What Was Built

- [`client_project_brief.md`](client_project_brief.md) — Scoped client brief locking the two business questions, data sources, deliverables, 3 pre-project risks, 5-day milestone schedule, and `KES 40,000` payment terms.
- [`scope_validator.py`](scope_validator.py) — Extracts `inkOS` service pricing & true consumable costs into [`data/inkos_service_catalog.csv`](data/inkos_service_catalog.csv), asserts the duplex win-win margin invariant (`KES 57.80 > KES 56.80`), and saves [`charts/inkos_service_unit_economics.png`](charts/inkos_service_unit_economics.png).

## How to Run

From the repository root:

```bash
python3 week_7/day31_scoping_inkos_project/scope_validator.py
```

Or inside this folder:

```bash
python3 scope_validator.py
```

See [`notes.md`](notes.md) for the unit-economics breakdown.
