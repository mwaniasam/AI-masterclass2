# AI Masterclass — Phase II (Track B: Data Analyst)

Projects, scripts, datasets, and written exercises from Phase II of the AI Masterclass (Data Analyst track, `Days 1–40` complete). Each week is organized into self-contained folders (`week_1/` through `week_8/`), a single `requirements.txt`, and relative paths inside every script so any analysis can be reproduced directly from the repository root.

---

## Quick Start

1. Clone the repository and create a virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. For Week 1 scripts that need API keys (`day2_weather.py`, `day2_exercise.py`, `day3_travel_info.py`), copy the template and fill in your credentials:
   ```bash
   cp .env.example .env
   ```
3. Run any script directly from the repository root (every script resolves its own `data/` and `charts/` paths automatically).

---

## Repository Structure

```text
AI-masterclass2/
|-- .env.example                                     # Template for Week 1 API keys
|-- .gitignore                                       # Ignores .env, caches, venvs, and local scratch files
|-- .streamlit/config.toml                           # Light emerald fintech theme for Streamlit apps
|-- requirements.txt                                 # Python dependencies for all scripts
|-- README.md                                        # Repository guide
|
|-- week_1/                                          # APIs, CLI tools, and browser fetch
|   |-- exercises/
|   |   |-- day1_api_basics.py                       # Basic GET requests and JSON parsing
|   |   |-- day1_exercise.py                         # Open-Meteo current weather lookup
|   |   |-- day2_weather.py                          # Authenticated OpenWeatherMap script
|   |   |-- day2_exercise.py                         # Currency exchange CLI (.env + HTTP error checks)
|   |   |-- day3_travel_info.py                      # Chained weather + country info with JSON cache
|   |   |-- day3_exercise.py                         # Chained Open Library book and author lookup
|   |   |-- day4_fetch.html                          # Browser fetch() and async/await demo
|   |   \-- day4_exercise.html                       # Live weather explorer web app (Open-Meteo)
|   \-- project_raingaugeke/                         # RainGaugeKE rain onset web app
|       |-- index.html
|       |-- README.md
|       \-- screenshots/
|
|-- week_2/                                          # Client communication and delivery
|   |-- docs/
|   |   |-- day1_brief_analysis.md                   # Breaking down a freelance client brief
|   |   |-- day2_proposal.md                         # Fixed-price MVP proposal
|   |   |-- day3_delivery.md                         # Project handover notes
|   |   |-- day4_project_agreement.md                # Scope and payment agreement
|   |   \-- day5_client_cycle.md                     # End-to-end client delivery notes
|   |-- exchange_rate_tracker.py                     # Live USD/KES rate tracker (stdlib only)
|   \-- dairy_calculator/                            # Kiambu Dairy Co-op payout CLI (tagged v1.0)
|       |-- dairy_calculator.py
|       |-- price.txt
|       \-- README.md
|
|-- week_3/                                          # Advanced data analysis (pandas, stats, charts)
|   |-- README.md                                    # Week 3 overview and findings
|   |-- day11_nakuru_dairy/
|   |   |-- data/                                    # daily_collection.csv, farmer_details.csv, summary CSV
|   |   |-- dairy_zone_analysis.py
|   |   \-- notes.md
|   |-- day12_nairobi_supermarket/
|   |   |-- data/                                    # nairobi_supermarket_transactions.csv
|   |   |-- charts/                                  # supermarket_traffic_trend.png
|   |   |-- supermarket_traffic_analysis.py
|   |   \-- notes.md
|   |-- day13_mombasa_mfi_loans/
|   |   |-- data/                                    # mombasa_mfi_loans.csv
|   |   |-- charts/                                  # loan_amount_distribution.png
|   |   |-- loan_statistical_analysis.py
|   |   \-- notes.md
|   |-- day14_kisumu_schools/
|   |   |-- data/                                    # kisumu_school_attendance.csv, infrastructure CSV
|   |   |-- charts/                                  # school_attendance_vs_classrooms.png
|   |   |-- school_infrastructure_attendance_analysis.py
|   |   \-- notes.md
|   \-- day15_nairobi_produce_market/                # Tagged week3-v1.0
|       |-- data/                                    # produce_daily_prices.csv, vegetable_metadata.csv
|       |-- charts/                                  # Trends, volatility, and monthly heatmap charts
|       |-- produce_market_analysis.py
|       |-- notes.md
|       \-- README.md
|
|-- week_4/                                          # SQL for data (SQLite, joins, subqueries, analytics)
|   |-- README.md                                    # Week 4 overview and findings
|   |-- day16_sql_basics/
|   |   |-- data/                                    # distributor_orders.db, schema_and_seed.sql
|   |   |-- charts/                                  # county_revenue_summary.png
|   |   |-- wholesale_orders_analysis.py
|   |   \-- notes.md
|   |-- day17_joins_and_subqueries/
|   |   |-- data/                                    # distributor_crm.db, schema_and_seed.sql
|   |   |-- charts/                                  # tier_revenue_and_top_county_customers.png
|   |   |-- customer_revenue_joins.py
|   |   \-- notes.md
|   |-- day18_connecting_python_to_database/
|   |   |-- data/                                    # distributor_sales.db, schema_and_seed.sql
|   |   |-- charts/                                  # october_county_product_revenue.png
|   |   |-- county_report_automation.py
|   |   \-- notes.md
|   |-- day19_writing_analytical_queries/
|   |   |-- data/                                    # distributor_analytics.db, schema_and_seed.sql
|   |   |-- charts/                                  # cfo_analytical_trends.png
|   |   |-- analytical_queries.py
|   |   \-- notes.md
|   \-- day20_kisumu_fish_market/                # Tagged week4-v1.0
|       |-- data/                                    # kisumu_fish_market.db, schema_and_seed.sql
|       |-- charts/                                  # kisumu_fish_market_summary.png
|       |-- fish_market_analysis.py
|       |-- notes.md
|       \-- README.md
|
\-- week_5/                                          # Dashboards and reporting (Streamlit, storytelling, HTML reports)
    |-- README.md                                    # Week 5 overview and run commands
    |-- day21_nakuru_attendance_dashboard/
    |   |-- data/                                    # nakuru_daily_attendance.csv
    |   |-- app.py
    |   \-- notes.md
    |-- day22_teacher_attendance_portal/
    |   |-- data/                                    # term3_all_classes.csv + 2 teacher sample CSVs
    |   |-- app.py
    |   \-- notes.md
    |-- day23_ngo_nutrition_storytelling/
    |   |-- data/                                    # ngo_nutrition_outcomes.csv
    |   |-- charts/                                  # 3 plain-language donor charts
    |   |-- nutrition_storytelling.py
    |   \-- notes.md
    |-- day24_automated_ngo_reports/
    |   |-- data/                                    # ngo_nutrition_outcomes.csv
    |   |-- charts/                                  # 3 embedded PNG charts
    |   |-- reports/                                 # Self-contained dated HTML reports
    |   |-- generate_weekly_report.py
    |   \-- notes.md
    \-- day25_mpesa_business_tracker/                # Tagged week5-v1.5
        |-- .streamlit/                              # Light Editorial Fintech theme config
        |-- data/                                    # mpesa_business_statement.csv
        |-- analytics.py
        |-- app.py
        |-- data_engine.py
        |-- notes.md
        |-- README.md
        |-- requirements.txt
        \-- styles.py
|-- week_6/
|   |-- README.md
|   |-- day26_messy_business_data/
|   |   |-- data/                                    # messy_orders_cp1252.csv, cleaned_orders.csv, cleaning_audit_report.csv
|   |   |-- charts/                                  # cleaning_impact_summary.png
|   |   |-- cleaning_pipeline.py
|   |   |-- notes.md
|   |   \-- README.md
|   |-- day27_business_kpis_and_metrics/
|   |   |-- data/                                    # retail_outlet_orders.csv, kpi_summary_table.csv
|   |   |-- charts/                                  # kpi_scorecard_dashboard.png
|   |   |-- kpi_summary.py
|   |   |-- kpi_executive_summary.html
|   |   |-- notes.md
|   |   \-- README.md
|   |-- day28_excel_integration_for_clients/
|   |   |-- data/                                    # atieno_sales_raw.xlsx
|   |   |-- output/                                  # atieno_report.xlsx (3 sheets + BarChart)
|   |   |-- charts/                                  # atieno_regional_summary.png
|   |   |-- excel_client_report.py
|   |   |-- notes.md
|   |   \-- README.md
|   |-- day29_presenting_to_clients/
|   |   |-- data/                                    # q3_outlet_sales.csv
|   |   |-- charts/                                  # 3 presentation slide charts
|   |   |-- build_presentation.py
|   |   |-- client_presentation_deck.html
|   |   |-- qa_prep_sheet.md
|   |   |-- notes.md
|   |   \-- README.md
|   \-- day30_business_analysis_report/              # Tagged week6-v1.0
|       |-- data/                                    # otieno_wholesale_raw.csv, otieno_wholesale_clean.csv
|       |-- charts/                                  # 3 question-driven 300 DPI charts
|       |-- report/                                  # otieno_4page_business_report.html & .md
|       |-- presentation/                            # otieno_5slide_presentation.html
|       |-- output/                                  # otieno_executive_workbook.xlsx
|       |-- business_analysis_report.py
|       |-- notes.md
|       \-- README.md
|-- week_7/
|   |-- README.md
|   |-- day31_scoping_inkos_project/
|   |   |-- data/                                    # inkos_service_catalog.csv
|   |   |-- charts/                                  # inkos_service_unit_economics.png
|   |   |-- client_project_brief.md
|   |   |-- scope_validator.py
|   |   |-- notes.md
|   |   \-- README.md
|   |-- day32_data_acquisition_and_cleaning/
|   |   |-- data/                                    # raw/inkos_orders_raw.xlsx + clean/orders_clean.csv + cleaning_log.csv
|   |   |-- charts/                                  # cleaning_audit_summary.png
|   |   |-- generate_raw_export.py
|   |   |-- clean.py
|   |   |-- data_quality_note.md
|   |   |-- notes.md
|   |   \-- README.md
|   |-- day33_analysis_and_visualization/
|   |   |-- data/                                    # orders_clean.csv
|   |   |-- output/                                  # at_risk_customers.xlsx
|   |   |-- charts/                                  # 3 finding-titled 300 DPI PNGs
|   |   |-- analyze_inkos.py
|   |   |-- notes.md
|   |   \-- README.md
|   |-- day34_report_and_presentation/
|   |   |-- data/                                    # orders_clean.csv
|   |   |-- dashboard/                               # Mobile-responsive Streamlit client app
|   |   |-- output/                                  # 4-page Report PDF, 5-slide Deck PDF/PPTX, DQ PDF, Invoice PDF
|   |   |-- generate_client_deliverables.py
|   |   |-- client_report.md
|   |   |-- client_qa_prep.md
|   |   |-- notes.md
|   |   \-- README.md
|   \-- day35_delivery_and_retrospective/
|       |-- delivery_inkos/                          # Assembled 6-file client package
|       |-- assemble_delivery.py
|       |-- clean_excel_template.py
|       |-- delivery_message_and_call_plan.md
|       |-- retrospective.md
|       |-- notes.md
|       \-- README.md
\-- week_8/
    |-- README.md
    |-- day36_service_positioning/
    |   |-- data/                                    # target_industries.csv
    |   |-- charts/                                  # target_market_positioning_matrix.png
    |   |-- service_positioning.md
    |   |-- positioning_validator.py
    |   |-- notes.md
    |   \-- README.md
    |-- day37_data_portfolio/
    |   |-- data/                                    # portfolio_inventory.csv
    |   |-- charts/                                  # portfolio_readiness_scorecard.png
    |   |-- portfolio_audit.py
    |   |-- portfolio_showcase.md
    |   |-- notes.md
    |   \-- README.md
    |-- day38_pricing_data_work/
    |   |-- data/                                    # service_menu_3x3.csv
    |   |-- charts/                                  # pricing_tiers_comparison.png
    |   |-- pricing_calculator.py
    |   |-- service_menu.md
    |   |-- notes.md
    |   \-- README.md
    |-- day39_finding_data_clients/
    |   |-- data/                                    # outreach_targets.csv
    |   |-- output/                                  # client_outreach_pipeline.xlsx
    |   |-- charts/                                  # outreach_funnel_projection.png
    |   |-- outreach_playbook.md
    |   |-- pipeline_tracker.py
    |   |-- notes.md
    |   \-- README.md
    \-- day40_launch_day/
        |-- data/                                    # track_b_completion_inventory.csv + ninety_day_roadmap.csv
        |-- charts/                                  # ninety_day_launch_roadmap.png
        |-- launch_kit.md
        |-- launch_readiness_audit.py
        |-- notes.md
        \-- README.md
```

