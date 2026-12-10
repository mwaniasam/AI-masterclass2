# Week 7: Client Project — inklessHQ Juja (`inkOS`)

End-to-end client analytics engagement (`Days 31–35`, **KES 40,000 full package**) built on the **inklessHQ Juja (`inkOS`)** Print MIS & Digital Services domain (`orders`, `customers`, `reps` SQLite schema and `config.yaml` unit-cost structure).

---

## Folder Structure

```text
week_7/
|-- README.md
\-- day31_scoping_inkos_project/
    |-- data/
    |   \-- inkos_service_catalog.csv
    |-- charts/
    |   \-- inkos_service_unit_economics.png
    |-- client_project_brief.md
    |-- scope_validator.py
    |-- notes.md
    \-- README.md
```

---

## Day 31: Scoping Your Data Project

Defines the [`client_project_brief.md`](day31_scoping_inkos_project/client_project_brief.md) (`KES 40,000` full package: cleaning pipeline, deep-dive analysis, 4-page report, 5-slide presentation, formatted Excel workbook, and live Streamlit dashboard), logs three delivery risks (`0`-row production DB fallback, messy WhatsApp/counter logs, scope creep), and validates `inkOS` unit economics (`KRA Nil Returns 95.0%` margin vs `Mono Print 54.8%`; duplex win-win check `KES 57.80 > KES 56.80`).

```bash
python3 week_7/day31_scoping_inkos_project/scope_validator.py
```

---

## Setup

From the repository root:

```bash
python3 -m pip install -r requirements.txt
```
