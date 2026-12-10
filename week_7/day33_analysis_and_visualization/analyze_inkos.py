"""Day 33 analysis, customer-risk sizing, Excel export, and 3 finding-led charts for inkOS."""

from __future__ import annotations

import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DAY32_CLEAN_CSV = (
    BASE_DIR.parent / "day32_data_acquisition_and_cleaning" / "data" / "clean" / "orders_clean.csv"
)
DATA_DIR = BASE_DIR / "data"
LOCAL_CLEAN_CSV = DATA_DIR / "orders_clean.csv"
CHARTS_DIR = BASE_DIR / "charts"
OUTPUT_DIR = BASE_DIR / "output"
AT_RISK_XLSX = OUTPUT_DIR / "at_risk_customers.xlsx"

CHART1_PNG = CHARTS_DIR / "finding1_lapsed_churn_risk.png"
CHART2_PNG = CHARTS_DIR / "finding2_service_margin_mix.png"
CHART3_PNG = CHARTS_DIR / "finding3_funnel_leak_and_rep_roi.png"

KES_FMT = FuncFormatter(lambda x, _: f"KES {int(round(x)):,}")


def load_clean_orders() -> pd.DataFrame:
    """Sync Day 32 clean CSV locally for self-contained execution and load it."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if DAY32_CLEAN_CSV.exists():
        shutil.copy2(DAY32_CLEAN_CSV, LOCAL_CLEAN_CSV)
    if not LOCAL_CLEAN_CSV.exists():
        raise FileNotFoundError(f"Missing clean dataset at {LOCAL_CLEAN_CSV}")

    df = pd.read_csv(LOCAL_CLEAN_CSV)
    df["created_at"] = pd.to_datetime(df["created_at"])
    return df


def classify_customers(realized: pd.DataFrame) -> pd.DataFrame:
    """
    Apply explicit customer retention definitions before aggregation:
      - Lapsed         : >=1 realized order in 2026-08 AND 0 realized orders in 2026-09
      - Declining      : >=1 realized order in 2026-08 AND 0 < Sep spend < 50% of Aug spend
      - Active         : >=1 realized order in 2026-08 AND Sep spend >= 50% of Aug spend
      - New (Sep Only) : 0 realized orders in 2026-08 AND >=1 realized order in 2026-09
    """
    aug = (
        realized[realized["order_month"] == "2026-08"]
        .groupby("customer_phone", as_index=False)
        .agg(aug_orders=("order_id", "count"), aug_revenue_kes=("revenue_kes", "sum"))
    )
    sep = (
        realized[realized["order_month"] == "2026-09"]
        .groupby("customer_phone", as_index=False)
        .agg(sep_orders=("order_id", "count"), sep_revenue_kes=("revenue_kes", "sum"))
    )
    profile = (
        realized.sort_values("created_at")
        .groupby("customer_phone", as_index=False)
        .agg(
            customer_name=("customer_name", "last"),
            course=("course", "last"),
            zone=("zone", "last"),
            rep_referral=("rep_referral", "last"),
            total_orders=("order_id", "count"),
            total_revenue_kes=("revenue_kes", "sum"),
            total_margin_kes=("gross_margin_kes", "sum"),
            last_order_date=("order_date", "max"),
        )
    )

    cust = profile.merge(aug, on="customer_phone", how="left").merge(sep, on="customer_phone", how="left")
    for col in ("aug_orders", "aug_revenue_kes", "sep_orders", "sep_revenue_kes"):
        cust[col] = cust[col].fillna(0)
    cust["aug_orders"] = cust["aug_orders"].astype(int)
    cust["sep_orders"] = cust["sep_orders"].astype(int)

    def _segment(row: pd.Series) -> str:
        if row["aug_orders"] > 0 and row["sep_orders"] == 0:
            return "Lapsed"
        if row["aug_orders"] > 0 and row["sep_revenue_kes"] < 0.5 * row["aug_revenue_kes"]:
            return "Declining"
        if row["aug_orders"] > 0:
            return "Active"
        return "New (Sep Only)"

    cust["risk_segment"] = cust.apply(_segment, axis=1)
    cust["rev_change_kes"] = (cust["sep_revenue_kes"] - cust["aug_revenue_kes"]).round(2)
    cust["is_repeat_buyer"] = cust["total_orders"] >= 2
    return cust


def export_at_risk_workbook(cust: pd.DataFrame) -> pd.DataFrame:
    """Export prioritized Lapsed + Declining call list to output/at_risk_customers.xlsx."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    at_risk = (
        cust[cust["risk_segment"].isin(["Lapsed", "Declining"])]
        .sort_values(["aug_revenue_kes", "aug_orders"], ascending=[False, False])
        .copy()
    )

    def _action(row: pd.Series) -> str:
        if row["risk_segment"] == "Lapsed" and row["aug_orders"] >= 2:
            return "Priority WhatsApp win-back (multi-order regular lost)"
        if row["risk_segment"] == "Lapsed":
            return "Send 10% duplex/CV promo reminder"
        return "Rep check-in: >50% spend drop in Sep"

    at_risk["recommended_action"] = at_risk.apply(_action, axis=1)

    export_cols = [
        "customer_phone",
        "customer_name",
        "course",
        "zone",
        "rep_referral",
        "risk_segment",
        "aug_orders",
        "aug_revenue_kes",
        "sep_orders",
        "sep_revenue_kes",
        "rev_change_kes",
        "last_order_date",
        "recommended_action",
    ]
    out_df = at_risk[export_cols]

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "At-Risk Follow-up"

    header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")

    headers = [
        "Phone (Masked)",
        "Customer Name",
        "Course",
        "Zone",
        "Rep / Channel",
        "Risk Segment",
        "Aug Orders",
        "Aug Spend (KES)",
        "Sep Orders",
        "Sep Spend (KES)",
        "Change (KES)",
        "Last Order Date",
        "Recommended Action",
    ]
    for c_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=c_idx, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    lapsed_fill = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
    declining_fill = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")

    for r_idx, (_, row) in enumerate(out_df.iterrows(), start=2):
        vals = [row[c] for c in export_cols]
        for c_idx, val in enumerate(vals, start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=val)
            if c_idx in (8, 10, 11):
                cell.number_format = "#,##0"
            if c_idx == 6:
                cell.fill = lapsed_fill if val == "Lapsed" else declining_fill
                cell.font = Font(bold=True)

    ws.freeze_panes = "A2"
    widths = [16, 19, 15, 13, 14, 13, 11, 16, 11, 16, 14, 15, 44]
    for idx, w in enumerate(widths, start=1):
        col_letter = openpyxl.utils.get_column_letter(idx)
        ws.column_dimensions[col_letter].width = w

    # Second tab: Segment Summary
    sum_ws = wb.create_sheet(title="Segment Summary")
    seg_summary = (
        cust.groupby("risk_segment", as_index=False)
        .agg(
            customers=("customer_phone", "count"),
            aug_revenue_kes=("aug_revenue_kes", "sum"),
            sep_revenue_kes=("sep_revenue_kes", "sum"),
            total_revenue_kes=("total_revenue_kes", "sum"),
        )
        .sort_values("aug_revenue_kes", ascending=False)
    )
    sum_headers = ["Risk Segment", "Customers", "Aug Revenue (KES)", "Sep Revenue (KES)", "2-Month Revenue (KES)"]
    for c_idx, h in enumerate(sum_headers, start=1):
        cell = sum_ws.cell(row=1, column=c_idx, value=h)
        cell.fill = header_fill
        cell.font = header_font
    for r_idx, (_, row) in enumerate(seg_summary.iterrows(), start=2):
        vals = [
            row["risk_segment"],
            int(row["customers"]),
            float(row["aug_revenue_kes"]),
            float(row["sep_revenue_kes"]),
            float(row["total_revenue_kes"]),
        ]
        for c_idx, val in enumerate(vals, start=1):
            cell = sum_ws.cell(row=r_idx, column=c_idx, value=val)
            if c_idx >= 3:
                cell.number_format = "#,##0"
    for idx, w in enumerate([18, 12, 18, 18, 22], start=1):
        sum_ws.column_dimensions[openpyxl.utils.get_column_letter(idx)].width = w

    wb.save(AT_RISK_XLSX)
    return out_df


