"""Day 30 Project: Complete Client Business Analysis Report & Presentation Package.

Scenario: Otieno Wholesale Supplies (Q3 2026: Jul-Sep across 5 Kenyan counties).
Cleans raw sales exports, computes MoM Revenue Growth, Customer Retention Rate,
and Top-3 Revenue Concentration, renders 3 focused 300 DPI charts, and exports:
  - report/otieno_4page_business_report.html (and .md)
  - presentation/otieno_5slide_presentation.html
  - output/otieno_executive_workbook.xlsx
"""

import base64
from pathlib import Path
import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CHARTS_DIR = BASE_DIR / "charts"
REPORT_DIR = BASE_DIR / "report"
PRES_DIR = BASE_DIR / "presentation"
OUT_DIR = BASE_DIR / "output"

RAW_CSV = DATA_DIR / "otieno_wholesale_raw.csv"
CLEAN_CSV = DATA_DIR / "otieno_wholesale_clean.csv"
CHART1 = CHARTS_DIR / "chart1_monthly_county_revenue.png"
CHART2 = CHARTS_DIR / "chart2_customer_concentration.png"
CHART3 = CHARTS_DIR / "chart3_retention_product_mix.png"
REPORT_HTML = REPORT_DIR / "otieno_4page_business_report.html"
REPORT_MD = REPORT_DIR / "otieno_4page_business_report.md"
DECK_HTML = PRES_DIR / "otieno_5slide_presentation.html"
WORKBOOK_XLSX = OUT_DIR / "otieno_executive_workbook.xlsx"

COUNTY_MAP = {
    "nrb": "Nairobi",
    "nairobi": "Nairobi",
    "msa": "Mombasa",
    "mombasa": "Mombasa",
    "ksm": "Kisumu",
    "kisumu": "Kisumu",
    "nkr": "Nakuru",
    "nakuru": "Nakuru",
    "eld": "Eldoret",
    "eldoret": "Eldoret",
}


def generate_raw_wholesale_data(target_path: Path = RAW_CSV) -> Path:
    """Create deterministic Q3 2026 Otieno Wholesale Supplies sales CSV with realistic messiness."""
    target_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(30)

    accounts = [
        ("Hassan Traders", "Mombasa", 2.35),
        ("Nairobi Mega Mart", "Nairobi", 2.15),
        ("Kiprono Hardware & Agro", "Eldoret", 1.85),
        ("Kamau Stores", "Nairobi", 1.0),
        ("Njoroge Supplies", "Nakuru", 0.95),
        ("Owino Trading", "Kisumu", 0.85),
        ("Waweru Distributors", "Nairobi", 1.05),
        ("Amina Wholesale", "Mombasa", 0.90),
        ("Chebet General", "Eldoret", 0.75),
        ("Muthoni Retail", "Nakuru", 0.80),
        ("Ochieng Mart", "Kisumu", 0.70),
        ("Baraka Stores", "Nairobi", 0.65),
        ("Savannah Mini Mart", "Nakuru", 0.60),
        ("Karanja Supplies", "Mombasa", 0.55),
        ("Kiptoo Traders", "Eldoret", 0.50),
        ("Wanjiku Wholesale", "Kisumu", 0.55),
    ]
    skus = [
        ("Rice 25kg", 3350.0),
        ("Cooking Oil 5L", 920.0),
        ("Maize Flour 2kg", 135.0),
        ("Sugar 1kg", 145.0),
    ]

    month_counts = {"2026-07": 60, "2026-08": 72, "2026-09": 88}
    rows: list[dict] = []
    seq = 8001

    for month, n in month_counts.items():
        if month == "2026-07":
            pool = accounts[:14]   # 12 core + 2 Jul-only buyers
        elif month == "2026-08":
            pool = accounts[:12] + [accounts[14]]  # 12 core + 1 Aug-only buyer
        else:
            pool = accounts[:12] + [accounts[15]]  # 12 core + 1 Sep-only buyer

        weights = np.array([0.14, 0.13, 0.11] + [0.62 / (len(pool) - 3)] * (len(pool) - 3))
        weights = weights / weights.sum()

        for _ in range(n):
            acc_idx = int(rng.choice(len(pool), p=weights))
            cust, county, mult = pool[acc_idx]
            prod, price = skus[int(rng.choice(len(skus), p=[0.32, 0.28, 0.20, 0.20]))]

            qty_growth = 1.0 if month == "2026-07" else (1.10 if month == "2026-08" else 1.26)
            qty = max(int(np.round(rng.integers(12, 50) * mult * qty_growth)), 8)
            rev = float(qty * price)

            # Inject controlled real-world messiness
            county_raw = county.upper() if seq % 9 == 0 else ("nrb" if county == "Nairobi" and seq % 7 == 0 else county)
            rev_raw = f"KES {rev:,.0f}" if seq % 5 == 0 else f"{rev:.0f}"
            day = int(rng.integers(1, 31))
            rows.append({
                "order_id": f"OT-{seq}",
                "order_date": f"{month}-{day:02d}",
                "month": month,
                "customer": cust,
                "county": county_raw,
                "product": prod,
                "quantity": qty,
                "unit_price": price,
                "revenue": rev_raw,
            })
            seq += 1

    # Inject 4 bad records (blank revenue, missing county, negative void) to test Step 2 cleaner
    rows.extend([
        {"order_id": "OT-9901", "order_date": "2026-08-14", "month": "2026-08", "customer": "Kamau Stores", "county": "Nairobi", "product": "Rice 25kg", "quantity": 10, "unit_price": 3350, "revenue": None},
        {"order_id": "OT-9902", "order_date": "2026-09-04", "month": "2026-09", "customer": "Unknown Walk-in", "county": None, "product": "Sugar 1kg", "quantity": 5, "unit_price": 145, "revenue": "725"},
        {"order_id": "OT-9903", "order_date": "2026-09-10", "month": "2026-09", "customer": "Baraka Stores", "county": "Nairobi", "product": "Cooking Oil 5L", "quantity": 4, "unit_price": 920, "revenue": "-3680"},
        {"order_id": "OT-9904", "order_date": "2026-07-18", "month": "2026-07", "customer": "Owino Trading", "county": "Kisumu", "product": "Rice 25kg", "quantity": 2, "unit_price": 3350, "revenue": "0"},
    ])

    pd.DataFrame(rows).to_csv(target_path, index=False)
    return target_path


