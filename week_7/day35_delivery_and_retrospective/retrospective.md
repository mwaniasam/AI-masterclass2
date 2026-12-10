# Week 7 Retrospective (`inklessHQ Juja` / `inkOS`)

## 1. Execution Reflection

| What Went Well | What Went Wrong | Do Differently Next Time |
| :--- | :--- | :--- |
| Locking explicit `Lapsed` and `Declining` rules plus `is_return` / `is_funnel_leak` flags before writing analysis code prevented reconciliation drift across Day 33, Day 34 PDFs, and the Streamlit app. | Messy workbook cleaning (`skiprows=2`, `98` mixed date formats, `29` raw service spellings, `"KES"` string prices, and dark-on-navy PDF table headers / un-wrapped invoice text) took longer than first estimated. | Always run [`clean_excel_template.py`](clean_excel_template.py) on a raw sample *before* quoting fixed timelines, render sample PDF pages immediately via `pdftoppm`, and lock chart headlines before layout polish. |

---

## 2. Estimated vs. Actual Hours

| Task | Estimated | Actual | Engineering & Scoping Lesson |
| :--- | :---: | :---: | :--- |
| Scoping & unit-economics brief (Day 31) | `2.0h` | `2.0h` | Direct `config.yaml` read eliminated guesswork. |
| Raw audit & cleaning pipeline (Day 32) | `3.5h` | `5.5h` | Price cleaning from `audit_dataframe()` metrics, not client memory. |
| Segmentation, Excel export & charts (Day 33) | `4.0h` | `4.5h` | Catching cramped KES ticks visually early saved late rework. |
| 4-page PDF report, 5-slide deck & Streamlit app (Day 34) | `4.5h` | `6.5h` | Writing concise prose + inspecting PDF tables takes ~40% longer than bare plots. |
| Bundle assembly & retrospective (Day 35) | `2.0h` | `2.0h` | Scripted packaging prevents missing handoff attachments. |
| **Total Engagement** | **`16.0h`** | **`20.5h`** | **Add a `30–40%` contingency buffer to fixed-scope analytics quotes.** |

---

## 3. Skill Gap Identified & Action Taken
- **Gap Identified:** Building bespoke one-off audit code per messy spreadsheet invites under-quoting data preparation hours when dates, currencies, and blank spacers mix silently.
- **Concrete Action Closed:** Converted Week 7's audit logic into a reusable pre-quote CLI diagnostic, [`clean_excel_template.py`](clean_excel_template.py), which profiles `blank_spacer_rows`, duplicate primary keys, currency text strings, non-numeric cells, and negative values in seconds before sending any client proposal.
