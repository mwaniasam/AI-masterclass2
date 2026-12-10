"""Decision-logged cleaning pipeline for inklessHQ Juja (inkOS) raw order export."""

from __future__ import annotations

import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
RAW_PATH = BASE_DIR / "data" / "raw" / "inkos_orders_raw.xlsx"
CLEAN_DIR = BASE_DIR / "data" / "clean"
CHARTS_DIR = BASE_DIR / "charts"
CLEAN_CSV = CLEAN_DIR / "orders_clean.csv"
LOG_CSV = CLEAN_DIR / "cleaning_log.csv"
AUDIT_PNG = CHARTS_DIR / "cleaning_audit_summary.png"

UNIT_COST_MAP = {
    "Mono Print": 22.6,
    "Mono Duplex": 32.2,
    "Colour Print": 38.0,
    "Spiral Binding": 12.0,
    "A4 Lamination": 14.0,
    "CV Design": 25.0,
    "KRA Nil Returns": 15.0,
    "eCitizen Passport": 35.0,
}

SERVICE_CATEGORY_MAP = {
    "Mono Print": "Printing",
    "Mono Duplex": "Printing",
    "Colour Print": "Printing",
    "Spiral Binding": "Finishing",
    "A4 Lamination": "Finishing",
    "CV Design": "Digital Services",
    "KRA Nil Returns": "eCitizen & Tax",
    "eCitizen Passport": "eCitizen & Tax",
}

SERVICE_ALIASES = {
    "mono print": "Mono Print",
    "mono_print": "Mono Print",
    "mono duplex": "Mono Duplex",
    "mono_duplex": "Mono Duplex",
    "colour print": "Colour Print",
    "color print": "Colour Print",
    "colour_print": "Colour Print",
    "spiral binding": "Spiral Binding",
    "binding": "Spiral Binding",
    "spiral_binding": "Spiral Binding",
    "a4 lamination": "A4 Lamination",
    "lamination": "A4 Lamination",
    "a4_lamination": "A4 Lamination",
    "cv design": "CV Design",
    "cv_design": "CV Design",
    "cv writing": "CV Design",
    "kra nil returns": "KRA Nil Returns",
    "kra_returns": "KRA Nil Returns",
    "kra returns": "KRA Nil Returns",
    "ecitizen passport": "eCitizen Passport",
    "ecitizen": "eCitizen Passport",
    "ecitizen_app": "eCitizen Passport",
}

COURSE_ALIASES = {
    "bsc cs": "BSc CS",
    "bsc computer science": "BSc CS",
    "bcom": "BCom",
    "b.com": "BCom",
    "bsc civil eng": "BSc Civil Eng",
    "civil eng": "BSc Civil Eng",
    "bsc it": "BSc IT",
    "b.sc it": "BSc IT",
    "bsc mech eng": "BSc Mech Eng",
    "mech eng": "BSc Mech Eng",
    "ba econ": "BA Econ",
    "economics": "BA Econ",
    "bsc actuarial": "BSc Actuarial",
    "actuarial": "BSc Actuarial",
    "bsc biotech": "BSc Biotech",
    "biotech": "BSc Biotech",
    "bsc elec eng": "BSc Elec Eng",
    "elec eng": "BSc Elec Eng",
    "bsc nursing": "BSc Nursing",
    "nursing": "BSc Nursing",
    "bsc agric": "BSc Agric",
    "agric": "BSc Agric",
    "external sme": "External SME",
    "sme": "External SME",
    "postgrad": "Postgrad",
    "msc/phd": "Postgrad",
}


def parse_mixed_timestamp(val: object) -> pd.Timestamp:
    """Parse mixed ISO, UK slash, and textual timestamps deterministically."""
    text = str(val).strip()
    for fmt in ("%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M", "%Y-%m-%dT%H:%M:%S", "%d-%b-%Y %H:%M"):
        try:
            return pd.Timestamp(pd.to_datetime(text, format=fmt))
        except ValueError:
            continue
    return pd.to_datetime(text, dayfirst=True)


def parse_currency(val: object) -> float:
    """Convert raw numeric or 'KES 1,200.00' / '-KES 450.00' values to float."""
    if pd.isna(val):
        return float("nan")
    if isinstance(val, (int, float)):
        return float(val)
    cleaned = re.sub(r"(?i)kes|,|\s+", "", str(val))
    return float(cleaned)