def _parse_revenue(val: object) -> float:
    if pd.isna(val):
        return float("nan")
    s = re.sub(r"(?i)\b(kes|ksh)\b\.?", "", str(val)).replace(",", "").strip()
    try:
        return float(s)
    except ValueError:
        return float("nan")


def load_and_clean(raw_path: Path = RAW_CSV) -> tuple[pd.DataFrame, dict]:
    """Load raw CSV, apply cleaning rules, and save cleaned CSV."""
    raw = pd.read_csv(raw_path)
    raw_rows = len(raw)

    df = raw.copy()
    df["revenue_kes"] = df["revenue"].map(_parse_revenue)
    df["county_clean"] = (
        df["county"].astype("string").str.strip().str.lower().map(lambda x: COUNTY_MAP.get(x, x.title()) if pd.notna(x) else pd.NA)
    )
    df = df.dropna(subset=["revenue_kes", "county_clean"]).copy()
    df = df[df["revenue_kes"] > 0].copy()
    df["county"] = df["county_clean"].astype(str)
    df = df.drop(columns=["revenue", "county_clean"]).sort_values(["order_date", "order_id"]).reset_index(drop=True)

    df.to_csv(CLEAN_CSV, index=False)
    audit = {"raw_rows": raw_rows, "clean_rows": len(df), "dropped_rows": raw_rows - len(df)}
    return df, audit


