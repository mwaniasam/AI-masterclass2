# Day 35 Notes: Delivery & Retrospective (`inkOS`)

## Package Handover Summary (`delivery_inkos/`)
All six client-ready artifacts are compiled and verified by [`assemble_delivery.py`](assemble_delivery.py):
- [`delivery_inkos/1_inkOS_Customer_Risk_Report.pdf`](delivery_inkos/1_inkOS_Customer_Risk_Report.pdf) (`4` pages)
- [`delivery_inkos/2_inkOS_Findings_Deck.pdf`](delivery_inkos/2_inkOS_Findings_Deck.pdf) (`5` widescreen slides)
- [`delivery_inkos/3_at_risk_customers.xlsx`](delivery_inkos/3_at_risk_customers.xlsx) (`32` prioritized accounts)
- [`delivery_inkos/4_inkOS_Data_Quality_Note.pdf`](delivery_inkos/4_inkOS_Data_Quality_Note.pdf) (`1` page)
- [`delivery_inkos/dashboard_link.txt`](delivery_inkos/dashboard_link.txt)
- [`delivery_inkos/invoice_001.pdf`](delivery_inkos/invoice_001.pdf) (`KES 40,000`)

## Pre-Quote Diagnostic Template
- [`clean_excel_template.py`](clean_excel_template.py) profiled [`inkos_orders_raw.xlsx`](../day32_data_acquisition_and_cleaning/data/raw/inkos_orders_raw.xlsx) in `skiprows=2` mode and verified `167` raw rows (`5` blank spacers, `5` duplicate `order_id`s, `32` currency text strings, `7` missing costs, `4` negative returns) cleanly.