---

## Week 1: APIs, CLI Tools, and Browser Fetch

Covers public and authenticated REST APIs, keeping keys in `.env`, error handling, local JSON caching, and client-side `fetch()` with `async/await`.

- **Exercises** ([`week_1/exercises/`](week_1/exercises/)): Python CLI tools for weather, exchange rates, travel info, and Open Library lookups, plus two interactive HTML weather/country apps.
- **RainGaugeKE** ([`week_1/project_raingaugeke/`](week_1/project_raingaugeke/)): Keyless browser app comparing live seasonal rainfall against 20 years of ERA5 history and the ICPAC onset rule to give Kenyan farmers clear **GO**, **GET READY**, or **WAIT** planting signals. Run locally with:
  ```bash
  python3 -m http.server 8000 --directory week_1/project_raingaugeke
  ```

---

## Week 2: Client Delivery and Practical Tools

Covers scoping briefs, writing proposals and agreements, and shipping lightweight tools for non-technical clients.

- **Client Docs** ([`week_2/docs/`](week_2/docs/)): Brief analysis, fixed-price proposal, handover notes, project agreement, and full delivery cycle documentation.
- **Live Exchange Rate Tracker** ([`week_2/exchange_rate_tracker.py`](week_2/exchange_rate_tracker.py)): Standard-library script fetching live USD/KES rates and converting benchmark amounts.
- **Kiambu Dairy Co-op Calculator** ([`week_2/dairy_calculator/`](week_2/dairy_calculator/), tagged `v1.0`): Zero-dependency payout CLI where staff update weekly prices in `price.txt` without editing Python code:
  ```bash
  python3 week_2/dairy_calculator/dairy_calculator.py
  ```