def make_chart1_headline_vs_churn(realized: pd.DataFrame, cust: pd.DataFrame) -> dict[str, float]:
    """Chart 1: Headline monthly revenue hides severe August churn masked by top-3 Sep accounts."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    aug_total = float(realized.loc[realized["order_month"] == "2026-08", "revenue_kes"].sum())
    sep_total = float(realized.loc[realized["order_month"] == "2026-09", "revenue_kes"].sum())
    pct_change = ((sep_total - aug_total) / aug_total) * 100.0

    # Identify top-3 accounts in September
    sep_by_cust = (
        realized[realized["order_month"] == "2026-09"]
        .groupby("customer_phone", as_index=False)["revenue_kes"]
        .sum()
        .sort_values("revenue_kes", ascending=False)
    )
    top3_phones = set(sep_by_cust.head(3)["customer_phone"])

    aug_top3 = float(
        realized[(realized["order_month"] == "2026-08") & (realized["customer_phone"].isin(top3_phones))]["revenue_kes"].sum()
    )
    sep_top3 = float(
        realized[(realized["order_month"] == "2026-09") & (realized["customer_phone"].isin(top3_phones))]["revenue_kes"].sum()
    )
    aug_rest = aug_total - aug_top3
    sep_rest = sep_total - sep_top3
    top3_sep_share = (sep_top3 / sep_total) * 100.0

    lapsed_aug_rev = float(cust.loc[cust["risk_segment"] == "Lapsed", "aug_revenue_kes"].sum())
    declining_drop = float(
        (cust.loc[cust["risk_segment"] == "Declining", "aug_revenue_kes"] - cust.loc[cust["risk_segment"] == "Declining", "sep_revenue_kes"]).sum()
    )

    plt.rcParams.update({"font.sans-serif": ["DejaVu Sans"], "axes.edgecolor": "#CBD5E1"})
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 5.4), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")

    # Left panel: Headline vs Top-3 vs Broad Base
    months = ["Aug 2026", "Sep 2026"]
    b_rest = ax1.bar(months, [aug_rest, sep_rest], width=0.46, color="#64748B", label="All Other Accounts")
    b_top3 = ax1.bar(months, [aug_top3, sep_top3], bottom=[aug_rest, sep_rest], width=0.46, color="#0EA5E9", label="Top-3 Sep Anchor Accounts")

    ax1.set_ylim(0, max(aug_total, sep_total) * 1.24)
    ax1.yaxis.set_major_formatter(KES_FMT)
    ax1.set_title("Monthly Realized Revenue: Broad Base vs. Top-3 Accounts", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    ax1.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="upper left", frameon=True, facecolor="#F8FAFC", edgecolor="#E2E8F0", fontsize=8.5)

    for i, tot in enumerate([aug_total, sep_total]):
        ax1.text(i, tot + max(aug_total, sep_total) * 0.03, f"Total: KES {tot:,.0f}", ha="center", fontsize=9.5, fontweight="bold", color="#0F172A")
    ax1.text(0, aug_rest / 2, f"KES {aug_rest:,.0f}", ha="center", va="center", color="#FFFFFF", fontsize=9, fontweight="bold")
    ax1.text(1, sep_rest / 2, f"KES {sep_rest:,.0f}", ha="center", va="center", color="#FFFFFF", fontsize=9, fontweight="bold")
    ax1.text(1, sep_rest + sep_top3 / 2, f"Top-3: KES {sep_top3:,.0f}\n({top3_sep_share:.1f}%)", ha="center", va="center", color="#FFFFFF", fontsize=8.5, fontweight="bold")

    # Right panel: August Cohort Revenue Shift
    seg_order = ["Lapsed", "Declining", "Active", "New (Sep Only)"]
    seg_df = (
        cust.groupby("risk_segment")[["aug_revenue_kes", "sep_revenue_kes"]]
        .sum()
        .reindex(seg_order)
        .fillna(0)
    )
    x = range(len(seg_order))
    w = 0.36
    ax2.bar([i - w / 2 for i in x], seg_df["aug_revenue_kes"], width=w, color="#94A3B8", label="Aug 2026")
    ax2.bar([i + w / 2 for i in x], seg_df["sep_revenue_kes"], width=w, color="#EF4444", label="Sep 2026")
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(seg_order, fontsize=9, color="#1E293B")
    max_seg = max(seg_df["aug_revenue_kes"].max(), seg_df["sep_revenue_kes"].max())
    ax2.set_ylim(0, max_seg * 1.24)
    ax2.yaxis.set_major_formatter(KES_FMT)
    ax2.set_title("Customer Cohort Trajectory (Aug to Sep 2026)", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    ax2.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="upper left", frameon=True, facecolor="#F8FAFC", edgecolor="#E2E8F0", fontsize=8.5)

    for i, seg in enumerate(seg_order):
        a_val = seg_df.loc[seg, "aug_revenue_kes"]
        s_val = seg_df.loc[seg, "sep_revenue_kes"]
        if a_val > 0:
            ax2.text(i - w / 2, a_val + max_seg * 0.025, f"{a_val:,.0f}", ha="center", fontsize=8, color="#334155", fontweight="bold")
        if s_val > 0:
            ax2.text(i + w / 2, s_val + max_seg * 0.025, f"{s_val:,.0f}", ha="center", fontsize=8, color="#991B1B", fontweight="bold")

    fig.suptitle(
        f"Headline Revenue Rose {pct_change:+.1f}%, Hiding KES {lapsed_aug_rev + declining_drop:,.0f} in Lapsed & Declining Risk Masked by Top-3 Accounts ({top3_sep_share:.0f}% of Sep)",
        fontsize=11.5,
        fontweight="bold",
        color="#0F172A",
        y=0.98,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(CHART1_PNG, dpi=300)
    plt.close(fig)

    return {
        "aug_total": aug_total,
        "sep_total": sep_total,
        "pct_change": pct_change,
        "top3_sep_rev": sep_top3,
        "top3_sep_share": top3_sep_share,
        "aug_rest": aug_rest,
        "sep_rest": sep_rest,
        "lapsed_aug_rev": lapsed_aug_rev,
        "declining_drop": declining_drop,
    }


def make_chart2_service_margins(realized: pd.DataFrame) -> pd.DataFrame:
    """Chart 2: High-margin Digital & Tax services punch far above their order share."""
    svc = (
        realized.groupby("service_line", as_index=False)
        .agg(
            orders=("order_id", "count"),
            revenue_kes=("revenue_kes", "sum"),
            gross_margin_kes=("gross_margin_kes", "sum"),
        )
        .sort_values("gross_margin_kes", ascending=True)
    )
    tot_orders = svc["orders"].sum()
    tot_margin = svc["gross_margin_kes"].sum()
    svc["order_share_pct"] = (svc["orders"] / tot_orders) * 100.0
    svc["margin_share_pct"] = (svc["gross_margin_kes"] / tot_margin) * 100.0
    svc["margin_pct"] = (svc["gross_margin_kes"] / svc["revenue_kes"]) * 100.0

    high_margin_svcs = svc[svc["service_line"].isin(["CV Design", "KRA Nil Returns", "eCitizen Passport"])]
    hm_order_share = high_margin_svcs["order_share_pct"].sum()
    hm_margin_share = high_margin_svcs["margin_share_pct"].sum()

    plt.rcParams.update({"font.sans-serif": ["DejaVu Sans"], "axes.edgecolor": "#CBD5E1"})
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 5.4), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")

    y = range(len(svc))
    colors = [
        "#10B981" if s in ("CV Design", "KRA Nil Returns", "eCitizen Passport") else "#64748B"
        for s in svc["service_line"]
    ]
    bars1 = ax1.barh(y, svc["gross_margin_kes"], color=colors, height=0.62)
    ax1.set_yticks(list(y))
    ax1.set_yticklabels(svc["service_line"], fontsize=9.5, color="#1E293B")
    ax1.set_xlim(0, svc["gross_margin_kes"].max() * 1.28)
    ax1.set_xticks([0, 4000, 8000, 12000])
    ax1.xaxis.set_major_formatter(KES_FMT)
    ax1.set_xlabel("Gross Profit (KES)", fontsize=9.5, color="#334155")
    ax1.set_title("Total Gross Profit Contribution by Service (KES)", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    ax1.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for bar, (_, row) in zip(bars1, svc.iterrows()):
        val = row["gross_margin_kes"]
        ax1.text(
            val + svc["gross_margin_kes"].max() * 0.02,
            bar.get_y() + bar.get_height() / 2,
            f"KES {val:,.0f} ({row['margin_pct']:.0f}%)",
            va="center",
            fontsize=8.5,
            fontweight="bold",
            color="#0F172A",
        )

    # Panel 2: Order Share % vs Profit Share %
    h = 0.36
    ax2.barh([i + h / 2 for i in y], svc["order_share_pct"], height=h, color="#94A3B8", label="Share of Orders (%)")
    ax2.barh([i - h / 2 for i in y], svc["margin_share_pct"], height=h, color="#0EA5E9", label="Share of Gross Profit (%)")
    ax2.set_yticks(list(y))
    ax2.set_yticklabels(["" for _ in svc["service_line"]])
    ax2.set_xlim(0, max(svc["order_share_pct"].max(), svc["margin_share_pct"].max()) * 1.24)
    ax2.set_xlabel("Percentage of Total (%)", fontsize=9.5, color="#334155")
    ax2.set_title("Order Volume Share vs. Gross Profit Share", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    ax2.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="lower right", frameon=True, facecolor="#F8FAFC", edgecolor="#E2E8F0", fontsize=8.5)
    for i, (_, row) in enumerate(svc.iterrows()):
        ax2.text(row["order_share_pct"] + 0.6, i + h / 2, f"{row['order_share_pct']:.1f}%", va="center", fontsize=8, color="#475569")
        ax2.text(row["margin_share_pct"] + 0.6, i - h / 2, f"{row['margin_share_pct']:.1f}%", va="center", fontsize=8, fontweight="bold", color="#0369A1")

    fig.suptitle(
        f"Digital & eCitizen Services Drive {hm_margin_share:.1f}% of Gross Profit From Just {hm_order_share:.1f}% of Orders",
        fontsize=12.0,
        fontweight="bold",
        color="#0F172A",
        y=0.98,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(CHART2_PNG, dpi=300)
    plt.close(fig)
    return svc


def make_chart3_funnel_and_zones(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Chart 3: Funnel leakage by zone + Rep referral revenue vs conversion."""
    non_ret = df[~df["is_return"]].copy()

    zone_df = (
        non_ret.groupby("zone", as_index=False)
        .agg(
            realized_kes=("revenue_kes", lambda s: s[non_ret.loc[s.index, "is_realized"]].sum()),
            leak_kes=("revenue_kes", lambda s: s[non_ret.loc[s.index, "is_funnel_leak"]].sum()),
            leak_orders=("is_funnel_leak", "sum"),
            total_orders=("order_id", "count"),
        )
        .sort_values("leak_kes", ascending=False)
    )
    zone_df["leak_rate_pct"] = (zone_df["leak_orders"] / zone_df["total_orders"]) * 100.0

    rep_df = (
        non_ret.groupby("rep_referral", as_index=False)
        .agg(
            realized_kes=("revenue_kes", lambda s: s[non_ret.loc[s.index, "is_realized"]].sum()),
            leak_kes=("revenue_kes", lambda s: s[non_ret.loc[s.index, "is_funnel_leak"]].sum()),
            realized_orders=("is_realized", "sum"),
            total_orders=("order_id", "count"),
        )
        .sort_values("realized_kes", ascending=False)
    )
    rep_df["conversion_pct"] = (rep_df["realized_orders"] / rep_df["total_orders"]) * 100.0

    tot_leak_kes = float(zone_df["leak_kes"].sum())
    top_leak_zone = zone_df.iloc[0]

    plt.rcParams.update({"font.sans-serif": ["DejaVu Sans"], "axes.edgecolor": "#CBD5E1"})
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 5.2), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")

    # Left panel: Uncollected Quoted/Cancelled Funnel Leak by Campus Zone
    bars1 = ax1.bar(zone_df["zone"], zone_df["leak_kes"], color=["#EF4444" if i == 0 else "#F59E0B" for i in range(len(zone_df))], width=0.52)
    ax1.set_ylim(0, zone_df["leak_kes"].max() * 1.25)
    ax1.yaxis.set_major_formatter(KES_FMT)
    ax1.set_title("Uncollected Quote & Cancel Leak by Zone", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    ax1.tick_params(axis="x", labelsize=9, colors="#1E293B")
    ax1.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for bar, (_, row) in zip(bars1, zone_df.iterrows()):
        val = row["leak_kes"]
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            val + zone_df["leak_kes"].max() * 0.03,
            f"KES {val:,.0f}\n({row['leak_rate_pct']:.1f}% drop)",
            ha="center",
            fontsize=8.5,
            fontweight="bold",
            color="#0F172A",
        )

    # Right panel: Realized Revenue & Conversion by Rep / Direct Channel
    bars2 = ax2.bar(rep_df["rep_referral"], rep_df["realized_kes"], color="#0EA5E9", width=0.5)
    ax2.set_ylim(0, rep_df["realized_kes"].max() * 1.22)
    ax2.yaxis.set_major_formatter(KES_FMT)
    ax2.set_title("Realized Revenue & Quote-to-Paid Conversion by Rep", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    ax2.tick_params(axis="x", labelsize=9, colors="#1E293B")
    ax2.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for bar, (_, row) in zip(bars2, rep_df.iterrows()):
        val = row["realized_kes"]
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            val + rep_df["realized_kes"].max() * 0.025,
            f"KES {val:,.0f}\n({row['conversion_pct']:.1f}% conv)",
            ha="center",
            fontsize=8.5,
            fontweight="bold",
            color="#0F172A",
        )

    fig.suptitle(
        f"KES {tot_leak_kes:,.0f} Stuck in Quoted/Cancelled Funnel, Led by {top_leak_zone['zone']} ({top_leak_zone['leak_rate_pct']:.1f}% Drop-Off)",
        fontsize=11.8,
        fontweight="bold",
        color="#0F172A",
        y=0.98,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(CHART3_PNG, dpi=300)
    plt.close(fig)
    return zone_df, rep_df


def main() -> None:
    """Run Day 33 deep-dive analysis, Excel risk export, and finding charts."""
    df = load_clean_orders()
    realized = df[df["is_realized"]].copy()
    returns = df[df["is_return"]].copy()

    cust = classify_customers(realized)
    at_risk_df = export_at_risk_workbook(cust)

    headline = make_chart1_headline_vs_churn(realized, cust)
    svc_df = make_chart2_service_margins(realized)
    zone_df, rep_df = make_chart3_funnel_and_zones(df)

    total_customers = len(cust)
    repeat_customers = int(cust["is_repeat_buyer"].sum())
    repeat_rate = (repeat_customers / total_customers) * 100.0

    seg_counts = cust["risk_segment"].value_counts().to_dict()
    total_realized_rev = float(realized["revenue_kes"].sum())
    total_realized_margin = float(realized["gross_margin_kes"].sum())
    overall_margin_pct = (total_realized_margin / total_realized_rev) * 100.0
    net_after_returns = total_realized_rev + float(returns["revenue_kes"].sum())

    print("=== DAY 33 INKLESSHQ JUJA (inkOS) ANALYSIS SUMMARY ===")
    print(f"  Realized orders (Aug-Sep)  : {len(realized)} orders | KES {total_realized_rev:,.2f}")
    print(f"  Reprint returns (4 rows)   : KES {returns['revenue_kes'].sum():,.2f} -> Net: KES {net_after_returns:,.2f}")
    print(f"  Realized gross profit      : KES {total_realized_margin:,.2f} ({overall_margin_pct:.1f}% margin)")
    print(f"  Aug vs Sep revenue         : KES {headline['aug_total']:,.2f} -> KES {headline['sep_total']:,.2f} ({headline['pct_change']:+.1f}%)")
    print(f"  Non-Top3 base revenue      : KES {headline['aug_rest']:,.2f} -> KES {headline['sep_rest']:,.2f}")
    print(f"  Top-3 Sep concentration    : KES {headline['top3_sep_rev']:,.2f} ({headline['top3_sep_share']:.1f}% of Sep)")
    print(f"  Distinct realized customers: {total_customers} | Repeat (>=2 orders): {repeat_customers} ({repeat_rate:.1f}% vs 40% benchmark)")
    print(f"  Customer segments          : {seg_counts}")
    print(f"  Lapsed Aug revenue at risk : KES {headline['lapsed_aug_rev']:,.2f}")
    print(f"  Declining spend drop       : KES {headline['declining_drop']:,.2f}")
    print(f"  At-risk accounts exported  : {len(at_risk_df)} rows -> {AT_RISK_XLSX}")

    print("\n--- Service Margin Breakdown ---")
    print(svc_df[["service_line", "orders", "revenue_kes", "gross_margin_kes", "margin_pct", "order_share_pct", "margin_share_pct"]].round(1).to_string(index=False))

    print("\n--- Funnel Leak by Zone ---")
    print(zone_df.round(1).to_string(index=False))

    print("\n--- Rep / Direct Conversion ---")
    print(rep_df.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