def audit_raw(raw_df: pd.DataFrame) -> dict[str, int]:
    """Profile raw dataset defects before applying any cleaning rules."""
    blank_rows = int(raw_df.isna().all(axis=1).sum())
    non_blank = raw_df.dropna(how="all").copy()
    dup_orders = int(non_blank.duplicated(subset=["order_id"]).sum())

    rev_strings = int(
        non_blank["revenue_kes"]
        .dropna()
        .apply(lambda x: isinstance(x, str) and bool(re.search(r"[a-zA-Z,]", x)))
        .sum()
    )
    missing_costs = int(non_blank["cost_kes"].isna().sum() + (non_blank["cost_kes"].astype(str).str.strip() == "").sum())
    missing_courses = int(non_blank["course"].isna().sum() + (non_blank["course"].astype(str).str.strip() == "").sum())
    mixed_dates = int(
        non_blank["created_at"]
        .dropna()
        .apply(lambda x: not bool(re.match(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$", str(x))))
        .sum()
    )
    neg_returns = int((pd.to_numeric(non_blank["quantity"], errors="coerce").fillna(0) < 0).sum())
    messy_services = int(non_blank["service_line"].dropna().nunique())
    messy_statuses = int(non_blank["status"].dropna().nunique())

    audit_stats = {
        "raw_total_rows": int(len(raw_df)),
        "blank_spacer_rows": blank_rows,
        "duplicate_order_rows": dup_orders,
        "currency_text_rows": rev_strings,
        "missing_cost_rows": missing_costs,
        "missing_course_rows": missing_courses,
        "non_iso_date_rows": mixed_dates,
        "negative_return_rows": neg_returns,
        "distinct_raw_services": messy_services,
        "distinct_raw_statuses": messy_statuses,
    }

    print("=== RAW DATA AUDIT (Before Cleaning) ===")
    for k, v in audit_stats.items():
        print(f"  {k:<26}: {v}")
    return audit_stats


def clean_orders(raw_df: pd.DataFrame, audit_stats: dict[str, int]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Execute decision-logged cleaning transformations and return (clean_df, log_df)."""
    logs: list[dict[str, object]] = []

    # 1. Remove completely blank spacer rows
    df = raw_df.dropna(how="all").copy()
    dropped_blanks = len(raw_df) - len(df)
    logs.append({
        "step": 1,
        "field": "all_columns",
        "action": "drop_blank_rows",
        "rows_affected": dropped_blanks,
        "rationale": "Excel spacer rows carry zero order information.",
    })

    # 2. Deduplicate double-exported order_id rows
    before_dedup = len(df)
    df["order_id"] = df["order_id"].astype(str).str.strip()
    df = df.drop_duplicates(subset=["order_id"], keep="first").copy()
    dropped_dups = before_dedup - len(df)
    logs.append({
        "step": 2,
        "field": "order_id",
        "action": "deduplicate_keep_first",
        "rows_affected": dropped_dups,
        "rationale": "Counter double-export duplicated identical order records.",
    })

    # 3. Standardize timestamps & derive period columns
    df["created_at"] = df["created_at"].apply(parse_mixed_timestamp)
    df["order_date"] = df["created_at"].dt.strftime("%Y-%m-%d")
    df["order_month"] = df["created_at"].dt.strftime("%Y-%m")
    logs.append({
        "step": 3,
        "field": "created_at",
        "action": "parse_mixed_timestamps",
        "rows_affected": audit_stats["non_iso_date_rows"],
        "rationale": "Normalized ISO, UK dd/mm/yyyy, and month-name strings to ISO timestamp.",
    })

    # 4. Standardize customer_name, course, zone, rep_referral
    df["customer_phone"] = df["customer_phone"].astype(str).str.strip()
    df["customer_name"] = df["customer_name"].astype(str).str.strip().str.title()
    df["zone"] = df["zone"].astype(str).str.strip()
    df["rep_referral"] = df["rep_referral"].astype(str).str.strip()

    raw_course_clean = df["course"].fillna("").astype(str).str.strip().str.lower()
    df["course"] = raw_course_clean.map(COURSE_ALIASES).fillna("Unknown")
    logs.append({
        "step": 4,
        "field": "course",
        "action": "canonicalize_and_fill_unknown",
        "rows_affected": int((df["course"] == "Unknown").sum()) + audit_stats["missing_course_rows"],
        "rationale": "Mapped faculty/degree abbreviations and labeled blank courses as Unknown.",
    })

    # 5. Canonicalize service_line and add service_category
    df["service_line"] = (
        df["service_line"].astype(str).str.strip().str.lower().map(SERVICE_ALIASES)
    )
    df["service_category"] = df["service_line"].map(SERVICE_CATEGORY_MAP)
    logs.append({
        "step": 5,
        "field": "service_line",
        "action": "canonicalize_catalog_names",
        "rows_affected": len(df),
        "rationale": f"Collapsed {audit_stats['distinct_raw_services']} messy variants into 8 canonical inkOS services.",
    })

    # 6. Normalize status and payment_method
    df["status"] = df["status"].astype(str).str.strip().str.lower()
    pay_raw = df["payment_method"].fillna("").astype(str).str.strip().str.lower()
    pay_map = {
        "m-pesa": "M-Pesa",
        "mpesa": "M-Pesa",
        "mpesa till": "M-Pesa",
        "cash": "Cash",
        "": "Unpaid",
    }
    df["payment_method"] = pay_raw.map(pay_map).fillna("Unpaid")
    logs.append({
        "step": 6,
        "field": "status, payment_method",
        "action": "lowercase_status_and_map_channel",
        "rows_affected": len(df),
        "rationale": "Unified M-Pesa/Cash variants and labeled empty quoted/cancelled channels as Unpaid.",
    })

    # 7. Clean currency strings and backfill missing cost_kes from config.yaml unit costs
    df["pages"] = pd.to_numeric(df["pages"], errors="raise").astype(int)
    df["quantity"] = pd.to_numeric(df["quantity"], errors="raise").astype(int)
    df["revenue_kes"] = df["revenue_kes"].apply(parse_currency).round(2)

    cost_series = pd.to_numeric(df["cost_kes"], errors="coerce")
    missing_cost_mask = cost_series.isna()
    backfill_count = int(missing_cost_mask.sum())
    inferred_costs = df.loc[missing_cost_mask].apply(
        lambda r: round(abs(r["quantity"]) * UNIT_COST_MAP[r["service_line"]], 2)
        if r["quantity"] > 0
        else 0.0,
        axis=1,
    )
    cost_series.loc[missing_cost_mask] = inferred_costs
    df["cost_kes"] = cost_series.round(2)
    logs.append({
        "step": 7,
        "field": "revenue_kes, cost_kes",
        "action": "strip_currency_and_backfill_cost",
        "rows_affected": audit_stats["currency_text_rows"] + backfill_count,
        "rationale": f"Parsed KES text strings and backfilled {backfill_count} missing costs from inkOS unit-cost rules.",
    })

    # 8. Keep and explicitly flag negative returns and unpaid/cancelled funnel rows
    df["is_return"] = (df["quantity"] < 0) | (df["revenue_kes"] < 0)
    df["is_funnel_leak"] = df["status"].isin(["quoted", "cancelled"])
    df["is_realized"] = df["status"].isin(["paid", "delivered"]) & (~df["is_return"])

    df["gross_margin_kes"] = (df["revenue_kes"] - df["cost_kes"]).round(2)
    df["margin_pct"] = df.apply(
        lambda r: round((r["gross_margin_kes"] / r["revenue_kes"]) * 100.0, 1)
        if r["revenue_kes"] > 0
        else 0.0,
        axis=1,
    )

    logs.append({
        "step": 8,
        "field": "is_return, is_funnel_leak, is_realized",
        "action": "flag_instead_of_delete",
        "rows_affected": int(df["is_return"].sum() + df["is_funnel_leak"].sum()),
        "rationale": "Preserved negative reprint refunds (is_return) and quoted/cancelled quotes (is_funnel_leak) with explicit flags.",
    })

    df = df.sort_values(["created_at", "order_id"]).reset_index(drop=True)
    return df, pd.DataFrame(logs)


def validate_clean(df: pd.DataFrame) -> None:
    """Assert post-cleaning invariants before saving downstream outputs."""
    assert df["order_id"].isna().sum() == 0, "Null order_id detected"
    assert df["order_id"].nunique() == len(df), "Duplicate order_id remains after dedup"
    assert df["created_at"].isna().sum() == 0, "Null timestamp detected"
    assert df["service_line"].isna().sum() == 0, "Unmapped service_line detected"
    assert df["status"].isin(["paid", "delivered", "quoted", "cancelled"]).all(), "Unexpected status"
    assert df["cost_kes"].isna().sum() == 0, "Null cost_kes remains"
    assert df["revenue_kes"].isna().sum() == 0, "Null revenue_kes remains"
    assert df["customer_phone"].str.match(r"^2547\d{2}\*\*\*\d{3}$").all(), "Unmasked phone detected"
    assert (df["is_return"] & df["is_realized"]).sum() == 0, "Return flagged as realized revenue"
    assert (df["is_funnel_leak"] & df["is_realized"]).sum() == 0, "Funnel leak flagged as realized revenue"


def build_audit_chart(audit_stats: dict[str, int], clean_df: pd.DataFrame) -> None:
    """Render 300 DPI two-panel cleaning audit and post-clean classification chart."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.sans-serif": ["DejaVu Sans"], "axes.edgecolor": "#CBD5E1"})

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.2), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")

    # Panel 1: Raw Defects Detected & Handled
    defect_labels = [
        "Non-ISO Dates",
        "Blank Courses",
        "KES Text Strings",
        "Missing Costs",
        "Blank Spacer Rows",
        "Duplicate Orders",
        "Reprint Returns",
    ]
    defect_vals = [
        audit_stats["non_iso_date_rows"],
        audit_stats["missing_course_rows"],
        audit_stats["currency_text_rows"],
        audit_stats["missing_cost_rows"],
        audit_stats["blank_spacer_rows"],
        audit_stats["duplicate_order_rows"],
        audit_stats["negative_return_rows"],
    ]
    y_pos = range(len(defect_labels))
    bars1 = ax1.barh(y_pos, defect_vals, color="#0EA5E9", height=0.62)
    ax1.set_yticks(list(y_pos))
    ax1.set_yticklabels(defect_labels, fontsize=9.5, color="#1E293B")
    ax1.invert_yaxis()
    ax1.set_xlim(0, max(defect_vals) * 1.18)
    ax1.set_xlabel("Row Count Affected", fontsize=9.5, color="#334155")
    ax1.set_title("Raw Export Defects Caught Before Analysis", fontsize=11, fontweight="bold", color="#0F172A", pad=10)
    ax1.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for bar, val in zip(bars1, defect_vals):
        ax1.text(val + max(defect_vals) * 0.02, bar.get_y() + bar.get_height() / 2, f"{val}", va="center", fontsize=9, fontweight="bold", color="#0F172A")

    # Panel 2: Clean Dataset Record Classification
    realized_n = int(clean_df["is_realized"].sum())
    leak_n = int(clean_df["is_funnel_leak"].sum())
    return_n = int(clean_df["is_return"].sum())
    seg_labels = [
        "Realized Orders\n(Paid / Delivered)",
        "Funnel Leaks\n(Quoted / Cancelled)",
        "Reprint Returns\n(Flagged Negative)",
    ]
    seg_vals = [realized_n, leak_n, return_n]
    seg_colors = ["#10B981", "#F59E0B", "#EF4444"]
    bars2 = ax2.bar(seg_labels, seg_vals, color=seg_colors, width=0.52)
    ax2.set_ylim(0, max(seg_vals) * 1.2)
    ax2.set_ylabel("Clean Order Rows", fontsize=9.5, color="#334155")
    ax2.set_title(f"Clean Dataset Partition (n = {len(clean_df)} Unique Orders)", fontsize=11, fontweight="bold", color="#0F172A", pad=10)
    ax2.tick_params(axis="x", labelsize=9, colors="#1E293B")
    ax2.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for bar, val in zip(bars2, seg_vals):
        pct = (val / len(clean_df)) * 100.0
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            val + max(seg_vals) * 0.025,
            f"{val} ({pct:.1f}%)",
            ha="center",
            fontsize=9.5,
            fontweight="bold",
            color="#0F172A",
        )

    fig.suptitle(
        "Day 32 Audit: 100% of Raw Excel Defects Resolved With Zero Silent Deletions of Returns or Leaks",
        fontsize=12.5,
        fontweight="bold",
        color="#0F172A",
        y=0.98,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(AUDIT_PNG, dpi=300)
    plt.close(fig)


def main() -> None:
    """Run raw audit, decision-logged cleaning, assertions, and export."""
    if not RAW_PATH.exists():
        raise FileNotFoundError(f"Missing raw workbook at {RAW_PATH}")

    raw_df = pd.read_excel(RAW_PATH, sheet_name="Orders", skiprows=2)
    audit_stats = audit_raw(raw_df)
    clean_df, log_df = clean_orders(raw_df, audit_stats)
    validate_clean(clean_df)

    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(CLEAN_CSV, index=False)
    log_df.to_csv(LOG_CSV, index=False)
    build_audit_chart(audit_stats, clean_df)

    realized_rev = clean_df.loc[clean_df["is_realized"], "revenue_kes"].sum()
    return_rev = clean_df.loc[clean_df["is_return"], "revenue_kes"].sum()
    leak_rev = clean_df.loc[clean_df["is_funnel_leak"], "revenue_kes"].sum()

    print("\n=== POST-CLEANING VERIFICATION ===")
    print(f"  Clean unique rows        : {len(clean_df)}")
    print(f"  Realized paid/deliv rows : {int(clean_df['is_realized'].sum())} (KES {realized_rev:,.2f})")
    print(f"  Funnel leak rows         : {int(clean_df['is_funnel_leak'].sum())} (KES {leak_rev:,.2f})")
    print(f"  Flagged return rows      : {int(clean_df['is_return'].sum())} (KES {return_rev:,.2f})")
    print(f"  Saved clean CSV          : {CLEAN_CSV}")
    print(f"  Saved cleaning log       : {LOG_CSV}")
    print(f"  Saved audit chart        : {AUDIT_PNG}")


if __name__ == "__main__":
    main()
