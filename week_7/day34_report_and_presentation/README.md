# Day 34: Report and Presentation (`inklessHQ Juja` / `inkOS`)

Packages Day 33's validated findings into a four-page client report, a five-slide management deck (PDF + PPTX), Q&A prep, formal invoice, data quality handoff PDF, and an interactive mobile-ready Streamlit dashboard.

## Deliverables
- [`generate_client_deliverables.py`](generate_client_deliverables.py) — Deterministic ReportLab + `python-pptx` builder for all printable client artifacts
- [`output/1_inkOS_Customer_Risk_Report.pdf`](output/1_inkOS_Customer_Risk_Report.pdf) — Exact 4-page executive report (`Page 1` Context/Exec Summary, `Page 2` Findings & Ranked Actions, `Page 3–4` Charts & Win-Back Top 8)
- [`output/2_inkOS_Findings_Deck.pdf`](output/2_inkOS_Findings_Deck.pdf) & [`output/2_inkOS_Findings_Deck.pptx`](output/2_inkOS_Findings_Deck.pptx) — 5-slide presentation deck (`Hook`, `KPIs`, `Main Chart`, `Supporting Charts`, `Actions`)
- [`output/4_inkOS_Data_Quality_Note.pdf`](output/4_inkOS_Data_Quality_Note.pdf) & [`output/invoice_001.pdf`](output/invoice_001.pdf) — Client audit handoff and `KES 40,000` invoice
- [`client_report.md`](client_report.md) & [`client_qa_prep.md`](client_qa_prep.md) — Markdown companion report, 5-question Q&A sheet, and peer-review fix log
- [`dashboard/app.py`](dashboard/app.py) — Interactive Streamlit dashboard (`Zone`, `Month`, `Rep`, `Service Category` filters, CSV export)

## Run Commands
Generate all Day 34 PDFs and PPTX deck from repository root:

```bash
python3 week_7/day34_report_and_presentation/generate_client_deliverables.py
```

Launch the interactive client dashboard locally:

```bash
streamlit run week_7/day34_report_and_presentation/dashboard/app.py
```
