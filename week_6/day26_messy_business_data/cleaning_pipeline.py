"""Day 26: Repeatable business data cleaning pipeline for messy SME exports.

Handles mixed file encodings (UTF-8 / CP1252 / Latin-1), invisible whitespace,
inconsistent county abbreviations, currency text formatting, mixed date formats,
missing-value policies, and duplicate order logs while emitting an audit trail.
"""

from pathlib import Path
import re
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CHARTS_DIR = BASE_DIR / "charts"

RAW_CSV = DATA_DIR / "messy_orders_cp1252.csv"
CLEAN_CSV = DATA_DIR / "cleaned_orders.csv"
AUDIT_CSV = DATA_DIR / "cleaning_audit_report.csv"
CHART_PATH = CHARTS_DIR / "cleaning_impact_summary.png"

COUNTY_ALIASES: dict[str, str] = {
    "nrb": "Nairobi",
    "nbi": "Nairobi",
    "nairobi city": "Nairobi",
    "nairobi": "Nairobi",
    "msa": "Mombasa",
    "mba": "Mombasa",
    "mombasa": "Mombasa",
    "ksm": "Kisumu",
    "kisumu": "Kisumu",
    "eld": "Eldoret",
    "eldoret": "Eldoret",
    "nkr": "Nakuru",
    "nakuru": "Nakuru",
    "thk": "Thika",
    "thika": "Thika",
}


