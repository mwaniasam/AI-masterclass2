# Client Data Project Brief: inklessHQ Juja (inkOS)

**Date:** December 10, 2026  
**Prepared For:** inklessHQ Juja Management (Print MIS & Digital Services Operations)  
**Scope Reference:** Week 7 Client Project (`Days 31–35`)  
**Package Price:** **KES 40,000** (Full Analytics, Dashboard, Report & Excel Package)

---

## 1. Project Overview

| Brief Field | Agreed Specification |
|:---|:---|
| **Client** | inklessHQ Juja (`inkOS` Print & Cyber MIS, JKUAT Corridor, Juja) |
| **Core Questions** | 1. Which services (`mono/colour printing`, `binding`, `CV packs`, `KRA/eCitizen`) drive true net profit (`revenue - cost`), and where are quotes leaking before `paid` status?<br>2. Are repeat buyers hitting the `40%` retention benchmark, which student `reps` generate profitable paid orders vs. unpaid balances, and which active customers are at churn risk? |
| **Data Sources** | `inkOS` SQLite schema (`orders`, `customers`, `reps`), `config.yaml` unit-cost rules, and anonymized operational order/WhatsApp/M-Pesa logs (`data/raw/` read-only) |
| **Deliverables** | 1. Repeatable Python cleaning pipeline + Data Quality Note<br>2. Margin, Rep ROI & Churn analysis + 3 executive charts (300 DPI)<br>3. 4-page HTML/PDF report + 5-slide client presentation<br>4. Formatted multi-sheet Excel workbook (KPIs, Rep Commissions, Unpaid Balances)<br>5. Live interactive Streamlit Cloud executive dashboard |
| **Timeline** | 5 days (daily milestones signed off below) |
| **Investment** | **KES 40,000 fixed** (KES 20,000 on brief sign-off; KES 20,000 on Day 5 delivery). Optional monthly refresh retainer: **KES 8,000/month** |

---

## 2. Pre-Project Risk Register & Mitigations

| Risk | Why It Threatens Delivery | Agreed Mitigation |
|:---|:---|:---|
| **Risk 1: Empty / Delayed Production DB** | Target `orders.db` currently has `0` live rows; waiting for live exports delays analysis by days. | Lock the exact `inkOS` SQLite schema (`orders`, `customers`, `reps`) + `config.yaml` cost model on Day 1 and run against anonymized operational logs in `data/raw/` until live exports arrive. |
| **Risk 2: Messy Operational Logs & Uncosted Items** | Manual WhatsApp/counter logs contain duplicate entries, `"KSh 450"` text prices, missing `course`/`rep_referral` fields, and `cancelled`/`unpaid` edge cases. | Budget Day 2 (`Day 32`) exclusively for deterministic Python cleaning, `is_cancelled` / `unpaid` flags, and `config.yaml` cost reconciliation with an audit log. |
| **Risk 3: Scope Creep ("Show Us Everything")** | Vague analytics requests stall delivery and create endless chart revisions. | Lock written sign-off on the two exact margin, funnel, rep-ROI, and churn questions above before writing visualization code. |

---

## 3. Five-Day Milestone Plan

| Day | Course Step | Deliverable & Sign-Off Criteria |
|:---|:---|:---|
| **Day 31 (Scope)** | Scope & Unit Economics Baseline | Project brief signed off; `config.yaml` unit margins validated (`scope_validator.py`). |
| **Day 32 (Acquire & Clean)** | Data Acquisition & Cleaning | Read-only `data/raw/` locked, repeatable `clean.py` + `cleaning_log.csv` + `data_quality_note.md` verified. |
| **Day 33 (Analyze)** | Analysis & Visualization | True margin by service, quote-to-paid funnel, `40%` repeat benchmark check, rep ROI, and 3 300 DPI charts complete. |
| **Day 34 (Build Package)** | Report, Deck, Excel & Streamlit | 4-page report, 5-slide deck, formatted Excel commission/margin workbook, and live Streamlit Cloud dashboard tested. |
| **Day 35 (Deliver)** | Client Handover & Retrospective | Final package verified end-to-end, client walkthrough guide ready, and repository tagged cleanly. |