def compute_analysis(df: pd.DataFrame, audit: dict) -> dict:
    """Compute the 3 core KPIs (MoM growth, retention, top-3 concentration) and tables."""
    monthly = (
        df.groupby("month", as_index=False)
        .agg(revenue_kes=("revenue_kes", "sum"), orders=("order_id", "count"), active_customers=("customer", "nunique"))
        .sort_values("month")
        .reset_index(drop=True)
    )
    monthly["mom_pct"] = monthly["revenue_kes"].pct_change() * 100.0

    jul_rev = float(monthly.loc[monthly["month"] == "2026-07", "revenue_kes"].iloc[0])
    aug_rev = float(monthly.loc[monthly["month"] == "2026-08", "revenue_kes"].iloc[0])
    sep_rev = float(monthly.loc[monthly["month"] == "2026-09", "revenue_kes"].iloc[0])
    sep_vs_aug_pct = (sep_rev - aug_rev) / aug_rev * 100.0
    jul_to_sep_pct = (sep_rev - jul_rev) / jul_rev * 100.0

    # Customer retention: % of unique Q3 accounts that reordered in 2+ distinct months
    cust_months = df.groupby("customer")["month"].nunique()
    reordered_customers = int((cust_months >= 2).sum())
    total_customers = int(cust_months.shape[0])
    retention_rate_pct = (reordered_customers / total_customers * 100.0) if total_customers else 0.0

    # Revenue concentration: Top 3 customers / Total Q3 revenue
    cust_rev = (
        df.groupby(["customer", "county"], as_index=False)
        .agg(total_revenue_kes=("revenue_kes", "sum"), orders=("order_id", "count"), active_months=("month", "nunique"))
        .sort_values("total_revenue_kes", ascending=False)
        .reset_index(drop=True)
    )
    total_rev = float(df["revenue_kes"].sum())
    cust_rev["share_pct"] = cust_rev["total_revenue_kes"] / total_rev * 100.0
    top3_rev = float(cust_rev.head(3)["total_revenue_kes"].sum())
    top3_concentration_pct = (top3_rev / total_rev * 100.0) if total_rev else 0.0

    county_rev = (
        df.groupby("county", as_index=False)
        .agg(orders=("order_id", "count"), revenue_kes=("revenue_kes", "sum"))
        .sort_values("revenue_kes", ascending=False)
        .reset_index(drop=True)
    )
    county_rev["share_pct"] = county_rev["revenue_kes"] / total_rev * 100.0

    product_rev = (
        df.groupby("product", as_index=False)
        .agg(orders=("order_id", "count"), total_units=("quantity", "sum"), revenue_kes=("revenue_kes", "sum"))
        .sort_values("revenue_kes", ascending=False)
        .reset_index(drop=True)
    )
    product_rev["share_pct"] = product_rev["revenue_kes"] / total_rev * 100.0

    return {
        "audit": audit,
        "total_rev": total_rev,
        "total_orders": int(len(df)),
        "monthly": monthly,
        "jul_rev": jul_rev,
        "aug_rev": aug_rev,
        "sep_rev": sep_rev,
        "sep_vs_aug_pct": sep_vs_aug_pct,
        "jul_to_sep_pct": jul_to_sep_pct,
        "reordered_customers": reordered_customers,
        "total_customers": total_customers,
        "retention_rate_pct": retention_rate_pct,
        "top3_rev": top3_rev,
        "top3_concentration_pct": top3_concentration_pct,
        "cust_rev": cust_rev,
        "county_rev": county_rev,
        "product_rev": product_rev,
        "top_county": str(county_rev.iloc[0]["county"]),
        "top_county_rev": float(county_rev.iloc[0]["revenue_kes"]),
    }