def build_sample_messy_csv(target_path: Path = RAW_CSV) -> Path:
    """Create a realistic CP1252-encoded messy Kenyan SME orders CSV."""
    target_path.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        ("ORD-1001", "2026-11-01", "Kamau Stores", "Nairobi", "Cement 50kg\xa0", "KES 45,000", "M-Pesa"),
        ("ORD-1002", "01/11/2026", "Otieno Wholesale", "KSM", "Cooking Oil 20L", "Ksh. 28,500", "M-Pesa"),
        ("ORD-1003", "02-Nov-2026", "  njoroge supplies ", "nakuru", "Sugar 50kg", "kes 31200", "Bank"),
        ("ORD-1004", "2026/11/02", "Hassan Traders", "MSA", "Rice 25kg — Grade 1", "KES 64,000/-", "M-Pesa"),
        ("ORD-1005", "2026-11-03", "Kamau Stores", "NAIROBI", "Cement 50kg", "KES 45,000", "M-Pesa"),
        ("ORD-1001", "2026-11-01", "Kamau Stores", "Nairobi", "Cement 50kg", "KES 45,000", "M-Pesa"),  # Exact dup
        ("ORD-1006", "03/11/2026", None, "nrb", "Maize Flour 2kg", "KES 12,400", "Cash"),
        ("ORD-1007", "04-Nov-2026", "Kiprono Hardware", "eld", "Iron Sheets 3m", "Ksh 52,800.50", "M-Pesa"),
        ("ORD-1008", "2026-11-04", "Baraka Distributors", None, "Steel Rods 12mm", "KES 88,000", "Bank"),
        ("ORD-1009", "05/11/2026", "Mwangi Enterprises", "Nairobi City", "Paint 20L — White", "-", "M-Pesa"),  # Failed M-Pesa blank
        ("ORD-1010", "2026-11-05", "Amina Mart", "mombasa ", "Cooking Oil 20L", "KES 34,200", "M-Pesa"),
        ("ORD-1011", "06-Nov-2026", "Ochieng Trading", "Kisumu", "Rice 25kg", "42,000/-", "M-Pesa"),
        ("ORD-1012", "2026/11/06", "Waweru Ltd", "nbi", "Cement 50kg", "KES 72,000", "Bank"),
        ("ORD-1013", "07/11/2026", "Waweru Ltd", "Nairobi", "Cement 50kg", "KES 72,000", "Bank"),  # Near dup next day? Wait different date -> keep
        ("ORD-1014", "2026-11-07", "Muthoni General", "NRB ", "Sugar 50kg", "Ksh. 19,500", "M-Pesa"),
        ("ORD-1015", "08-Nov-2026", "Chebet Agrovet", "Eldoret", "Animal Feed 70kg", None, "M-Pesa"),  # Missing amount
        ("ORD-1016", "2026-11-08", "Karanja Mart", "mba", "Cooking Oil 20L", "KES 29,000", "M-Pesa"),
        ("ORD-1017", "09/11/2026", "Savannah Retail", "nkr", "Maize Flour 2kg", "18500", "Cash"),
        ("ORD-1018", "2026-11-09", " ", "kisumu", "Salt 1kg Bale", "KES 6,800", "M-Pesa"),  # Blank customer
        ("ORD-1019", "10-Nov-2026", "Akinyi Stores", "KSM", "Sugar 50kg", "KES 24,600", "M-Pesa"),
        ("ORD-1019-DUP", "10/11/2026", "Akinyi Stores", "Kisumu", "Sugar 50kg", "24,600", "M-Pesa"),  # Duplicate manual + M-Pesa log
        ("ORD-1020", "2026-11-11", "Mutua Wholesale", "thk", "Rice 25kg", "KES 39,500", "M-Pesa"),
        ("ORD-1021", "11/11/2026", "Kiptoo Builders", "ELD", "Cement 50kg", "KES 91,000", "Bank"),
        ("ORD-1022", "12-Nov-2026", "Fatuma Traders", "Mombasa", "Cooking Oil 20L", "Ksh. 41,250", "M-Pesa"),
        ("ORD-1023", "2026/11/12", "Ndegwa Hardware", "Nairobi", "Steel Rods 12mm", "0", "M-Pesa"),  # Zero amount
        ("ORD-1024", "13/11/2026", "Rift Valley Mart", "Nakuru", "Paint 20L — Blue", "KES 27,400", "M-Pesa"),
        ("ORD-1025", "2026-11-13", "Coastline Wholesalers", "MSA", "Rice 25kg", "KES 58,000", "Bank"),
        ("ORD-1026", "14-Nov-2026", "Omondi Supplies", "ksm ", "Maize Flour 2kg", "KES 16,200", "M-Pesa"),
        ("ORD-1027", "2026-11-14", "Maina Distributors", "nairobi", "Cement 50kg", "KES 84,000", "Bank"),
        ("ORD-1028", "15/11/2026", None, None, "Sugar 50kg", "KES 11,500", "Cash"),
        ("ORD-1029", "2026-11-15", "Kiprop Agro", "eldoret ", "Animal Feed 70kg", "Ksh 33,800", "M-Pesa"),
        ("ORD-1030", "16-Nov-2026", "Njoroge Supplies", "NKR", "Cooking Oil 20L", "KES 26,900", "M-Pesa"),
        ("ORD-1031", "2026/11/16", "Hassan Traders", "Mombasa", "Rice 25kg", "KES 64,000", "M-Pesa"),
        ("ORD-1032", "17/11/2026", "Wanjiku Stores", "NRB", "Maize Flour 2kg", "KES 21,300", "M-Pesa"),
        ("ORD-1033", "2026-11-17", "Otieno Wholesale", "Kisumu", "Cooking Oil 20L", "KES 28,500", "M-Pesa"),
        ("ORD-1034", "18-Nov-2026", "Kamau Stores", "nrb", "Cement 50kg", "KES 54,000", "M-Pesa"),
        ("ORD-1035", "2026-11-18", "Baraka Distributors", "Nairobi", "Steel Rods 12mm", "KES -4500", "M-Pesa"),  # Reversal / negative
        ("ORD-1036", "19/11/2026", "Chebet Agrovet", "Eld", "Animal Feed 70kg", "KES 37,500", "M-Pesa"),
        ("ORD-1037", "2026-11-19", "Amina Mart", "Mombasa", "Rice 25kg", "KES 49,500", "M-Pesa"),
        ("ORD-1038", "20-Nov-2026", "Savannah Retail", "Nakuru", "Sugar 50kg", "KES 22,800", "M-Pesa"),
    ]
    df_raw = pd.DataFrame(
        rows,
        columns=["order_id", "order_date", "customer", "county", "product", "amount_raw", "channel"],
    )
    # Write deliberately in cp1252 (note em-dash '—' encodes as 0x97 in cp1252, invalid in UTF-8)
    df_raw.to_csv(target_path, index=False, encoding="cp1252")
    return target_path


def read_csv_resilient(path: Path) -> tuple[pd.DataFrame, str]:
    """Attempt UTF-8 variants first, then fall back to Windows-1252 / Latin-1."""
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            df = pd.read_csv(path, dtype=str, keep_default_na=True, encoding=enc)
            return df, enc
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Unable to decode {path} using standard UTF-8/CP1252/Latin-1 encodings.")