---

## Week 3: Advanced Data Analysis

Five self-contained Kenyan data analysis projects using pandas, NumPy, SciPy, and Matplotlib. Full findings are in [`week_3/README.md`](week_3/README.md).

| Day | Project | Key Result | Run Command |
|:---:|:---|:---|:---|
| 11 | [Nakuru Dairy Co-op](week_3/day11_nakuru_dairy/) | Merged deliveries & farmer rates across 3 zones (5,776.7 L, KES 321,595.20) | `python3 week_3/day11_nakuru_dairy/dairy_zone_analysis.py` |
| 12 | [Nairobi Supermarket Traffic](week_3/day12_nairobi_supermarket/) | 18-month series shows +32.3% baseline growth, Feb dips, and Dec surges | `python3 week_3/day12_nairobi_supermarket/supermarket_traffic_analysis.py` |
| 13 | [Mombasa MFI Loans](week_3/day13_mombasa_mfi_loans/) | 8 commercial outliers above KES 69,938; loan size correlates with repayment lag ($r = 0.57$) | `python3 week_3/day13_mombasa_mfi_loans/loan_statistical_analysis.py` |
| 14 | [Kisumu Schools](week_3/day14_kisumu_schools/) | Cleaned messy names & duplicates; classrooms ($r = 0.74$) and water (+11.6% pts) drive attendance | `python3 week_3/day14_kisumu_schools/school_infrastructure_attendance_analysis.py` |
| 15 | [Nairobi Produce Market](week_3/day15_nairobi_produce_market/) | 6-month Wakulima prices (`week3-v1.0`): Tomatoes most volatile (CV = 33.5%, peak May 8 at KES 220.3/kg) | `python3 week_3/day15_nairobi_produce_market/produce_market_analysis.py` |

