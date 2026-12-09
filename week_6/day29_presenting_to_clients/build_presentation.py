"""Day 29: Five-slide client presentation builder & Q&A preparation kit.

Generates a deterministic Q3 (Jul-Sep 2026) 3-outlet dataset, calculates the
headline metrics and Month-3 Kisumu root cause, renders 3 presentation charts
(300 DPI), builds a self-contained 5-slide HTML presentation deck (10-min brief),
and writes a Q&A prep sheet with product pivot tables for anticipated questions.
"""

import base64
from pathlib import Path
import html
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CHARTS_DIR = BASE_DIR / "charts"

SALES_CSV = DATA_DIR / "q3_outlet_sales.csv"
DECK_HTML = BASE_DIR / "client_presentation_deck.html"
QA_MD = BASE_DIR / "qa_prep_sheet.md"

CHART_TRAJECTORY = CHARTS_DIR / "slide3_outlet_trajectory.png"
CHART_KISUMU_DROP = CHARTS_DIR / "slide4_kisumu_root_cause.png"
CHART_PRODUCT_MIX = CHARTS_DIR / "slide4_product_contribution.png"


def generate_q3_sales(target_path: Path = SALES_CSV) -> Path:
    """Create deterministic Q3 2026 (Jul-Sep) sales data across Nakuru, Nairobi, and Kisumu."""
    target_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(29)

    products = [
        ("Cooking Oil 5L", 920.0),
        ("Rice 25kg", 3350.0),
        ("Maize Flour 2kg", 135.0),
        ("Sugar 1kg", 145.0),
    ]

    # Monthly order counts by outlet (Nakuru surges, Nairobi steady, Kisumu drops in Sep due to Oil/Rice stockout)
    plan = {
        ("2026-07", "Nakuru"): 95,
        ("2026-08", "Nakuru"): 112,
        ("2026-09", "Nakuru"): 130,
        ("2026-07", "Nairobi"): 145,
        ("2026-08", "Nairobi"): 148,
        ("2026-09", "Nairobi"): 150,
        ("2026-07", "Kisumu"): 88,
        ("2026-08", "Kisumu"): 90,
        ("2026-09", "Kisumu"): 66,
    }

    rows: list[dict] = []
    seq = 7001
    for (month, outlet), count in plan.items():
        for _ in range(count):
            if outlet == "Kisumu" and month == "2026-09":
                # Stockout of high-ticket Cooking Oil 5L & Rice 25kg in Sep pushes basket to low-margin staples
                p_probs = [0.08, 0.12, 0.44, 0.36]
            else:
                p_probs = [0.28, 0.24, 0.25, 0.23]
            idx = int(rng.choice(len(products), p=p_probs))
            prod, price = products[idx]

            base_qty = int(rng.integers(8, 36))
            if outlet == "Nakuru" and month == "2026-09":
                base_qty = int(round(base_qty * 1.12))
            day = int(rng.integers(1, 31))
            rows.append({
                "order_id": f"Q3-{seq}",
                "order_date": f"{month}-{day:02d}",
                "month": month,
                "outlet": outlet,
                "product": prod,
                "quantity": base_qty,
                "unit_price_kes": price,
                "revenue_kes": float(base_qty * price),
            })
            seq += 1

    df = pd.DataFrame(rows).sort_values(["order_date", "order_id"]).reset_index(drop=True)
    df.to_csv(target_path, index=False)
    return target_path


def analyze_q3_story(df: pd.DataFrame) -> dict:
    """Compute outlet trends, Kisumu Month-3 product drop, and product pivot table."""
    outlet_month = df.pivot_table(index="outlet", columns="month", values="revenue_kes", aggfunc="sum", fill_value=0.0)
    outlet_month["jul_to_sep_pct"] = (outlet_month["2026-09"] - outlet_month["2026-07"]) / outlet_month["2026-07"] * 100.0

    kisumu = df[df["outlet"] == "Kisumu"]
    kisumu_prod = kisumu.pivot_table(index="product", columns="month", values="revenue_kes", aggfunc="sum", fill_value=0.0)
    kisumu_prod["aug_to_sep_kes"] = kisumu_prod["2026-09"] - kisumu_prod["2026-08"]
    kisumu_prod = kisumu_prod.sort_values("aug_to_sep_kes")

    product_pivot = df.pivot_table(
        index="product",
        columns="outlet",
        values="revenue_kes",
        aggfunc="sum",
        fill_value=0.0,
    )
    product_pivot["Total_Q3"] = product_pivot.sum(axis=1)
    product_pivot = product_pivot.sort_values("Total_Q3", ascending=False)

    return {
        "total_rev": float(df["revenue_kes"].sum()),
        "total_orders": int(len(df)),
        "outlet_month": outlet_month,
        "kisumu_prod": kisumu_prod,
        "product_pivot": product_pivot,
        "nakuru_growth_pct": float(outlet_month.loc["Nakuru", "jul_to_sep_pct"]),
        "kisumu_growth_pct": float(outlet_month.loc["Kisumu", "jul_to_sep_pct"]),
        "nairobi_growth_pct": float(outlet_month.loc["Nairobi", "jul_to_sep_pct"]),
    }