def build_charts(analysis: dict) -> None:
    """Create 3 focused 300 DPI charts, each answering one executive question."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    # Chart 1: Monthly Revenue Trajectory & County Split
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 4.6), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")

    m_df = analysis["monthly"]
    m_lbls = ["Jul 2026", "Aug 2026", "Sep 2026"]
    revs = m_df["revenue_kes"].tolist()
    bars = ax1.bar(m_lbls, revs, color=["#94A3B8", "#475569", "#059669"], width=0.52)
    ax1.set_title("Q1: Is Revenue Accelerating? (Monthly Trend)", fontsize=11.5, fontweight="bold", color="#0F172A", pad=12)
    ax1.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"KES {v/1e6:.1f}M"))
    ax1.set_ylim(0, max(revs) * 1.24)
    ax1.grid(axis="y", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for idx, (b, v) in enumerate(zip(bars, revs)):
        mom = f"\n({m_df.loc[idx, 'mom_pct']:+.1f}% MoM)" if idx > 0 else ""
        ax1.text(b.get_x() + b.get_width() / 2, v + max(revs) * 0.025, f"KES {v/1e6:.2f}M{mom}", ha="center", va="bottom", fontsize=9, fontweight="bold", color="#0F172A")

    c_df = analysis["county_rev"].sort_values("revenue_kes", ascending=True)
    cbars = ax2.barh(c_df["county"], c_df["revenue_kes"], color=["#94A3B8", "#94A3B8", "#475569", "#2E75B6", "#059669"], height=0.56)
    ax2.set_title("Q2: Which Counties Drive Total Q3 Sales?", fontsize=11.5, fontweight="bold", color="#0F172A", pad=12)
    ax2.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"KES {v/1e6:.1f}M"))
    max_c = float(c_df["revenue_kes"].max())
    ax2.set_xlim(0, max_c * 1.35)
    ax2.grid(axis="x", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for b, row in zip(cbars, c_df.itertuples(index=False)):
        ax2.text(row.revenue_kes + max_c * 0.02, b.get_y() + b.get_height() / 2, f"KES {row.revenue_kes/1e6:.2f}M ({row.share_pct:.0f}%)", va="center", ha="left", fontsize=8.8, fontweight="bold", color="#0F172A")

    plt.tight_layout()
    plt.savefig(CHART1, dpi=300, facecolor="#FFFFFF")
    plt.close(fig)

    # Chart 2: Top Accounts & Revenue Concentration Risk
    fig, ax = plt.subplots(figsize=(10.5, 4.6), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    top8 = analysis["cust_rev"].head(8).sort_values("total_revenue_kes", ascending=True)
    top3_names = set(analysis["cust_rev"].head(3)["customer"])
    colors = ["#E11D48" if c in top3_names else "#64748B" for c in top8["customer"]]
    bars = ax.barh(top8["customer"], top8["total_revenue_kes"], color=colors, height=0.58)
    ax.set_title(
        f"Revenue Concentration: Top 3 Accounts Drive {analysis['top3_concentration_pct']:.1f}% of Q3 Sales (Red = Top 3)",
        fontsize=11.5,
        fontweight="bold",
        color="#0F172A",
        pad=12,
    )
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"KES {v/1e6:.1f}M"))
    max_v = float(top8["total_revenue_kes"].max())
    ax.set_xlim(0, max_v * 1.32)
    ax.grid(axis="x", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for b, row in zip(bars, top8.itertuples(index=False)):
        ax.text(row.total_revenue_kes + max_v * 0.02, b.get_y() + b.get_height() / 2, f"KES {row.total_revenue_kes:,.0f} ({row.share_pct:.1f}%)", va="center", ha="left", fontsize=8.8, fontweight="bold", color="#0F172A")
    plt.tight_layout()
    plt.savefig(CHART2, dpi=300, facecolor="#FFFFFF")
    plt.close(fig)

    # Chart 3: Retention & Product SKU Mix
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 4.5), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")

    ret_cnt = analysis["reordered_customers"]
    one_cnt = analysis["total_customers"] - ret_cnt
    rbars = ax1.bar(["Repeat Buyers\n(2+ Months)", "Single-Month\nBuyers"], [ret_cnt, one_cnt], color=["#059669", "#CBD5E1"], width=0.48)
    ax1.set_title(f"Customer Retention: {analysis['retention_rate_pct']:.1f}% Multi-Month Repeat", fontsize=11.5, fontweight="bold", color="#0F172A", pad=12)
    ax1.set_ylabel("Customer Accounts", fontsize=9.5, color="#334155")
    ax1.set_ylim(0, max(ret_cnt, one_cnt, 1) * 1.25)
    ax1.grid(axis="y", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for b, v in zip(rbars, [ret_cnt, one_cnt]):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.4, f"{v} accounts", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#0F172A")

    p_df = analysis["product_rev"].sort_values("revenue_kes", ascending=True)
    pbars = ax2.barh(p_df["product"], p_df["revenue_kes"], color=["#94A3B8", "#94A3B8", "#475569", "#059669"], height=0.55)
    ax2.set_title("SKU Revenue Mix Across Q3 Wholesale Orders", fontsize=11.5, fontweight="bold", color="#0F172A", pad=12)
    ax2.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"KES {v/1e6:.0f}M"))
    max_p = float(p_df["revenue_kes"].max())
    ax2.set_xlim(0, max_p * 1.32)
    ax2.grid(axis="x", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for b, row in zip(pbars, p_df.itertuples(index=False)):
        ax2.text(row.revenue_kes + max_p * 0.02, b.get_y() + b.get_height() / 2, f"KES {row.revenue_kes/1e6:.2f}M ({row.share_pct:.0f}%)", va="center", ha="left", fontsize=8.8, fontweight="bold", color="#0F172A")

    plt.tight_layout()
    plt.savefig(CHART3, dpi=300, facecolor="#FFFFFF")
    plt.close(fig)


def _b64(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build_4page_reports(analysis: dict) -> None:
    """Write the 4-page client report in both Markdown and self-contained HTML."""
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    a = analysis
    top1 = a["cust_rev"].iloc[0]
    top2 = a["cust_rev"].iloc[1]
    top3 = a["cust_rev"].iloc[2]
    rice_share = float(a["product_rev"].loc[a["product_rev"]["product"] == "Rice 25kg", "share_pct"].iloc[0])

    md = "\n".join([
        "# Business Analysis Report: Otieno Wholesale Supplies (Q3 2026)",
        "",
        "## Page 1: Context, Scope & Data Quality",
        "",
        f"- **Client:** Otieno Wholesale Supplies (5 Kenyan counties: Nairobi, Mombasa, Eldoret, Nakuru, Kisumu).",
        f"- **Period Covered:** Q3 2026 (`2026-07-01` to `2026-09-30`).",
        f"- **Data Cleaning Policy:** Ingested `{a['audit']['raw_rows']}` raw records, standardized mixed county casings/abbreviations (`nrb` -> `Nairobi`) and `KES` text strings, and removed `{a['audit']['dropped_rows']}` invalid records (blank revenue, missing county, zero/negative voids), leaving **`{a['audit']['clean_rows']}` validated orders** totaling **`KES {a['total_rev']:,.0f}`**.",
        "",
        "## Page 2: Key Findings & KPI Scorecard",
        "",
        "| Metric | Q3 Result | Business Interpretation |",
        "|:---|---:|:---|",
        f"| Sep vs. Aug Revenue Growth | `{a['sep_vs_aug_pct']:+.1f}%` (`KES {a['sep_rev']:,.0f}` vs `KES {a['aug_rev']:,.0f}`) | Strong Q3 acceleration (`{a['jul_to_sep_pct']:+.1f}%` from Jul to Sep) |",
        f"| Customer Retention Rate | `{a['retention_rate_pct']:.1f}%` (`{a['reordered_customers']}/{a['total_customers']}` accounts) | Wholesale base is sticky across Q3 months |",
        f"| Top-3 Revenue Concentration | `{a['top3_concentration_pct']:.1f}%` (`KES {a['top3_rev']:,.0f}`) | High dependency on `{top1['customer']}`, `{top2['customer']}`, `{top3['customer']}` |",
        "",
        f"1. **Finding 1 — Momentum & Regional Hub:** Monthly sales expanded `{a['jul_to_sep_pct']:+.1f}%` across Q3 (`KES {a['jul_rev']:,.0f}` -> `KES {a['sep_rev']:,.0f}`), with `{a['top_county']}` leading at `KES {a['top_county_rev']:,.0f}`.",
        f"2. **Finding 2 — Account Concentration Risk:** Just three accounts (`{top1['customer']}`, `{top2['customer']}`, `{top3['customer']}`) generate `{a['top3_concentration_pct']:.1f}%` of total sales. Losing one account would cut quarterly revenue sharply.",
        f"3. **Finding 3 — Product Dependency:** `Rice 25kg` alone accounts for `{rice_share:.1f}%` of Q3 wholesale revenue.",
        "",
        "## Page 3: Visual Analysis",
        "",
        "1. Monthly & County Trajectory: [`../charts/chart1_monthly_county_revenue.png`](../charts/chart1_monthly_county_revenue.png)",
        "2. Top-3 Revenue Concentration: [`../charts/chart2_customer_concentration.png`](../charts/chart2_customer_concentration.png)",
        "3. Customer Retention & SKU Mix: [`../charts/chart3_retention_product_mix.png`](../charts/chart3_retention_product_mix.png)",
        "",
        "## Page 4: Prioritized Recommendations (Ranked by Impact)",
        "",
        "1. **Protect Top-3 Key Accounts With Quarterly Rebates (Owner: Sales Director · Week 1):** Lock `{top1['customer']}`, `{top2['customer']}`, and `{top3['customer']}` onto 90-day supply agreements with 2% volume rebates so `{a['top3_concentration_pct']:.1f}%` of revenue stays insulated.",
        "2. **Cross-Sell Cooking Oil 5L Into Mid-Tier Accounts (Owner: Regional Reps · Week 2–4):** Bundle `Cooking Oil 5L` alongside `Rice 25kg` orders for mid-tier Nairobi and Nakuru buyers to diversify concentration below `45%`.",
        "3. **Enforce Mandatory Fields at Order Entry (Owner: Operations Lead · Immediate):** Make `county` and positive numeric `revenue` required in POS/sheet templates to eliminate the 2% invalid-row leakage seen in raw exports.",
        "",
    ])
    REPORT_MD.write_text(md, encoding="utf-8")

    c1_uri, c2_uri, c3_uri = _b64(CHART1), _b64(CHART2), _b64(CHART3)
    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Business Analysis Report — Otieno Wholesale Supplies</title>
<style>
  body {{ font-family: 'Inter', 'Segoe UI', Arial, sans-serif; background: #F1F5F9; color: #0F172A; margin: 0; padding: 28px 20px; }}
  .wrap {{ max-width: 960px; margin: 0 auto; display: flex; flex-direction: column; gap: 24px; }}
  .page {{ background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 30px 34px; box-shadow: 0 4px 16px rgba(15,23,42,0.06); }}
  .p-tag {{ font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: #059669; margin-bottom: 4px; }}
  h1, h2 {{ margin: 0 0 12px 0; color: #0F172A; }}
  p, li {{ font-size: 14px; line-height: 1.65; color: #334155; }}
  table {{ width: 100%; border-collapse: collapse; margin: 14px 0; font-size: 13.5px; }}
  th {{ background: #0F172A; color: #FFFFFF; text-align: left; padding: 10px 12px; }}
  td {{ padding: 10px 12px; border-bottom: 1px solid #E2E8F0; }}
  img {{ width: 100%; border: 1px solid #E2E8F0; border-radius: 8px; margin: 10px 0 16px 0; }}
  @media print {{ body {{ background: #FFFFFF; padding: 0; }} .page {{ box-shadow: none; page-break-after: always; }} }}
</style>
</head>
<body>
<div class="wrap">
  <div class="page">
    <div class="p-tag">Page 1 of 4 · Context &amp; Data Quality</div>
    <h1>Otieno Wholesale Supplies — Q3 2026 Business Analysis Report</h1>
    <p><strong>Business Scope:</strong> Q3 2026 (Jul 1 – Sep 30) wholesale performance across Nairobi, Mombasa, Eldoret, Nakuru, and Kisumu.</p>
    <p><strong>Data Cleaning Summary:</strong> Loaded <strong>{a['audit']['raw_rows']}</strong> raw order rows, standardized mixed county labels (<code>NRB</code>, <code>NAIROBI</code>) and currency strings (<code>KES 45,000</code>), and quarantined <strong>{a['audit']['dropped_rows']}</strong> unanalyzable rows (blank revenue, missing county, zero/negative voids), leaving <strong>{a['audit']['clean_rows']}</strong> clean records totaling <strong>KES {a['total_rev']:,.0f}</strong>.</p>
  </div>
  <div class="page">
    <div class="p-tag">Page 2 of 4 · Findings &amp; Actionable KPIs</div>
    <h2>KPI Scorecard &amp; Executive Findings</h2>
    <table>
      <tr><th>KPI</th><th>Q3 Result</th><th>Why It Matters</th></tr>
      <tr><td>Sep vs. Aug Revenue Growth</td><td><strong>{a['sep_vs_aug_pct']:+.1f}%</strong> (KES {a['sep_rev']:,.0f} vs KES {a['aug_rev']:,.0f})</td><td>Confirms Q3 expansion ({a['jul_to_sep_pct']:+.1f}% Jul to Sep)</td></tr>
      <tr><td>Customer Retention Rate</td><td><strong>{a['retention_rate_pct']:.1f}%</strong> ({a['reordered_customers']}/{a['total_customers']} accounts)</td><td>Measures multi-month wholesale reorder stickiness</td></tr>
      <tr><td>Top-3 Revenue Concentration</td><td><strong>{a['top3_concentration_pct']:.1f}%</strong> (KES {a['top3_rev']:,.0f})</td><td>Flags key-account dependency risk across top buyers</td></tr>
    </table>
    <ul>
      <li><strong>Regional Driver:</strong> {a['top_county']} generated KES {a['top_county_rev']:,.0f}, anchoring Q3 expansion.</li>
      <li><strong>Concentration Risk:</strong> {top1['customer']}, {top2['customer']}, and {top3['customer']} generate {a['top3_concentration_pct']:.1f}% of revenue.</li>
      <li><strong>SKU Dominance:</strong> Rice 25kg drives {rice_share:.1f}% of wholesale revenue across all five counties.</li>
    </ul>
  </div>
  <div class="page">
    <div class="p-tag">Page 3 of 4 · Visual Evidence</div>
    <h2>Charts Answering Key Business Questions</h2>
    <img src="{c1_uri}" alt="Monthly and County Revenue">
    <img src="{c2_uri}" alt="Customer Revenue Concentration">
    <img src="{c3_uri}" alt="Retention and Product Mix">
  </div>
  <div class="page">
    <div class="p-tag">Page 4 of 4 · Ranked Recommendations</div>
    <h2>Three Actions Ranked by Business Impact</h2>
    <ol>
      <li><strong>Lock Top-3 Key Accounts With 90-Day Volume Agreements (Week 1 · Sales Director):</strong> Protect KES {a['top3_rev']:,.0f} ({a['top3_concentration_pct']:.1f}% of revenue) via tiered quarterly rebates.</li>
      <li><strong>Expand Mid-Tier Basket Size With Oil + Rice Bundles (Weeks 2–4 · Regional Reps):</strong> Grow Nairobi and Nakuru mid-tier accounts to reduce top-3 dependency below 45%.</li>
      <li><strong>Enforce Schema Validation at POS/Sheet Entry (Immediate · Operations):</strong> Block blank counties and negative/zero rows upstream before monthly reporting.</li>
    </ol>
  </div>
</div>
</body>
</html>
"""
    REPORT_HTML.write_text(html_doc, encoding="utf-8")


