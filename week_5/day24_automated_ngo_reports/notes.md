# Phase II - Track B: Data Analyst - Week 5 - Day 24: Automated Reports

Course Day: Day 24 of 40  
Track: Track B (Data Analyst)  
Focus: Automated Python Reporting, Base64 Self-Contained HTML Embedding, Dated Filenames, and `schedule` Automation  
Project: Nairobi NGO Weekly Monday 07:00 HTML Report  

---

## 1. Installation & Usage

Install dependencies from the repository root:

```bash
pip install -r requirements.txt
```

Generate a dated self-contained HTML report immediately (`reports/report_YYYY-MM-DD.html`):

```bash
python3 week_5/day24_automated_ngo_reports/generate_weekly_report.py
```

Generate a report for an explicit date (used to verify multiple independent dated builds):

```bash
python3 week_5/day24_automated_ngo_reports/generate_weekly_report.py --date 2026-12-07
```

Run the recurring Monday 07:00 scheduler (`schedule.every().monday.at("07:00")`):

```bash
python3 week_5/day24_automated_ngo_reports/generate_weekly_report.py --schedule
```

---

## 2. Output & Browser Verification

- **Self-Contained Output:** Each run refreshes the 3 PNG charts in `charts/`, encodes all three images as base64 `data:image/png;base64,...` URIs, and writes `reports/report_YYYY-MM-DD.html` with the report date in the page title, generation timestamp, 3 KPI summary cards, a one-paragraph executive summary, and print-ready CSS (`@media print`).
- **Dual-Run Test:** Tested across two dates (`2026-12-07` and `2026-12-08`), producing two independent files ([`reports/report_2026-12-07.html`](reports/report_2026-12-07.html) and [`reports/report_2026-12-08.html`](reports/report_2026-12-08.html)) and verified in headless Chrome that all 3 embedded charts load cleanly with no external image files.

---

## 3. Pricing Note (Monthly Retainer)

- **Automated Weekly Reporting Retainer:** **KES 15,000 / month** (on top of a KES 35,000 one-time script + scheduler setup). Includes monitoring weekly cron/scheduler logs, updating CSV ingestion rules if clinic forms change, and delivering email/WhatsApp-ready HTML summaries every Monday at 07:00.
