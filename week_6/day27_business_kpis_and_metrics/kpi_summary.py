"""Day 27: Business KPIs and Metrics executive scorecard builder.

Generates a deterministic 3-month multi-outlet Kenyan SME transaction dataset,
computes Monthly Revenue, Revenue Growth Rate, Customer Churn Rate, and Average
Order Value (AOV), renders a color-coded pandas Styler HTML report (green=improved,
red=declined, no neutral grey), and exports a 300 DPI Matplotlib KPI dashboard.
"""

from pathlib import Path
import html
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CHARTS_DIR = BASE_DIR / "charts"

ORDERS_CSV = DATA_DIR / "retail_outlet_orders.csv"
KPI_CSV = DATA_DIR / "kpi_summary_table.csv"
HTML_REPORT = BASE_DIR / "kpi_executive_summary.html"
CHART_PATH = CHARTS_DIR / "kpi_scorecard_dashboard.png"


def generate_sample_orders(target_path: Path = ORDERS_CSV) -> Path:
    """Create deterministic 3-month (Sep-Nov 2026) multi-outlet order history."""
    target_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(27)

    outlets = ["Nakuru", "Nairobi", "Eldoret"]
    # 70 core B2B/repeat customers + seasonal walk-ins
    core_customers = [f"CUST-{i:03d}" for i in range(1, 71)]

    rows: list[dict] = []
    order_seq = 2001

    # Sep 2026: 60 active customers, ~175 orders, base AOV ~3,200
    sep_custs = core_customers[:60]
    for _ in range(175):
        cust = str(rng.choice(sep_custs))
        outlet = str(rng.choice(outlets, p=[0.30, 0.45, 0.25]))
        day = int(rng.integers(1, 31))
        amt = float(np.round(rng.normal(3220, 680), -1))
        rows.append({
            "order_id": f"ORD-{order_seq}",
            "order_date": f"2026-09-{day:02d}",
            "month": "2026-09",
            "customer_id": cust,
            "outlet": outlet,
            "order_value_kes": max(amt, 900.0),
        })
        order_seq += 1

    # Oct 2026: 4 from Sep churn (56 retained) + 9 new = 65 active, ~195 orders, AOV ~3,380
    oct_custs = core_customers[:56] + core_customers[60:69]
    for _ in range(195):
        cust = str(rng.choice(oct_custs))
        outlet = str(rng.choice(outlets, p=[0.34, 0.43, 0.23]))
        day = int(rng.integers(1, 32))
        amt = float(np.round(rng.normal(3380, 720), -1))
        rows.append({
            "order_id": f"ORD-{order_seq}",
            "order_date": f"2026-10-{day:02d}",
            "month": "2026-10",
            "customer_id": cust,
            "outlet": outlet,
            "order_value_kes": max(amt, 950.0),
        })
        order_seq += 1

    # Nov 2026: 7 from Oct churn (58 retained) + 13 new = 71 active, ~220 orders, Nakuru bundle promo lifts AOV ~3,620
    nov_custs = oct_custs[:58] + [f"CUST-{i:03d}" for i in range(71, 84)]
    for _ in range(220):
        cust = str(rng.choice(nov_custs))
        outlet = str(rng.choice(outlets, p=[0.42, 0.38, 0.20]))
        day = int(rng.integers(1, 31))
        base = 3850 if outlet == "Nakuru" else 3480
        amt = float(np.round(rng.normal(base, 740), -1))
        rows.append({
            "order_id": f"ORD-{order_seq}",
            "order_date": f"2026-11-{day:02d}",
            "month": "2026-11",
            "customer_id": cust,
            "outlet": outlet,
            "order_value_kes": max(amt, 1000.0),
        })
        order_seq += 1

    df = pd.DataFrame(rows).sort_values(["order_date", "order_id"]).reset_index(drop=True)
    df.to_csv(target_path, index=False)
    return target_path