---

## Week 4: SQL for Data

SQLite and Python database reporting projects. Full findings are in [`week_4/README.md`](week_4/README.md).

| Day | Project | Key Result | Run Command |
|:---:|:---|:---|:---|
| 16 | [Wholesale Orders SQL Basics](week_4/day16_sql_basics/) | 24-row SQLite DB & 5 weekly reports; Nairobi leads revenue (KES 388,750), 6 pending orders > KES 50k | `python3 week_4/day16_sql_basics/wholesale_orders_analysis.py` |
| 17 | [Customer Tier Joins & Subqueries](week_4/day17_joins_and_subqueries/) | Gold tier drives KES 1,486,200; 4 repeat accounts (>3 orders); window-ranked county leaders + dormant check | `python3 week_4/day17_joins_and_subqueries/customer_revenue_joins.py` |
| 18 | [Connecting Python to a Database](week_4/day18_connecting_python_to_database/) | Parameterized `get_county_report()` + `to_sql()` enrichment; Nairobi Oct leads at KES 321,200 | `python3 week_4/day18_connecting_python_to_database/county_report_automation.py` |
| 19 | [Writing Analytical Queries](week_4/day19_writing_analytical_queries/) | County status mix, 3 gold accounts with 2+ MoM `LAG` streaks, KES 1,883,300 cumulative revenue + index check | `python3 week_4/day19_writing_analytical_queries/analytical_queries.py` |
| 20 | [Kisumu Fish Market Project](week_4/day20_kisumu_fish_market/) | 60-row Q3 analysis (`week4-v1.0`): top 3 vendors drive 58.2%, retail earns +14.7%/kg, revenue up +92.8% Jul–Sep | `python3 week_4/day20_kisumu_fish_market/fish_market_analysis.py` |

