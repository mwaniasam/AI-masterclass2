"""Reusable pre-quote Excel audit & cleaning template (Day 35 Skill-Gap Action).

Usage:
    python3 clean_excel_template.py path/to/raw.xlsx --sheet Orders --skiprows 2
    python3 clean_excel_template.py   # Runs self-test on Day 32 raw inkOS workbook
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_SAMPLE = (
    BASE_DIR.parent
    / "day32_data_acquisition_and_cleaning"
    / "data"
    / "raw"
    / "inkos_orders_raw.xlsx"
)


def audit_dataframe(df: pd.DataFrame, id_col: str | None = None, numeric_cols: list[str] | None = None) -> dict[str, int]:
    """Profile blank spacers, duplicates, whitespace/null counts, and negative values."""
    numeric_cols = numeric_cols or []
    non_blank = df.dropna(how="all")
    report = {
        "raw_rows": int(len(df)),
        "blank_spacer_rows": int(df.isna().all(axis=1).sum()),
        "duplicate_rows_exact": int(non_blank.duplicated().sum()),
        "columns_count": int(len(df.columns)),
    }
    if id_col and id_col in non_blank.columns:
        report[f"duplicate_{id_col}"] = int(non_blank.duplicated(subset=[id_col]).sum())

    for col in numeric_cols:
        if col in non_blank.columns:
            cleaned = non_blank[col].astype(str).str.replace(r"(?i)kes|,|\s+", "", regex=True)
            num = pd.to_numeric(cleaned, errors="coerce")
            report[f"{col}_non_numeric_or_null"] = int(num.isna().sum())
            report[f"{col}_negative_rows"] = int((num < 0).sum())
            report[f"{col}_text_formatted"] = int(
                non_blank[col].dropna().apply(lambda x: isinstance(x, str) and bool(re.search(r"[a-zA-Z,]", x))).sum()
            )
    return report


def parse_currency_column(series: pd.Series) -> pd.Series:
    """Strip currency labels, commas, and whitespace from mixed numeric columns."""
    cleaned = series.apply(
        lambda x: x
        if pd.isna(x) or isinstance(x, (int, float))
        else re.sub(r"(?i)kes|usd|,|\s+", "", str(x))
    )
    return pd.to_numeric(cleaned, errors="coerce")


def standardize_text_column(series: pd.Series, mapping: dict[str, str] | None = None, default: str = "Unknown") -> pd.Series:
    """Trim whitespace, collapse casing, and map known typos into canonical categories."""
    norm = series.fillna("").astype(str).str.strip().str.lower()
    if mapping:
        norm = norm.map(mapping).fillna(default)
    else:
        norm = norm.replace("", default).str.title()
    return norm


def main() -> None:
    parser = argparse.ArgumentParser(description="Pre-quote audit template for messy client Excel files.")
    parser.add_argument("excel_path", nargs="?", default=str(DEFAULT_SAMPLE), help="Path to raw .xlsx file")
    parser.add_argument("--sheet", default="Orders", help="Sheet name to profile (default: Orders)")
    parser.add_argument("--skiprows", type=int, default=2, help="Banner title rows above header (default: 2)")
    parser.add_argument("--id-col", default="order_id", help="Unique key column name (default: order_id)")
    args = parser.parse_args()

    target = Path(args.excel_path)
    if not target.exists():
        raise FileNotFoundError(f"Workbook not found: {target}")

    df = pd.read_excel(target, sheet_name=args.sheet, skiprows=args.skiprows)
    summary = audit_dataframe(df, id_col=args.id_col, numeric_cols=["revenue_kes", "cost_kes", "quantity"])

    print(f"=== PRE-QUOTE AUDIT REPORT: {target.name} ===")
    for k, v in summary.items():
        print(f"  {k:<30}: {v}")

    if "revenue_kes" in df.columns:
        parsed_rev = parse_currency_column(df.dropna(how="all")["revenue_kes"])
        assert parsed_rev.notna().all(), "Unparseable revenue values detected"
        print(f"  parsed_revenue_non_null       : {int(parsed_rev.notna().sum())} / {len(parsed_rev)}")


if __name__ == "__main__":
    main()