def compute_monthly_metrics(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Calculate Revenue, MoM Growth, Customer Churn Rate, and AOV across Sep-Nov."""
    monthly = (
        df.groupby("month", as_index=False)
        .agg(
            revenue_kes=("order_value_kes", "sum"),
            orders=("order_id", "count"),
            active_customers=("customer_id", "nunique"),
            aov_kes=("order_value_kes", "mean"),
        )
        .sort_values("month")
        .reset_index(drop=True)
    )
    monthly["mom_growth_pct"] = monthly["revenue_kes"].pct_change() * 100.0

    # Cohort-style monthly churn: % of month(t-1) buyers absent in month(t)
    months = monthly["month"].tolist()
    churn_rates: list[float] = [float("nan")]
    for idx in range(1, len(months)):
        prev_set = set(df.loc[df["month"] == months[idx - 1], "customer_id"])
        curr_set = set(df.loc[df["month"] == months[idx], "customer_id"])
        churned = len(prev_set - curr_set)
        rate = (churned / len(prev_set) * 100.0) if prev_set else 0.0
        churn_rates.append(rate)
    monthly["churn_rate_pct"] = churn_rates

    # Nov (current) vs Oct (prior)
    sep, oct_row, nov = monthly.iloc[0], monthly.iloc[1], monthly.iloc[2]

    rev_curr, rev_prev = float(nov["revenue_kes"]), float(oct_row["revenue_kes"])
    rev_pct = (rev_curr - rev_prev) / rev_prev * 100.0

    growth_curr = float(nov["mom_growth_pct"])
    growth_prev = float(oct_row["mom_growth_pct"])
    growth_pp = growth_curr - growth_prev

    churn_curr = float(nov["churn_rate_pct"])
    churn_prev = float(oct_row["churn_rate_pct"])
    churn_pp = churn_curr - churn_prev  # Positive delta in churn means worsening

    aov_curr, aov_prev = float(nov["aov_kes"]), float(oct_row["aov_kes"])
    aov_diff = aov_curr - aov_prev
    aov_pct = aov_diff / aov_prev * 100.0

    # Identify outlet driving Nov revenue growth
    outlet_rev = df.pivot_table(index="outlet", columns="month", values="order_value_kes", aggfunc="sum", fill_value=0.0)
    outlet_rev["nov_vs_oct_kes"] = outlet_rev["2026-11"] - outlet_rev["2026-10"]
    top_growth_outlet = str(outlet_rev["nov_vs_oct_kes"].idxmax())
    top_growth_val = float(outlet_rev["nov_vs_oct_kes"].max())

    kpi_rows = [
        {
            "KPI": "Monthly Revenue",
            "Current (Nov 2026)": f"KES {rev_curr:,.0f}",
            "Prior (Oct 2026)": f"KES {rev_prev:,.0f}",
            "Change Label": f"{rev_pct:+.1f}% MoM",
            "perf_score": 1.0 if rev_pct >= 0 else -1.0,
            "Plain-Language Takeaway": (
                f"Revenue rose {rev_pct:.1f}% MoM (+KES {rev_curr - rev_prev:,.0f}), led by "
                f"{top_growth_outlet} (+KES {top_growth_val:,.0f})."
            ),
        },
        {
            "KPI": "Revenue Growth Rate",
            "Current (Nov 2026)": f"{growth_curr:.1f}%",
            "Prior (Oct 2026)": f"{growth_prev:.1f}%",
            "Change Label": f"{growth_pp:+.1f} pp",
            "perf_score": 1.0 if growth_pp >= 0 else -1.0,
            "Plain-Language Takeaway": (
                f"Sales pace {'accelerated' if growth_pp >= 0 else 'slowed'} from {growth_prev:.1f}% "
                f"in Oct to {growth_curr:.1f}% in Nov ({growth_pp:+.1f} percentage points)."
            ),
        },
        {
            "KPI": "Customer Churn Rate",
            "Current (Nov 2026)": f"{churn_curr:.1f}%",
            "Prior (Oct 2026)": f"{churn_prev:.1f}%",
            "Change Label": f"{churn_pp:+.1f} pp",
            "perf_score": -1.0 if churn_pp > 0 else 1.0,  # Inverse polarity: higher churn = decline
            "Plain-Language Takeaway": (
                f"Monthly churn ticked up to {churn_curr:.1f}% ({churn_pp:+.1f} pp vs Oct); "
                "worth proactive B2B follow-up before next restock cycle."
            ),
        },
        {
            "KPI": "Average Order Value (AOV)",
            "Current (Nov 2026)": f"KES {aov_curr:,.0f}",
            "Prior (Oct 2026)": f"KES {aov_prev:,.0f}",
            "Change Label": f"+KES {aov_diff:,.0f} ({aov_pct:+.1f}%)" if aov_diff >= 0 else f"-KES {abs(aov_diff):,.0f} ({aov_pct:+.1f}%)",
            "perf_score": 1.0 if aov_diff >= 0 else -1.0,
            "Plain-Language Takeaway": (
                f"Customers spent KES {aov_diff:,.0f} more per order on average ({aov_pct:+.1f}%), "
                f"reflecting larger {top_growth_outlet} bundle orders."
            ),
        },
    ]
    kpi_df = pd.DataFrame(kpi_rows)
    context = {
        "top_growth_outlet": top_growth_outlet,
        "top_growth_val": top_growth_val,
        "outlet_rev": outlet_rev,
        "sep_rev": float(sep["revenue_kes"]),
        "oct_rev": rev_prev,
        "nov_rev": rev_curr,
    }
    return monthly, kpi_df, context


def color_change(val: float) -> str:
    """Color code direction: green for improvement, red for decline (no neutral grey)."""
    if val > 0:
        return "color: #15803D; background-color: #ECFDF5; font-weight: 700;"
    return "color: #B91C1C; background-color: #FFF1F2; font-weight: 700;"


def build_html_scorecard(kpi_df: pd.DataFrame, context: dict) -> None:
    """Export a clean executive HTML scorecard with styled KPI table and plain-language brief."""
    display_df = kpi_df[["KPI", "Current (Nov 2026)", "Prior (Oct 2026)", "Change Label", "perf_score", "Plain-Language Takeaway"]].copy()
    display_df = display_df.rename(columns={"perf_score": "Direction"})

    def _fmt_dir(val: float) -> str:
        return "Improved" if val > 0 else "Declined"

    styled_table = (
        display_df.style
        .map(color_change, subset=["Direction"])
        .format({"Direction": _fmt_dir})
        .hide(axis="index")
        .set_table_attributes('class="kpi-table"')
    )
    table_html = styled_table.to_html()

    cards_html = []
    for _, row in kpi_df.iterrows():
        cls = "up" if row["perf_score"] > 0 else "down"
        cards_html.append(
            '<div class="card">'
            f'  <div class="c-label">{html.escape(row["KPI"])}</div>'
            f'  <div class="c-val">{html.escape(row["Current (Nov 2026)"])}</div>'
            f'  <div class="c-delta {cls}">{html.escape(row["Change Label"])} vs Oct</div>'
            '</div>'
        )

    summary_para = (
        f"Revenue grew to {kpi_df.loc[0, 'Current (Nov 2026)']} in November ({kpi_df.loc[0, 'Change Label']}), "
        f"driven primarily by {context['top_growth_outlet']} (+KES {context['top_growth_val']:,.0f} vs Oct). "
        f"Customer churn edged up to {kpi_df.loc[2, 'Current (Nov 2026)']} ({kpi_df.loc[2, 'Change Label']}), "
        f"worth monitoring with targeted follow-ups, while Average Order Value rose to {kpi_df.loc[3, 'Current (Nov 2026)']} "
        f"({kpi_df.loc[3, 'Change Label']})."
    )

    page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Executive Business KPI Scorecard — Nov 2026</title>
<style>
  body {{ font-family: 'Inter', 'Segoe UI', Arial, sans-serif; background: #F8FAFC; color: #0F172A; margin: 0; padding: 32px 24px; }}
  .wrap {{ max-width: 1020px; margin: 0 auto; }}
  .head {{ margin-bottom: 20px; border-bottom: 1px solid #E2E8F0; padding-bottom: 14px; }}
  .sub {{ font-size: 12px; text-transform: uppercase; letter-spacing: 0.08em; color: #64748B; font-weight: 700; }}
  h1 {{ margin: 4px 0 4px 0; font-size: 24px; color: #0F172A; }}
  .meta {{ font-size: 13px; color: #64748B; }}
  .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 18px; }}
  .card {{ background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 16px; }}
  .c-label {{ font-size: 12px; font-weight: 600; color: #64748B; margin-bottom: 6px; }}
  .c-val {{ font-size: 22px; font-weight: 700; color: #0F172A; margin-bottom: 6px; }}
  .c-delta {{ display: inline-block; font-size: 12px; font-weight: 700; padding: 2px 8px; border-radius: 999px; }}
  .up {{ background: #ECFDF5; color: #15803D; }}
  .down {{ background: #FFF1F2; color: #B91C1C; }}
  .brief {{ background: #FFFFFF; border: 1px solid #E2E8F0; border-left: 4px solid #059669; border-radius: 8px; padding: 14px 18px; margin-bottom: 20px; font-size: 14px; line-height: 1.6; }}
  .kpi-table {{ width: 100%; border-collapse: collapse; background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; overflow: hidden; font-size: 13.5px; }}
  .kpi-table th {{ background: #0F172A; color: #FFFFFF; text-align: left; padding: 11px 12px; font-weight: 600; }}
  .kpi-table td {{ padding: 11px 12px; border-bottom: 1px solid #F1F5F9; vertical-align: top; }}
</style>
</head>
<body>
  <div class="wrap">
    <div class="head">
      <div class="sub">Week 6 · Day 27 · Executive KPI Briefing</div>
      <h1>Multi-Outlet Business KPI Scorecard</h1>
      <div class="meta">Period: November 2026 vs. October 2026 (Baseline: September 2026)</div>
    </div>
    <div class="grid">{"".join(cards_html)}</div>
    <div class="brief"><strong>Manager Summary:</strong> {html.escape(summary_para)}</div>
    {table_html}
  </div>
</body>
</html>
"""
    HTML_REPORT.write_text(page_html, encoding="utf-8")


def build_kpi_chart(monthly: pd.DataFrame, outlet_rev: pd.DataFrame) -> None:
    """Save a 300 DPI dual-panel Matplotlib chart showing revenue trajectory and outlet drivers."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.sans-serif": "DejaVu Sans", "axes.edgecolor": "#CBD5E1"})

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")

    # Left panel: Monthly Revenue bars + AOV overlay
    months_lbl = ["Sep 2026", "Oct 2026", "Nov 2026"]
    revs = monthly["revenue_kes"].tolist()
    aovs = monthly["aov_kes"].tolist()

    bars = ax1.bar(months_lbl, revs, color=["#94A3B8", "#475569", "#059669"], width=0.52)
    ax1.set_title("Monthly Revenue & Average Order Value", fontsize=12, fontweight="bold", color="#0F172A", pad=12)
    ax1.set_ylabel("Total Revenue (KES)", fontsize=10, color="#334155")
    ax1.set_ylim(0, max(revs) * 1.25)
    ax1.grid(axis="y", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)

    for idx, (bar, rev) in enumerate(zip(bars, revs)):
        growth_txt = ""
        if idx > 0:
            g = monthly.loc[idx, "mom_growth_pct"]
            growth_txt = f"\n({g:+.1f}% MoM)"
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            rev + max(revs) * 0.025,
            f"KES {rev:,.0f}{growth_txt}",
            ha="center",
            va="bottom",
            fontsize=8.8,
            fontweight="bold",
            color="#0F172A",
        )

    ax1_r = ax1.twinx()
    ax1_r.plot(months_lbl, aovs, color="#0F172A", marker="o", linewidth=2.2, label="AOV (KES)")
    ax1_r.set_ylabel("Avg Order Value (KES)", fontsize=10, color="#0F172A")
    ax1_r.set_ylim(min(aovs) * 0.85, max(aovs) * 1.15)
    ax1_r.spines["top"].set_visible(False)

    # Right panel: Outlet Revenue Oct vs Nov (showing growth driver)
    outlets = outlet_rev.index.tolist()
    x = np.arange(len(outlets))
    w = 0.34
    oct_vals = outlet_rev["2026-10"].tolist()
    nov_vals = outlet_rev["2026-11"].tolist()

    b1 = ax2.bar(x - w / 2, oct_vals, width=w, label="Oct 2026", color="#94A3B8")
    b2 = ax2.bar(x + w / 2, nov_vals, width=w, label="Nov 2026", color="#059669")
    ax2.set_xticks(x)
    ax2.set_xticklabels(outlets, fontsize=10)
    ax2.set_title("Outlet Revenue Shift: Oct vs. Nov 2026", fontsize=12, fontweight="bold", color="#0F172A", pad=12)
    ax2.set_ylabel("Outlet Revenue (KES)", fontsize=10, color="#334155")
    ax2.set_ylim(0, max(max(oct_vals), max(nov_vals)) * 1.24)
    ax2.grid(axis="y", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=False, loc="upper right")

    for bar, val in zip(b2, nov_vals):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            val + max(nov_vals) * 0.02,
            f"KES {val/1000:,.0f}k",
            ha="center",
            va="bottom",
            fontsize=8.8,
            fontweight="bold",
            color="#065F46",
        )

    fig.suptitle(
        "Day 27: Business KPI Performance & Growth Driver Analysis",
        fontsize=13.5,
        fontweight="bold",
        color="#0F172A",
        y=0.98,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(CHART_PATH, dpi=300, facecolor="#FFFFFF")
    plt.close(fig)


def main() -> None:
    """Generate/load outlet orders, compute KPIs, export CSV/HTML/PNG, and print briefing."""
    if not ORDERS_CSV.exists():
        generate_sample_orders(ORDERS_CSV)

    orders_df = pd.read_csv(ORDERS_CSV)
    monthly, kpi_df, context = compute_monthly_metrics(orders_df)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    kpi_export = kpi_df.copy()
    kpi_export["Status"] = kpi_export["perf_score"].map(lambda s: "Improved" if s > 0 else "Declined")
    kpi_export = kpi_export.drop(columns=["perf_score"])
    kpi_export.to_csv(KPI_CSV, index=False)

    build_html_scorecard(kpi_df, context)
    build_kpi_chart(monthly, context["outlet_rev"])

    print("Monthly KPI Baseline:")
    print(monthly.to_string(index=False))
    print("\nExecutive KPI Summary (Nov vs Oct 2026):")
    print(kpi_export[["KPI", "Current (Nov 2026)", "Prior (Oct 2026)", "Change Label", "Status"]].to_string(index=False))
    print("\nPlain-Language Executive Notes:")
    for _, r in kpi_export.iterrows():
        print(f"- {r['KPI']}: {r['Plain-Language Takeaway']}")
    print(f"\nSaved KPI CSV    : {KPI_CSV}")
    print(f"Saved HTML card  : {HTML_REPORT}")
    print(f"Saved KPI chart  : {CHART_PATH}")


if __name__ == "__main__":
    main()