---

## Week 5: Dashboards and Reporting

Interactive Streamlit dashboards and executive reporting projects. Full details are in [`week_5/README.md`](week_5/README.md).

| Day | Project | Key Result | Run Command |
|:---:|:---|:---|:---|
| 21 | [Nakuru Attendance Monitor](week_5/day21_nakuru_attendance_dashboard/) | 10-week principal dashboard across 5 classes; last 30 days at 88.6% (`Form 3 Central` drops to 77.5%) | `streamlit run week_5/day21_nakuru_attendance_dashboard/app.py` |
| 22 | [Teacher Attendance Portal](week_5/day22_teacher_attendance_portal/) | CSV upload, class/date filters, cached loader, dual charts, CSV export; verified across 2 teacher files | `streamlit run week_5/day22_teacher_attendance_portal/app.py` |
| 23 | [NGO Nutrition Storytelling](week_5/day23_ngo_nutrition_storytelling/) | 3 plain-language donor charts across 180 enrollees: Kajiado leads (3.71 kg), attendance ($r = 0.797$), 6–23 mo cohort | `python3 week_5/day23_ngo_nutrition_storytelling/nutrition_storytelling.py` |
| 24 | [Automated NGO Weekly Reports](week_5/day24_automated_ngo_reports/) | Self-contained dated HTML (`report_YYYY-MM-DD.html`) with 3 base64 PNGs + Monday 07:00 scheduler | `python3 week_5/day24_automated_ngo_reports/generate_weekly_report.py` |
| 25 | [M-Pesa Business Tracker](week_5/day25_mpesa_business_tracker/) | Light Editorial SaaS workbench (`week5-v1.5`, [Live App](https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/)): `562` tx, Net `+KES 572,064`, Gross Inflows `KES 1,961,232`, Float `KES 717,064`, Fees `KES 8,411` | `streamlit run week_5/day25_mpesa_business_tracker/app.py` |

---

## Week 6: Business Data Work

Applied data cleaning, KPI definitions, cohort/retention analysis, Excel automation, and business reporting workflows. Full details are in [`week_6/README.md`](week_6/README.md).

| Day | Project | Key Result | Run Command |
|:---:|:---|:---|:---|
| 26 | [Messy Business Data](week_6/day26_messy_business_data/) | `cp1252` pipeline cleans `40` raw rows -> `34` valid (`KES 1,392,650.50`), quarantines `4` invalid & `2` duplicates, consolidates `25` county variants -> `7` | `python3 week_6/day26_messy_business_data/cleaning_pipeline.py` |
| 27 | [Business KPIs and Metrics](week_6/day27_business_kpis_and_metrics/) | Multi-outlet `Sep–Nov` scorecard (`590` orders): Revenue `KES 791,780` (`+17.5%`), Growth `17.5%` (`-3.3 pp`), Churn `10.9%` (`+3.7 pp`), AOV `KES 3,599` (`+4.1%`) | `python3 week_6/day27_business_kpis_and_metrics/kpi_summary.py` |
| 28 | [Excel Integration for Clients](week_6/day28_excel_integration_for_clients/) | Multi-sheet `Atieno` workbook (`260` orders) -> styled 3-sheet `.xlsx` with `BarChart`: `Nairobi` `KES 4,564,505`, `Rice 25kg` `KES 5,202,550` | `python3 week_6/day28_excel_integration_for_clients/excel_client_report.py` |
| 29 | [Presenting to Clients](week_6/day29_presenting_to_clients/) | 5-slide Q3 deck (`1,024` orders, `KES 24.60M`) + Q&A pivot sheet: `Nakuru +46.8%`, `Kisumu -59.6%` (`Rice`/`Oil` Sep stockouts), top 2 SKUs `93%` | `python3 week_6/day29_presenting_to_clients/build_presentation.py` |
| 30 | [Business Analysis Report](week_6/day30_business_analysis_report/) | `Otieno` Q3 package (`week6-v1.0`, `220` clean orders, `KES 13.60M`): Sep `+11.4%`, retention `75.0%`, top-3 concentration `62.2%` | `python3 week_6/day30_business_analysis_report/business_analysis_report.py` |

