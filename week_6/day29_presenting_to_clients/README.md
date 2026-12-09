# Presenting to Clients (Day 29)

Builds a 5-slide executive presentation (`10`-minute structure, "So What" action first) and a backup Q&A sheet from `1,024` Q3 orders (`KES 24,598,815`) across `Nakuru`, `Nairobi`, and `Kisumu`.

## What Was Built

- [`build_presentation.py`](build_presentation.py):
  - Generates [`data/q3_outlet_sales.csv`](data/q3_outlet_sales.csv) (`Jul–Sep 2026`, `1,024` orders across 4 SKUs).
  - Saves 3 presentation-ready 300 DPI charts: [`slide3_outlet_trajectory.png`](charts/slide3_outlet_trajectory.png), [`slide4_kisumu_root_cause.png`](charts/slide4_kisumu_root_cause.png), and [`slide4_product_contribution.png`](charts/slide4_product_contribution.png).
  - Embeds all charts into the self-contained 5-slide HTML deck [`client_presentation_deck.html`](client_presentation_deck.html).
  - Generates [`qa_prep_sheet.md`](qa_prep_sheet.md) with prepared answers and a `Product x Outlet` pivot table for the 5 core client questions.

## How to Run

From the repository root:

```bash
python3 week_6/day29_presenting_to_clients/build_presentation.py
```

Or inside this folder:

```bash
python3 build_presentation.py
```

Open [`client_presentation_deck.html`](client_presentation_deck.html) in any browser (print-to-PDF ready) and review [`qa_prep_sheet.md`](qa_prep_sheet.md) before presenting.