def _clean_text(series: pd.Series) -> pd.Series:
    """Normalize NBSP and multi-space runs in text columns."""
    return (
        series.astype("string")
        .str.replace("\xa0", " ", regex=False)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


def _parse_kes_amount(val: object) -> float:
    """Parse messy Kenyan Shilling strings ('KES 45,000', 'Ksh. 52,800.50', '42,000/-') into float."""
    if pd.isna(val):
        return float("nan")
    s = str(val).replace("\xa0", " ").strip()
    if not s or s in {"-", "--", "N/A", "na", "null", "None"}:
        return float("nan")
    s = re.sub(r"(?i)\b(kes|ksh|shs?)\b\.?", "", s)
    s = s.replace("/-", "").replace(",", "").strip()
    try:
        return float(s)
    except ValueError:
        return float("nan")


def _standardize_county(series: pd.Series) -> pd.Series:
    """Standardize casing, whitespace, and county abbreviations."""
    cleaned = _clean_text(series).str.lower()
    cleaned = cleaned.replace({"": pd.NA, "none": pd.NA, "nan": pd.NA})
    mapped = cleaned.map(lambda x: COUNTY_ALIASES.get(x, x.title()) if pd.notna(x) else pd.NA)
    return mapped.fillna("Unknown")


def clean_business_orders(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Run the repeatable SME cleaning pipeline and return (clean_df, audit_df, summary)."""
    df = raw_df.copy()
    raw_count = len(df)
    audit_records: list[dict] = []

    # 1. Text & whitespace cleanup
    df["order_id"] = _clean_text(df["order_id"]).fillna("UNKNOWN-ID")
    df["product"] = _clean_text(df["product"]).fillna("Unspecified Item")
    df["channel"] = _clean_text(df["channel"]).str.title().replace({"M-Pesa": "M-Pesa"}).fillna("Unknown")

    # 2. Customer policy: fill blanks/whitespace with Walk-in Customer
    cust_clean = _clean_text(df["customer"]).replace({"": pd.NA, "None": pd.NA, "nan": pd.NA})
    blank_customers = int(cust_clean.isna().sum())
    df["customer"] = cust_clean.fillna("Walk-in Customer").str.title()

    # 3. County policy: standardize abbreviations & fill missing with Unknown
    raw_unique_counties = int(raw_df["county"].dropna().astype(str).str.strip().nunique())
    missing_counties = int(_clean_text(raw_df["county"]).replace({"": pd.NA}).isna().sum())
    df["county_raw"] = raw_df["county"].fillna("Missing")
    df["county"] = _standardize_county(df["county"])

    # 4. Numeric currency conversion
    df["amount_kes"] = raw_df["amount_raw"].map(_parse_kes_amount)

    # 5. Mixed date parsing
    parsed_dates = pd.to_datetime(_clean_text(df["order_date"]), format="mixed", dayfirst=True, errors="coerce")
    df["order_date_iso"] = parsed_dates.dt.strftime("%Y-%m-%d")

    # 6. Missing / non-positive amount & invalid date policy (quarantine + drop)
    invalid_amt_mask = df["amount_kes"].isna() | (df["amount_kes"] <= 0)
    invalid_date_mask = parsed_dates.isna()
    drop_invalid_mask = invalid_amt_mask | invalid_date_mask

    for _, row in df[drop_invalid_mask].iterrows():
        reason = "Invalid or missing date" if pd.isna(row["order_date_iso"]) else (
            "Negative/zero amount (reversal or void)" if pd.notna(row["amount_kes"]) and row["amount_kes"] <= 0
            else "Missing/unparseable amount"
        )
        audit_records.append({
            "order_id": row["order_id"],
            "customer": row["customer"],
            "county": row["county"],
            "amount_raw": row["amount_raw"],
            "action": "Dropped",
            "reason": reason,
        })

    valid_df = df[~drop_invalid_mask].copy()

    # 7. Deduplicate exact & near-duplicate operational logs (same date, customer, product, amount)
    dedup_subset = ["order_date_iso", "customer", "product", "amount_kes"]
    dup_mask = valid_df.duplicated(subset=dedup_subset, keep="first")
    for _, row in valid_df[dup_mask].iterrows():
        audit_records.append({
            "order_id": row["order_id"],
            "customer": row["customer"],
            "county": row["county"],
            "amount_raw": row["amount_raw"],
            "action": "Removed Duplicate",
            "reason": f"Duplicate entry matching ({row['order_date_iso']}, {row['customer']}, KES {row['amount_kes']:,.0f})",
        })

    clean_df = (
        valid_df[~dup_mask]
        .drop(columns=["amount_raw", "county_raw", "order_date"], errors="ignore")
        .rename(columns={"order_date_iso": "order_date"})
        [["order_id", "order_date", "customer", "county", "product", "amount_kes", "channel"]]
        .sort_values(["order_date", "order_id"])
        .reset_index(drop=True)
    )

    audit_df = pd.DataFrame(audit_records)
    summary = {
        "raw_rows": raw_count,
        "clean_rows": len(clean_df),
        "dropped_invalid": int(drop_invalid_mask.sum()),
        "removed_duplicates": int(dup_mask.sum()),
        "blank_customers_filled": blank_customers,
        "missing_counties_filled": missing_counties,
        "raw_county_variants": raw_unique_counties,
        "clean_county_count": int(clean_df["county"].nunique()),
        "clean_revenue_kes": float(clean_df["amount_kes"].sum()),
    }
    return clean_df, audit_df, summary


def build_cleaning_chart(raw_df: pd.DataFrame, clean_df: pd.DataFrame, summary: dict) -> None:
    """Save a 300 DPI two-panel chart showing audit breakdown and county consolidation."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.sans-serif": "DejaVu Sans", "axes.edgecolor": "#CBD5E1"})

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")

    # Panel 1: Pipeline Disposition (Raw -> Clean vs Quarantined)
    labels = ["Raw Input\nRows", "Clean Valid\nRows", "Invalid / Blank\nAmounts Dropped", "Duplicate Logs\nRemoved"]
    values = [
        summary["raw_rows"],
        summary["clean_rows"],
        summary["dropped_invalid"],
        summary["removed_duplicates"],
    ]
    colors = ["#475569", "#059669", "#E11D48", "#D97706"]
    bars = ax1.bar(labels, values, color=colors, width=0.56, edgecolor="none")
    ax1.set_title("Cleaning Pipeline Row Disposition", fontsize=12, fontweight="bold", color="#0F172A", pad=12)
    ax1.set_ylabel("Record Count", fontsize=10, color="#334155")
    ax1.set_ylim(0, max(values) * 1.18)
    ax1.grid(axis="y", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.tick_params(axis="x", labelsize=9)
    for bar, val in zip(bars, values):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            val + 0.8,
            f"{val}",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
            color="#0F172A",
        )

    # Panel 2: Clean Revenue by Standardized County
    county_rev = (
        clean_df.groupby("county", as_index=False)["amount_kes"]
        .sum()
        .sort_values("amount_kes", ascending=True)
    )
    bar_colors = ["#94A3B8" if c == "Unknown" else "#059669" for c in county_rev["county"]]
    hbars = ax2.barh(county_rev["county"], county_rev["amount_kes"], color=bar_colors, height=0.58)
    ax2.set_title(
        f"Revenue by Standardized County ({summary['raw_county_variants']} raw variants -> {summary['clean_county_count']})",
        fontsize=11.5,
        fontweight="bold",
        color="#0F172A",
        pad=12,
    )
    ax2.set_xlabel("Clean Order Value (KES)", fontsize=10, color="#334155")
    max_rev = county_rev["amount_kes"].max() if not county_rev.empty else 1.0
    ax2.set_xlim(0, max_rev * 1.28)
    ax2.grid(axis="x", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.tick_params(axis="y", labelsize=9.5)
    for bar, val in zip(hbars, county_rev["amount_kes"]):
        ax2.text(
            val + max_rev * 0.02,
            bar.get_y() + bar.get_height() / 2,
            f"KES {val:,.0f}",
            va="center",
            ha="left",
            fontsize=9,
            color="#0F172A",
        )

    fig.suptitle(
        "Day 26: Repeatable Cleaning Pipeline Audit & County Consolidation",
        fontsize=13.5,
        fontweight="bold",
        color="#0F172A",
        y=0.98,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(CHART_PATH, dpi=300, facecolor="#FFFFFF")
    plt.close(fig)


def main() -> None:
    """Generate sample CP1252 data if missing, clean it, export CSVs, and render audit chart."""
    if not RAW_CSV.exists():
        build_sample_messy_csv(RAW_CSV)

    raw_df, detected_encoding = read_csv_resilient(RAW_CSV)
    clean_df, audit_df, summary = clean_business_orders(raw_df)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(CLEAN_CSV, index=False, encoding="utf-8")
    audit_df.to_csv(AUDIT_CSV, index=False, encoding="utf-8")
    build_cleaning_chart(raw_df, clean_df, summary)

    print(f"Detected Encoding : {detected_encoding}")
    print(f"Raw Rows          : {summary['raw_rows']}")
    print(f"Clean Rows        : {summary['clean_rows']}")
    print(f"Dropped Invalid   : {summary['dropped_invalid']}")
    print(f"Removed Duplicates: {summary['removed_duplicates']}")
    print(f"Blank Customers   : {summary['blank_customers_filled']} -> 'Walk-in Customer'")
    print(f"Missing Counties  : {summary['missing_counties_filled']} -> 'Unknown'")
    print(f"County Variants   : {summary['raw_county_variants']} -> {summary['clean_county_count']} standardized")
    print(f"Clean Revenue     : KES {summary['clean_revenue_kes']:,.2f}")
    print("\nClean Revenue by County:")
    print(
        clean_df.groupby("county", as_index=False)
        .agg(orders=("order_id", "count"), revenue_kes=("amount_kes", "sum"))
        .sort_values("revenue_kes", ascending=False)
        .to_string(index=False)
    )
    print("\nQuarantined / Removed Records:")
    print(audit_df.to_string(index=False))
    print(f"\nSaved cleaned CSV : {CLEAN_CSV}")
    print(f"Saved audit CSV   : {AUDIT_CSV}")
    print(f"Saved audit chart : {CHART_PATH}")


if __name__ == "__main__":
    main()
