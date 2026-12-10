# Data Quality Note: inklessHQ Juja (`inkOS`) Orders (`Aug–Sep 2026`)

## 1. Source Provenance & Privacy Controls
- **Raw Workbook:** [`data/raw/inkos_orders_raw.xlsx`](data/raw/inkos_orders_raw.xlsx) (`Orders` sheet starting at row 3 below two banner title lines; `Notes` sheet documenting source quirks). Treated strictly as **read-only**.
- **Privacy Compliance:** Because production `inkos.db` (`0` bytes) and `orders.db` (`0` rows) held zero operational records, schema-matched synthetic JKUAT student orders were generated with anonymized phone identifiers (`2547XX***XXX`) so no personal phone numbers appear in the repository.

## 2. Pre-Cleaning Audit Findings
Before modifying any cells, `audit_raw()` recorded the following defects across `167` raw Excel rows:
- `5` completely blank spacer rows
- `5` exact duplicate `order_id` rows from counter double-exports
- `98` non-ISO timestamps (`dd/mm/yyyy`, whitespace-padded ISO `T`, and `dd-Mon-YYYY`)
- `32` text-formatted `revenue_kes` cells (e.g., `"KES 1,200.00"`, `"-KES 450.00"`, `"kes 50"`)
- `7` missing `cost_kes` cells omitted at counter entry
- `9` blank `course` cells (alongside inconsistent faculty abbreviations)
- `29` raw `service_line` variants and `12` raw `status` casing/whitespace variants
- `4` negative quantity/revenue rows representing reprint refunds/reversals

## 3. Explicit Cleaning Decisions (Preservation Over Silent Deletion)
1. **Structural Cleanup:** Dropped `5` blank rows and `5` duplicate `order_id` rows (`keep='first'`), leaving `157` unique order records.
2. **Unit-Cost Backfill:** Backfilled the `7` missing `cost_kes` values deterministically from `inkOS` `config.yaml` unit costs (`UNIT_COST_MAP[service_line] * quantity`, `0.0` for negative returns) rather than imputing averages or dropping profitable orders.
3. **Preserved Returns (`is_return`):** Retained all `4` negative reversal rows (`KES -2,430.00`) and flagged `is_return = True` so gross-vs-net margin analysis remains auditable.
4. **Preserved Funnel Leaks (`is_funnel_leak`):** Retained all `10` `quoted` and `cancelled` rows (`KES 3,500.00`) with `is_funnel_leak = True` and excluded them from `is_realized = True` (`143` paid/delivered rows totaling `KES 61,090.00`).

## 4. Known Remaining Limitations
- Two full months (`August` and `September 2026`) establish short-term churn and unit-margin signals, not full academic-year seasonality across JKUAT exam vs. holiday periods.
- `cost_kes` reflects direct variable materials (`paper`, `toner`, `ink`, `coils`, `pouches`, `electricity`), excluding fixed shop rent and staff base pay.