---

## Week 7: Client Project (inklessHQ Juja — `inkOS`)

Five-day end-to-end client analytics engagement (`KES 40,000` full package) analyzing print margins, quote-to-paid funnel leaks, rep referrals, and customer churn on the `inkOS` Print MIS domain. Full details are in [`week_7/README.md`](week_7/README.md).

| Day | Project | Key Result | Run Command |
|:---:|:---|:---|:---|
| 31 | [Scoping the inkOS Project](week_7/day31_scoping_inkos_project/) | `KES 40,000` brief + 5-day milestones + unit economics: `KRA` (`95.0%`), `CV` (`93.8%`), duplex win-win verified (`KES 57.80 > KES 56.80`) | `python3 week_7/day31_scoping_inkos_project/scope_validator.py` |
| 32 | [Data Acquisition & Cleaning](week_7/day32_data_acquisition_and_cleaning/) | Audited `167` messy rows (`skiprows=2`) -> `157` clean unique orders (`143` realized, `10` funnel leaks, `4` flagged returns); `7` missing costs backfilled | `python3 week_7/day32_data_acquisition_and_cleaning/clean.py` |
| 33 | [Analysis & Visualization](week_7/day33_analysis_and_visualization/) | `+70.8%` headline growth masks `KES 16,730` churn risk (`28` lapsed + `4` declining); Digital/Tax drives `51.4%` profit; `at_risk_customers.xlsx` exported | `python3 week_7/day33_analysis_and_visualization/analyze_inkos.py` |
| 34 | [Report & Presentation](week_7/day34_report_and_presentation/) | 4-page PDF report + 5-slide PDF/PPTX deck + `KES 40,000` invoice + Q&A prep + mobile-ready Streamlit explorer (`5` charts) | `python3 week_7/day34_report_and_presentation/generate_client_deliverables.py` |
| 35 | [Delivery & Retrospective](week_7/day35_delivery_and_retrospective/) | Assembled 6-file `delivery_inkos/` package + walkthrough script + `16.0h vs 20.5h` retro + reusable `clean_excel_template.py` | `python3 week_7/day35_delivery_and_retrospective/assemble_delivery.py` |

---

## Week 8: Launch Your Data Analysis Service

Commercial positioning, client-ready portfolio curation, pricing tiers, outreach templates, and final launch (`Days 36–40`). Full details are in [`week_8/README.md`](week_8/README.md).

| Day | Project | Key Result | Run Command |
|:---:|:---|:---|:---|
| 36 | [Your Service Positioning](week_8/day36_service_positioning/) | Honest scope boundary + Kenya SME/distributor positioning (`KES 15K–50K`, 5d turnaround) + verified proof assets | `python3 week_8/day36_service_positioning/positioning_validator.py` |
| 37 | [Building Your Data Portfolio](week_8/day37_data_portfolio/) | Audited `6` repo projects (`M-Pesa Tracker 4/4`, `inkOS 3/4`, `Otieno 3/4`) + outcome showcase & GitHub/LinkedIn/Upwork copy | `python3 week_8/day37_data_portfolio/portfolio_audit.py` |
| 38 | [Pricing Data Work](week_8/day38_pricing_data_work/) | `3x3` service menu (`KES 10K–45K`, `KES 12K/mo` retainer) aligned to `mwaaniasam.com/consulting` + quote engine & scripts | `python3 week_8/day38_pricing_data_work/pricing_calculator.py` |
| 39 | [Finding Data Clients](week_8/day39_finding_data_clients/) | `5` observation-first outreach slots (`KES 136K` staged) + weekly `5`-touchpoint funnel & `client_outreach_pipeline.xlsx` | `python3 week_8/day39_finding_data_clients/pipeline_tracker.py` |
| 40 | [Launch Day](week_8/day40_launch_day/) | Pre-launch kit, announcement & referral templates, `90`-day targets, and full Weeks `1–8` audit (`44` scripts, `40` charts) | `python3 week_8/day40_launch_day/launch_readiness_audit.py` |