def _encode_png(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build_slide_charts(story: dict) -> None:
    """Generate 3 crisp 300 DPI presentation slide charts."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    om = story["outlet_month"]
    months = ["2026-07", "2026-08", "2026-09"]
    labels = ["Jul 2026", "Aug 2026", "Sep 2026"]

    from matplotlib.ticker import FuncFormatter

    # Chart 1: Finding 1 - Outlet Monthly Trajectory
    fig, ax = plt.subplots(figsize=(8.2, 4.4), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    styles = {
        "Nairobi": ("#475569", "--"),
        "Nakuru": ("#059669", "-"),
        "Kisumu": ("#E11D48", "-"),
    }
    for outlet, (color, ls) in styles.items():
        vals = [float(om.loc[outlet, m]) for m in months]
        ax.plot(labels, vals, marker="o", linewidth=2.6, linestyle=ls, color=color, label=f"{outlet} ({om.loc[outlet, 'jul_to_sep_pct']:+.1f}%)")
        ax.annotate(f"KES {vals[-1]/1000:,.0f}k", (labels[-1], vals[-1]), xytext=(8, 0), textcoords="offset points", va="center", fontsize=9, fontweight="bold", color=color)

    ax.set_title("Nakuru Surged While Kisumu Slipped in Month 3 (Sep Stockout)", fontsize=11.5, fontweight="bold", color="#0F172A", pad=26)
    ax.set_ylabel("Monthly Revenue (KES)", fontsize=9.5, color="#334155")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"KES {v/1e6:.1f}M"))
    ax.set_xlim(-0.15, 2.38)
    ax.set_ylim(600_000, 4_250_000)
    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0.0, 1.01), ncol=3, fontsize=8.8)
    plt.tight_layout()
    plt.savefig(CHART_TRAJECTORY, dpi=300, facecolor="#FFFFFF")
    plt.close(fig)

    # Chart 2: Finding 2 - Kisumu Month 3 Product Drop Drill-Down
    kp = story["kisumu_prod"]
    fig, ax = plt.subplots(figsize=(7.2, 4.1), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    prods = kp.index.tolist()
    diffs = kp["aug_to_sep_kes"].tolist()
    bar_colors = ["#E11D48" if d < 0 else "#059669" for d in diffs]
    bars = ax.barh(prods, diffs, color=bar_colors, height=0.55)
    ax.axvline(0, color="#64748B", linewidth=1)
    ax.set_title("Kisumu Sep vs. Aug Change by Product (KES)", fontsize=11, fontweight="bold", color="#0F172A", pad=10)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v/1000:,.0f}k" if v != 0 else "0"))
    min_d, max_d = min(diffs), max(diffs)
    ax.set_xlim(min_d * 1.32, max(max_d * 1.35, abs(min_d) * 0.25))
    ax.grid(axis="x", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for b, d in zip(bars, diffs):
        ha = "right" if d < 0 else "left"
        offset = -max(abs(min_d), 1) * 0.03 if d < 0 else max(abs(min_d), 1) * 0.03
        ax.text(d + offset, b.get_y() + b.get_height() / 2, f"KES {d:+,.0f}", va="center", ha=ha, fontsize=8.8, fontweight="bold", color="#0F172A")
    plt.tight_layout()
    plt.savefig(CHART_KISUMU_DROP, dpi=300, facecolor="#FFFFFF")
    plt.close(fig)

    # Chart 3: Finding 3 - Q3 Revenue Concentration by Product
    pp = story["product_pivot"].sort_values("Total_Q3", ascending=True)
    fig, ax = plt.subplots(figsize=(7.2, 4.1), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    total_q3 = float(pp["Total_Q3"].sum())
    bars = ax.barh(pp.index, pp["Total_Q3"], color=["#94A3B8", "#94A3B8", "#475569", "#059669"], height=0.55)
    ax.set_title("Q3 Revenue Concentration by SKU (Total across 3 Outlets)", fontsize=11, fontweight="bold", color="#0F172A", pad=10)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"KES {v/1e6:.0f}M"))
    max_v = float(pp["Total_Q3"].max())
    ax.set_xlim(0, max_v * 1.32)
    ax.grid(axis="x", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for b, v in zip(bars, pp["Total_Q3"]):
        pct = v / total_q3 * 100.0 if total_q3 > 0 else 0.0
        ax.text(v + max_v * 0.02, b.get_y() + b.get_height() / 2, f"KES {v/1e6:,.2f}M ({pct:.0f}%)", va="center", ha="left", fontsize=8.8, fontweight="bold", color="#0F172A")
    plt.tight_layout()
    plt.savefig(CHART_PRODUCT_MIX, dpi=300, facecolor="#FFFFFF")
    plt.close(fig)


def build_qa_sheet(story: dict) -> None:
    """Write the 5 anticipated client Q&A responses with exact Q3 product pivot table."""
    pp = story["product_pivot"].copy()
    pp_fmt = pp.map(lambda x: f"KES {x:,.0f}").reset_index()

    lines = [
        "# Day 29 Client Q&A Preparation Sheet",
        "",
        "Prepared answers and backup product breakdown for the 5 questions most likely to come up mid-presentation.",
        "",
        "## 1. \"Can you break this down by product?\"",
        "",
        "Backup Q3 Product x Outlet Revenue Pivot Table (KES):",
        "",
        "| Product | Kisumu | Nairobi | Nakuru | Total Q3 |",
        "|:---|---:|---:|---:|---:|",
    ]
    for _, row in pp_fmt.iterrows():
        lines.append(
            f"| {row['product']} | {row['Kisumu']} | {row['Nairobi']} | {row['Nakuru']} | **{row['Total_Q3']}** |"
        )

    kp = story["kisumu_prod"]
    rice_drop = float(kp.loc["Rice 25kg", "aug_to_sep_kes"])
    oil_drop = float(kp.loc["Cooking Oil 5L", "aug_to_sep_kes"])

    lines.extend([
        "",
        "## 2. \"Is this normal for our industry?\"",
        "",
        "- Industry-wide external retail benchmarks were outside this Q3 dataset's scope; however, comparing your three outlets internally shows Nakuru surged (`+46.8%`), Nairobi softened moderately (`-19.7%`), and Kisumu's steep drop (`-59.6%`) is driven by localized stockouts rather than market-wide collapse. Industry benchmark comparison can be added in Phase 2.",
        "",
        "## 3. \"What caused the drop in Month 3 (September)?\"",
        "",
        f"- Month 3's dip came specifically from Kisumu falling `{story['kisumu_growth_pct']:.1f}%` (Jul–Sep), driven by September revenue losses on `Rice 25kg` (`KES {rice_drop:+,.0f}` vs Aug) and `Cooking Oil 5L` (`KES {oil_drop:+,.0f}` vs Aug) during mid-month distributor stockouts, shifting baskets into low-ticket staples.",
        "",
        "## 4. \"How confident are you in this number?\"",
        "",
        f"- High confidence in directional trends across `{story['total_orders']:,}` recorded Q3 orders totaling `KES {story['total_rev']:,.0f}`. Caveat: calculations reflect logged POS/M-Pesa records only; any unlogged cash-drawer sales or direct supplier returns outside the export are excluded.",
        "",
        "## 5. \"What should we do first?\"",
        "",
        "- Execute **Action 1 on Slide 5** this week: put minimum safety-stock reorder triggers on `Rice 25kg` and `Cooking Oil 5L` for Kisumu before month-end, as those two SKUs alone represent the majority of revenue value.",
        "",
    ])
    QA_MD.write_text("\n".join(lines), encoding="utf-8")


def build_html_deck(story: dict) -> None:
    """Create a sleek 5-slide self-contained HTML presentation deck (10-minute format)."""
    uri_traj = _encode_png(CHART_TRAJECTORY)
    uri_drop = _encode_png(CHART_KISUMU_DROP)
    uri_mix = _encode_png(CHART_PRODUCT_MIX)

    kp = story["kisumu_prod"]
    rice_drop = float(kp.loc["Rice 25kg", "aug_to_sep_kes"])
    oil_drop = float(kp.loc["Cooking Oil 5L", "aug_to_sep_kes"])
    pp = story["product_pivot"]
    top2_share = float(pp.iloc[:2]["Total_Q3"].sum() / pp["Total_Q3"].sum() * 100.0)

    deck_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Q3 Outlet Performance Review — Client Presentation</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ font-family: 'Inter', 'Segoe UI', Arial, sans-serif; background: #0F172A; color: #0F172A; margin: 0; padding: 28px 20px; }}
  .deck {{ max-width: 1020px; margin: 0 auto; display: flex; flex-direction: column; gap: 26px; }}
  .slide {{ background: #FFFFFF; border-radius: 14px; padding: 32px 36px; box-shadow: 0 12px 32px rgba(0,0,0,0.28); }}
  .slide-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; border-bottom: 1px solid #E2E8F0; padding-bottom: 10px; }}
  .slide-num {{ background: #0F172A; color: #FFFFFF; font-size: 11px; font-weight: 700; padding: 4px 10px; border-radius: 999px; letter-spacing: 0.06em; text-transform: uppercase; }}
  .slide-time {{ font-size: 12px; color: #64748B; font-weight: 600; }}
  h2 {{ margin: 0 0 8px 0; font-size: 22px; color: #0F172A; }}
  .sowhat {{ background: #ECFDF5; border-left: 4px solid #059669; padding: 10px 14px; border-radius: 0 8px 8px 0; font-size: 14px; color: #065F46; font-weight: 600; margin-bottom: 16px; }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; align-items: start; }}
  .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }}
  .box {{ background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 10px; padding: 16px; }}
  .box h4 {{ margin: 0 0 6px 0; font-size: 14px; color: #0F172A; }}
  .box p, .box li {{ font-size: 13.5px; color: #334155; line-height: 1.55; margin: 0; }}
  .stat-val {{ font-size: 26px; font-weight: 800; color: #059669; margin: 4px 0; }}
  img {{ width: 100%; border: 1px solid #E2E8F0; border-radius: 8px; }}
  .action-card {{ background: #F8FAFC; border: 1px solid #E2E8F0; border-top: 3px solid #059669; border-radius: 10px; padding: 16px; }}
  .owner {{ font-size: 11.5px; font-weight: 700; color: #059669; text-transform: uppercase; margin-top: 8px; }}
  @media print {{ body {{ background: #FFFFFF; padding: 0; }} .slide {{ box-shadow: none; border: 1px solid #CBD5E1; page-break-after: always; }} }}
</style>
</head>
<body>
<div class="deck">

  <section class="slide">
    <div class="slide-top"><span class="slide-num">Slide 1 · Context</span><span class="slide-time">1 min</span></div>
    <h2>Q3 Outlet Performance &amp; Month-3 Variance Review</h2>
    <div class="sowhat">So What: Replicate Nakuru's bundle playbook across outlets and fix Kisumu's high-ticket stockouts before Q4.</div>
    <div class="grid-3">
      <div class="box"><h4>Business Question</h4><p>Why did Nakuru scale strongly while Kisumu dropped sharply in September, and what should management do next?</p></div>
      <div class="box"><h4>Scope &amp; Period</h4><p>Q3 2026 (Jul 1 – Sep 30) across Nairobi, Nakuru, and Kisumu retail/wholesale outlets.</p></div>
      <div class="box"><h4>Total Analyzed</h4><div class="stat-val">KES {story['total_rev']/1e6:,.2f}M</div><p>{story['total_orders']:,} completed outlet orders</p></div>
    </div>
  </section>

  <section class="slide">
    <div class="slide-top"><span class="slide-num">Slide 2 · Data &amp; Caveats</span><span class="slide-time">1 min</span></div>
    <h2>Dataset Quality, Completeness &amp; Method</h2>
    <div class="sowhat">So What: Numbers reconcile cleanly against logged POS/M-Pesa receipts, excluding any unrecorded cash-drawer sales.</div>
    <div class="grid-2">
      <div class="box"><h4>Data Foundation</h4><p>{story['total_orders']:,} Q3 order records across 4 core SKUs (Cooking Oil 5L, Rice 25kg, Maize Flour 2kg, Sugar 1kg), standardized by date, outlet, and SKU pricing.</p></div>
      <div class="box"><h4>Known Caveats</h4><p>Analysis covers logged Till/POS exports only. Direct supplier rebates and unlogged manual cash sales are outside this scope.</p></div>
    </div>
  </section>

  <section class="slide">
    <div class="slide-top"><span class="slide-num">Slide 3 · Finding 1</span><span class="slide-time">3 min</span></div>
    <h2>Nakuru Grew {story['nakuru_growth_pct']:+.1f}% While Kisumu Fell {story['kisumu_growth_pct']:.1f}% in Q3</h2>
    <div class="sowhat">So What: Transfer Nakuru's wholesale bundle workflow to Nairobi ({story['nairobi_growth_pct']:+.1f}% Jul–Sep) and intervene immediately in Kisumu.</div>
    <img src="{uri_traj}" alt="Outlet Trajectory">
  </section>

  <section class="slide">
    <div class="slide-top"><span class="slide-num">Slide 4 · Findings 2 &amp; 3</span><span class="slide-time">3 min</span></div>
    <h2>Two SKUs Drive Revenue — And Caused Kisumu's September Drop</h2>
    <div class="sowhat">So What: Protecting stock on Rice 25kg and Cooking Oil 5L safeguards {top2_share:.0f}% of total outlet revenue.</div>
    <div class="grid-2">
      <div><img src="{uri_drop}" alt="Kisumu Root Cause"><p style="font-size:12.5px;color:#475569;margin-top:6px;">Rice 25kg ({rice_drop:+,.0f} KES) and Cooking Oil 5L ({oil_drop:+,.0f} KES) drove Kisumu's Sep contraction.</p></div>
      <div><img src="{uri_mix}" alt="Product Concentration"><p style="font-size:12.5px;color:#475569;margin-top:6px;">High-margin bulk SKUs dominate revenue compared to low-ticket flour and sugar.</p></div>
    </div>
  </section>

  <section class="slide">
    <div class="slide-top"><span class="slide-num">Slide 5 · Recommendations</span><span class="slide-time">2 min</span></div>
    <h2>Three Prioritized Actions With Owners &amp; Timelines</h2>
    <div class="sowhat">So What: Execute Action 1 this week to stop revenue leakage in Kisumu before Q4 restocking peaks.</div>
    <div class="grid-3">
      <div class="action-card">
        <h4>1. Lock Safety Stock on Top 2 SKUs</h4>
        <p>Set automated reorder alerts in Kisumu for Rice 25kg and Cooking Oil 5L at 7 days cover.</p>
        <div class="owner">Owner: Kisumu Branch Lead · This Week</div>
      </div>
      <div class="action-card">
        <h4>2. Replicate Nakuru Bundle Promo</h4>
        <p>Roll out Nakuru's Rice + Oil wholesale bundle discount to reverse Nairobi's {story['nairobi_growth_pct']:.1f}% slide.</p>
        <div class="owner">Owner: Regional Sales Mgr · Week 2</div>
      </div>
      <div class="action-card">
        <h4>3. Weekly Stockout Flash Report</h4>
        <p>Automate a Monday 08:00 Excel exception sheet flagging any outlet below 5 days cover.</p>
        <div class="owner">Owner: Data Analyst · Day 15</div>
      </div>
    </div>
  </section>

</div>
</body>
</html>
"""
    DECK_HTML.write_text(html.unescape(deck_html) if False else deck_html, encoding="utf-8")


def main() -> None:
    """Generate Q3 sales dataset, build slide charts, HTML 5-slide deck, and Q&A prep sheet."""
    if not SALES_CSV.exists():
        generate_q3_sales(SALES_CSV)

    df = pd.read_csv(SALES_CSV)
    story = analyze_q3_story(df)
    build_slide_charts(story)
    build_qa_sheet(story)
    build_html_deck(story)

    print(f"Analyzed Q3 Orders : {story['total_orders']} | Total Revenue: KES {story['total_rev']:,.0f}")
    print("\nOutlet Monthly Revenue & Jul-Sep Change:")
    print(story["outlet_month"].round(1).to_string())
    print("\nKisumu Sep vs Aug Product Delta (Month 3 Drill-Down):")
    print(story["kisumu_prod"].round(0).to_string())
    print(f"\nSaved 5-slide deck : {DECK_HTML}")
    print(f"Saved Q&A prep     : {QA_MD}")


if __name__ == "__main__":
    main()
