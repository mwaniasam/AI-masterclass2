# Phase II - Track B: Data Analyst - Week 6 - Day 26: Messy Business Data

Course Day: Day 26 of 40  
Track: Track B (Data Analyst)  
Focus: Mixed file encodings (`cp1252`), inconsistent county aliases, currency strings in numeric columns, mixed dates, explicit missing-value policies, and repeatable deduplication  

---

## Cleaning Decisions & Policy Log

1. **Encoding Resilience (`read_csv_resilient`):** Raw file [`data/messy_orders_cp1252.csv`](data/messy_orders_cp1252.csv) contains Windows-1252 `0x97` em-dashes that fail naive UTF-8 reads (`UnicodeDecodeError`). Pipeline tries `utf-8-sig` -> `utf-8` -> `cp1252` -> `latin-1`.
2. **Whitespace & Invisible Characters:** Strips leading/trailing whitespace, collapses multi-space runs, and replaces non-breaking spaces (`\xa0`) before parsing or deduplication.
3. **County Normalization (`25` raw variants -> `7` standardized):** Lowercases, maps common Kenyan abbreviations (`nrb`/`nbi` -> `Nairobi`, `msa`/`mba` -> `Mombasa`, `ksm` -> `Kisumu`, `eld` -> `Eldoret`, `nkr` -> `Nakuru`, `thk` -> `Thika`), title-cases, and fills `2` missing counties with `"Unknown"` so valid revenue (`KES 99,500`) is preserved.
4. **Customer Policy:** Fills `3` blank/whitespace customer cells with `"Walk-in Customer"` and normalizes casing.
5. **Currency String Parsing (`_parse_kes_amount`):** Strips `KES`, `Ksh.`, `/-`, and commas using regex `\b(kes|ksh|shs?)\b\.?` so `"Ksh. 28,500"` parses cleanly alongside `"KES 45,000"` and `"42,000/-"`.
6. **Invalid/Missing Amount Policy:** Quarantines and drops `4` non-analyzable records (`ORD-1009` `-`, `ORD-1015` `NaN`, `ORD-1023` `0`, `ORD-1035` `KES -4500`).
7. **Deduplication:** Drops `2` duplicate operational logs (`ORD-1001` exact repeat, `ORD-1019-DUP` duplicate M-Pesa confirmation matching date, customer, product, and amount) into [`data/cleaning_audit_report.csv`](data/cleaning_audit_report.csv).

---

## Verified Output Summary

- **Raw Rows:** `40` (`cp1252`) -> **Clean Valid Rows:** `34` (`KES 1,392,650.50`)
- **Top Counties:** Nairobi (`9` orders, `KES 425,200`), Mombasa (`7` orders, `KES 339,950`), Eldoret (`4` orders, `KES 215,100.50`), Kisumu (`6` orders, `KES 146,600`), Nakuru (`5` orders, `KES 126,800`), Unknown (`2` orders, `KES 99,500`), Thika (`1` order, `KES 39,500`).
- **Artifacts:** [`data/cleaned_orders.csv`](data/cleaned_orders.csv), [`data/cleaning_audit_report.csv`](data/cleaning_audit_report.csv), and [`charts/cleaning_impact_summary.png`](charts/cleaning_impact_summary.png).