def build_5slide_presentation(analysis: dict) -> None:
    """Create the 5-slide executive summary presentation matching Day 30 Step 5."""
    PRES_DIR.mkdir(parents=True, exist_ok=True)
    a = analysis
    c1_uri, c2_uri, c3_uri = _b64(CHART1), _b64(CHART2), _b64(CHART3)

    deck = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Otieno Wholesale Supplies — 5-Slide Executive Presentation</title>
<style>
  body {{ font-family: 'Inter', 'Segoe UI', Arial, sans-serif; background: #0F172A; color: #0F172A; margin: 0; padding: 28px 20px; }}
  .deck {{ max-width: 1000px; margin: 0 auto; display: flex; flex-direction: column; gap: 24px; }}
  .slide {{ background: #FFFFFF; border-radius: 14px; padding: 30px 34px; box-shadow: 0 12px 30px rgba(0,0,0,0.28); }}
  .s-tag {{ display: inline-block; background: #0F172A; color: #FFFFFF; font-size: 11px; font-weight: 700; padding: 4px 10px; border-radius: 999px; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 10px; }}
  h2 {{ margin: 0 0 10px 0; font-size: 22px; }}
  .hook {{ background: #ECFDF5; border-left: 4px solid #059669; padding: 12px 16px; border-radius: 0 8px 8px 0; font-size: 15px; font-weight: 600; color: #065F46; margin: 10px 0; }}
  .kpi-row {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 12px; }}
  .kpi {{ background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 10px; padding: 16px; }}
  .kpi .lbl {{ font-size: 12px; font-weight: 600; color: #64748B; }}
  .kpi .val {{ font-size: 24px; font-weight: 800; color: #0F172A; margin: 6px 0; }}
  .kpi .sub {{ font-size: 12.5px; color: #059669; font-weight: 600; }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
  img {{ width: 100%; border: 1px solid #E2E8F0; border-radius: 8px; }}
  .rec-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 12px; }}
  .rec {{ background: #F8FAFC; border: 1px solid #E2E8F0; border-top: 3px solid #059669; border-radius: 10px; padding: 16px; font-size: 13.5px; line-height: 1.55; }}
</style>
</head>
<body>
<div class="deck">
  <section class="slide">
    <span class="s-tag">Slide 1 · Headline Hook</span>
    <h2>Otieno Wholesale Supplies: Q3 2026 Performance Review</h2>
    <div class="hook">Revenue surged {a['jul_to_sep_pct']:+.1f}% from July to September (KES {a['total_rev']:,.0f} total across {a['total_orders']} clean orders), but {a['top3_concentration_pct']:.1f}% of sales depend on just three key accounts.</div>
  </section>

  <section class="slide">
    <span class="s-tag">Slide 2 · Core KPI Scorecard</span>
    <h2>Actionable Q3 KPIs vs. Baseline</h2>
    <div class="kpi-row">
      <div class="kpi"><div class="lbl">Sep vs. Aug Growth</div><div class="val">{a['sep_vs_aug_pct']:+.1f}%</div><div class="sub">KES {a['sep_rev']:,.0f} vs KES {a['aug_rev']:,.0f}</div></div>
      <div class="kpi"><div class="lbl">Customer Retention</div><div class="val">{a['retention_rate_pct']:.1f}%</div><div class="sub">{a['reordered_customers']} of {a['total_customers']} accounts reordered</div></div>
      <div class="kpi"><div class="lbl">Top-3 Concentration</div><div class="val">{a['top3_concentration_pct']:.1f}%</div><div class="sub">KES {a['top3_rev']:,.0f} across top 3 buyers</div></div>
    </div>
  </section>

  <section class="slide">
    <span class="s-tag">Slide 3 · Primary Story Chart</span>
    <h2>Monthly Acceleration Led by {a['top_county']}</h2>
    <img src="{c1_uri}" alt="Monthly and County Revenue">
  </section>

  <section class="slide">
    <span class="s-tag">Slide 4 · Supporting Findings</span>
    <h2>Key-Account Concentration &amp; SKU Retention Breakdown</h2>
    <div class="grid-2">
      <img src="{c2_uri}" alt="Top Accounts Concentration">
      <img src="{c3_uri}" alt="Retention and Product Mix">
    </div>
  </section>

  <section class="slide">
    <span class="s-tag">Slide 5 · Impact-Ranked Recommendations</span>
    <h2>Three Actions to Lock In Growth &amp; Cut Risk</h2>
    <div class="rec-grid">
      <div class="rec"><strong>1. Lock Top-3 Key Accounts</strong><br>Sign 90-day supply agreements with 2% volume rebates (Week 1 · Sales Director).</div>
      <div class="rec"><strong>2. Bundle Oil + Rice for Mid-Tier</strong><br>Raise mid-tier order size in Nairobi and Nakuru to drop concentration below 45% (Weeks 2–4).</div>
      <div class="rec"><strong>3. Clean POS Order Entry</strong><br>Block missing counties and negative voids upstream to stop data leakage (Immediate · Ops).</div>
    </div>
  </section>
</div>
</body>
</html>
"""
    DECK_HTML.write_text(deck, encoding="utf-8")


def build_excel_summary(clean_df: pd.DataFrame, analysis: dict) -> None:
    """Export formatted 3-sheet Excel workbook with embedded county revenue chart."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    wb = Workbook()

    ws_kpi = wb.active
    ws_kpi.title = "Executive KPIs"
    kpi_rows = pd.DataFrame([
        {"Metric": "Total Clean Q3 Revenue (KES)", "Value": round(analysis["total_rev"], 0)},
        {"Metric": "Clean Orders Processed", "Value": analysis["total_orders"]},
        {"Metric": "Sep vs. Aug Growth (%)", "Value": round(analysis["sep_vs_aug_pct"], 1)},
        {"Metric": "Jul to Sep Growth (%)", "Value": round(analysis["jul_to_sep_pct"], 1)},
        {"Metric": "Customer Retention Rate (%)", "Value": round(analysis["retention_rate_pct"], 1)},
        {"Metric": "Top-3 Account Concentration (%)", "Value": round(analysis["top3_concentration_pct"], 1)},
    ])
    for r in dataframe_to_rows(kpi_rows, index=False, header=True):
        ws_kpi.append(r)

    ws_county = wb.create_sheet("County Summary")
    for r in dataframe_to_rows(analysis["county_rev"], index=False, header=True):
        ws_county.append(r)

    chart = BarChart()
    chart.type = "col"
    chart.title = "Q3 Revenue by County (KES)"
    chart.legend = None
    data_ref = Reference(ws_county, min_col=3, min_row=1, max_row=ws_county.max_row)
    cats_ref = Reference(ws_county, min_col=1, min_row=2, max_row=ws_county.max_row)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    ws_county.add_chart(chart, "F2")

    ws_orders = wb.create_sheet("Cleaned Q3 Orders")
    for r in dataframe_to_rows(clean_df, index=False, header=True):
        ws_orders.append(r)

    fill = PatternFill("solid", fgColor="0F172A")
    font = Font(bold=True, color="FFFFFF")
    for ws in (ws_kpi, ws_county, ws_orders):
        for cell in ws[1]:
            cell.fill = fill
            cell.font = font
        ws.freeze_panes = "A2"
        for col in ws.columns:
            max_len = max(len(str(c.value or "")) for c in col)
            ws.column_dimensions[get_column_letter(col[0].column)].width = max(max_len + 4, 14)

    wb.save(WORKBOOK_XLSX)


def main() -> None:
    """Run full Day 30 business analysis pipeline and generate all client deliverables."""
    if not RAW_CSV.exists():
        generate_raw_wholesale_data(RAW_CSV)

    clean_df, audit = load_and_clean(RAW_CSV)
    analysis = compute_analysis(clean_df, audit)
    build_charts(analysis)
    build_4page_reports(analysis)
    build_5slide_presentation(analysis)
    build_excel_summary(clean_df, analysis)

    print(f"Raw -> Clean Rows   : {audit['raw_rows']} -> {audit['clean_rows']} ({audit['dropped_rows']} dropped)")
    print(f"Total Q3 Revenue    : KES {analysis['total_rev']:,.0f}")
    print(f"Sep vs Aug Growth   : {analysis['sep_vs_aug_pct']:+.1f}% (Jul->Sep: {analysis['jul_to_sep_pct']:+.1f}%)")
    print(f"Customer Retention  : {analysis['retention_rate_pct']:.1f}% ({analysis['reordered_customers']}/{analysis['total_customers']} accounts)")
    print(f"Top-3 Concentration : {analysis['top3_concentration_pct']:.1f}% (KES {analysis['top3_rev']:,.0f})")
    print(f"Top County          : {analysis['top_county']} (KES {analysis['top_county_rev']:,.0f})")
    print("\nTop 5 Customers:")
    print(analysis["cust_rev"].head(5).to_string(index=False))
    print(f"\nSaved 4-page Report : {REPORT_HTML}")
    print(f"Saved 5-slide Deck  : {DECK_HTML}")
    print(f"Saved Excel Summary : {WORKBOOK_XLSX}")


if __name__ == "__main__":
    main()
