# Day 32 Notes: Data Acquisition & Cleaning (`inkOS`)

## Technical Workflow
- **Raw Isolation:** [`generate_raw_export.py`](generate_raw_export.py) writes the deterministic Excel dump once to [`data/raw/inkos_orders_raw.xlsx`](data/raw/inkos_orders_raw.xlsx). [`clean.py`](clean.py) never modifies `data/raw/`.
- **Two-Stage Execution:** `audit_raw()` profiles every defect before a single transformation runs; `clean_orders()` logs each rule to [`data/clean/cleaning_log.csv`](data/clean/cleaning_log.csv); `validate_clean()` asserts post-clean invariants before writing [`data/clean/orders_clean.csv`](data/clean/orders_clean.csv).

## Key Numbers Verified
- Raw `Orders` rows: `167` (`skiprows=2` below title headers)
- Clean unique orders: `157` (`5` blank rows + `5` duplicate rows removed)
- Realized paid/delivered orders: `143` (`91.1%`, `KES 61,090.00`)
- Funnel leak (`quoted` / `cancelled`): `10` (`6.4%`, `KES 3,500.00`)
- Reprint returns (`is_return`): `4` (`2.5%`, `KES -2,430.00`)
- Backfilled missing costs: `7` rows (`UNIT_COST_MAP` aligned with `config.yaml`)

## Visual Inspection
![Cleaning Audit Summary](charts/cleaning_audit_summary.png)
