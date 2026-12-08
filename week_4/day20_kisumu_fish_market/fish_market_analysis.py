"""Kisumu Fish Market Association - Q3 2026 Digital Sales Database Analysis.

Builds kisumu_fish_market.db from schema_and_seed.sql, executes analytical SQL
queries via pandas.read_sql_query to answer vendor revenue leadership, retail vs.
wholesale per-kg profitability, and 3-month revenue trajectory, and renders a
300 DPI 3-panel executive chart for the county government sponsor report.
"""

from pathlib import Path
import sqlite3
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CHARTS_DIR = BASE_DIR / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

SCHEMA_FILE = DATA_DIR / "schema_and_seed.sql"
DB_FILE = DATA_DIR / "kisumu_fish_market.db"
CHART_FILE = CHARTS_DIR / "kisumu_fish_market_summary.png"

QUERY_TOP_VENDORS = """
SELECT
    vendor_name,
    COUNT(*) AS tx_count,
    ROUND(SUM(kg_sold), 1) AS total_kg,
    ROUND(SUM(kg_sold * price_per_kg), 2) AS total_revenue_kes,
    ROUND(SUM(kg_sold * price_per_kg) / SUM(kg_sold), 2) AS weighted_price_per_kg
FROM transactions
GROUP BY vendor_name
ORDER BY total_revenue_kes DESC;
"""

QUERY_BUYER_TYPE_PROFITABILITY = """
SELECT
    buyer_type,
    COUNT(*) AS tx_count,
    ROUND(SUM(kg_sold), 1) AS total_kg,
    ROUND(SUM(kg_sold * price_per_kg), 2) AS total_revenue_kes,
    ROUND(AVG(price_per_kg), 2) AS simple_avg_price_per_kg,
    ROUND(SUM(kg_sold * price_per_kg) / SUM(kg_sold), 2) AS weighted_avg_price_per_kg
FROM transactions
GROUP BY buyer_type
ORDER BY weighted_avg_price_per_kg DESC;
"""

QUERY_SPECIES_BUYER_MATRIX = """
SELECT
    fish_type,
    buyer_type,
    COUNT(*) AS tx_count,
    ROUND(SUM(kg_sold), 1) AS total_kg,
    ROUND(AVG(price_per_kg), 2) AS avg_price_per_kg
FROM transactions
GROUP BY fish_type, buyer_type
ORDER BY fish_type, buyer_type;
"""

QUERY_MONTHLY_TREND = """
SELECT
    strftime('%Y-%m', sale_date) AS sale_month,
    COUNT(*) AS tx_count,
    ROUND(SUM(kg_sold), 1) AS total_kg,
    ROUND(SUM(kg_sold * price_per_kg), 2) AS total_revenue_kes,
    ROUND(SUM(kg_sold * price_per_kg) / SUM(kg_sold), 2) AS weighted_price_per_kg
FROM transactions
GROUP BY strftime('%Y-%m', sale_date)
ORDER BY sale_month ASC;
"""


def initialize_database(schema_path: Path = SCHEMA_FILE, db_path: Path = DB_FILE) -> None:
    """Rebuilds the Kisumu fish market SQLite database from schema_and_seed.sql."""
    if not schema_path.exists():
        raise FileNotFoundError(f"Missing SQL seed script: {schema_path}")

    sql_script = schema_path.read_text(encoding="utf-8")
    with sqlite3.connect(db_path) as conn:
        conn.executescript(sql_script)


def run_analysis(db_path: Path = DB_FILE) -> dict[str, pd.DataFrame]:
    """Queries SQLite via pandas and computes share and MoM growth metrics."""
    with sqlite3.connect(db_path) as conn:
        vendors_df = pd.read_sql_query(QUERY_TOP_VENDORS, conn)
        buyer_df = pd.read_sql_query(QUERY_BUYER_TYPE_PROFITABILITY, conn)
        species_buyer_df = pd.read_sql_query(QUERY_SPECIES_BUYER_MATRIX, conn)
        monthly_df = pd.read_sql_query(QUERY_MONTHLY_TREND, conn)

    total_rev = vendors_df["total_revenue_kes"].sum()
    vendors_df["revenue_share_pct"] = (
        vendors_df["total_revenue_kes"] / total_rev * 100
    ).round(1)

    buyer_df["revenue_share_pct"] = (
        buyer_df["total_revenue_kes"] / buyer_df["total_revenue_kes"].sum() * 100
    ).round(1)

    monthly_df["mom_growth_pct"] = (
        monthly_df["total_revenue_kes"].pct_change() * 100
    ).round(1)

    return {
        "vendors": vendors_df,
        "buyer_type": buyer_df,
        "species_buyer": species_buyer_df,
        "monthly": monthly_df,
    }


def print_sponsor_summary(results: dict[str, pd.DataFrame]) -> None:
    """Prints a formatted executive report to stdout."""
    vendors_df = results["vendors"]
    buyer_df = results["buyer_type"]
    monthly_df = results["monthly"]
    species_df = results["species_buyer"]

    total_rev = vendors_df["total_revenue_kes"].sum()
    total_kg = vendors_df["total_kg"].sum()
    total_tx = int(vendors_df["tx_count"].sum())

    jul_rev = monthly_df.loc[monthly_df["sale_month"] == "2026-07", "total_revenue_kes"].iloc[0]
    sep_rev = monthly_df.loc[monthly_df["sale_month"] == "2026-09", "total_revenue_kes"].iloc[0]
    q3_growth = (sep_rev - jul_rev) / jul_rev * 100

    divider = "=" * 86
    print("\n" + divider)
    print("  KISUMU FISH MARKET ASSOCIATION  |  Q3 2026 SPONSOR DATABASE REPORT")
    print(divider)
    print(f"Records Analyzed : {total_tx} digital transactions (Jul-Sep 2026)")
    print(f"Total Volume     : {total_kg:,.1f} kg across 8 market vendors")
    print(f"Total Revenue    : KES {total_rev:,.2f}")
    print(f"Jul -> Sep Growth: +{q3_growth:.1f}% (KES {jul_rev:,.0f} -> KES {sep_rev:,.0f})")

    print("\n--- Question 1: Vendor Revenue Ranking (Top 3 Highlighted) ---")
    print(vendors_df.to_string(index=False))

    print("\n--- Question 2: Retail vs. Wholesale Per-Kg Profitability ---")
    print(buyer_df.to_string(index=False))

    print("\n--- Species x Buyer Type Per-Kg Breakdown ---")
    print(species_df.to_string(index=False))

    print("\n--- Question 3: Monthly Revenue Trend (Jul-Sep 2026) ---")
    print(monthly_df.to_string(index=False))
    print("\n" + divider + "\n")


def plot_summary_dashboard(results: dict[str, pd.DataFrame], output_path: Path = CHART_FILE) -> None:
    """Creates a 3-panel 300 DPI summary visual for the county sponsor report."""
    vendors_df = results["vendors"].sort_values("total_revenue_kes", ascending=True)
    species_df = results["species_buyer"]
    monthly_df = results["monthly"]

    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.4))

    # Panel 1: Vendor revenue with Top 3 highlighted
    top3_names = set(results["vendors"].head(3)["vendor_name"])
    bar_colors = ["#1F4E79" if name in top3_names else "#8FAADC" for name in vendors_df["vendor_name"]]
    bars1 = axes[0].barh(vendors_df["vendor_name"], vendors_df["total_revenue_kes"], color=bar_colors, height=0.6)
    axes[0].set_title("1. Revenue by Vendor (Top 3 Dark Blue)", fontsize=11, fontweight="bold", pad=10)
    axes[0].set_xlabel("Total Revenue (KES)", fontsize=9.5)
    axes[0].xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1000:,.0f}k"))
    axes[0].grid(axis="x", linestyle="--", alpha=0.35)
    axes[0].set_axisbelow(True)
    axes[0].spines["top"].set_visible(False)
    axes[0].spines["right"].set_visible(False)
    max_v = vendors_df["total_revenue_kes"].max()
    axes[0].set_xlim(0, max_v * 1.28)
    for bar, (_, row) in zip(bars1, vendors_df.iterrows()):
        w = bar.get_width()
        axes[0].text(
            w + max_v * 0.02,
            bar.get_y() + bar.get_height() / 2,
            f"KES {w/1000:,.1f}k ({row['revenue_share_pct']:.1f}%)",
            va="center",
            ha="left",
            fontsize=8,
            fontweight="bold" if row["vendor_name"] in top3_names else "normal",
            color="#1a1a1a",
        )

    # Panel 2: Retail vs Wholesale avg price/kg by species
    pivoted = species_df.pivot(index="fish_type", columns="buyer_type", values="avg_price_per_kg")
    species_order = ["Nile Perch", "Tilapia", "Catfish", "Omena"]
    pivoted = pivoted.reindex(species_order)
    x = np.arange(len(species_order))
    width = 0.36

    r_bars = axes[1].bar(x - width / 2, pivoted["retail"], width, label="Retail", color="#2E7D32")
    w_bars = axes[1].bar(x + width / 2, pivoted["wholesale"], width, label="Wholesale", color="#2E75B6")
    axes[1].set_title("2. Avg Price/kg: Retail vs. Wholesale", fontsize=11, fontweight="bold", pad=10)
    axes[1].set_ylabel("Average Price (KES / kg)", fontsize=9.5)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(species_order, fontsize=9)
    axes[1].set_ylim(0, pivoted.max().max() * 1.22)
    axes[1].grid(axis="y", linestyle="--", alpha=0.35)
    axes[1].set_axisbelow(True)
    axes[1].spines["top"].set_visible(False)
    axes[1].spines["right"].set_visible(False)
    axes[1].legend(loc="upper right", frameon=False, fontsize=9)

    for bar in list(r_bars) + list(w_bars):
        h = bar.get_height()
        axes[1].text(
            bar.get_x() + bar.get_width() / 2,
            h + 10,
            f"{h:.0f}",
            ha="center",
            va="bottom",
            fontsize=8,
            fontweight="bold",
        )

    # Panel 3: Monthly Revenue Trend
    month_labels = [pd.to_datetime(m + "-01").strftime("%b %Y") for m in monthly_df["sale_month"]]
    rev_vals = monthly_df["total_revenue_kes"]
    axes[2].plot(month_labels, rev_vals, color="#1F4E79", marker="o", linewidth=2.6, markersize=7)
    axes[2].fill_between(range(len(month_labels)), rev_vals, color="#2E75B6", alpha=0.14)
    axes[2].set_title("3. Monthly Revenue Trajectory (Q3 2026)", fontsize=11, fontweight="bold", pad=10)
    axes[2].set_ylabel("Monthly Revenue (KES)", fontsize=9.5)
    axes[2].yaxis.set_major_formatter(mticker.FuncFormatter(lambda y, _: f"KES {y/1000:,.0f}k"))
    axes[2].set_ylim(0, rev_vals.max() * 1.24)
    axes[2].set_xlim(-0.35, len(month_labels) - 0.65)
    axes[2].grid(True, linestyle="--", alpha=0.35)
    axes[2].set_axisbelow(True)
    axes[2].spines["top"].set_visible(False)
    axes[2].spines["right"].set_visible(False)

    for idx, (_, row) in enumerate(monthly_df.iterrows()):
        y_val = row["total_revenue_kes"]
        growth_txt = f"\n(+{row['mom_growth_pct']:.1f}%)" if pd.notna(row["mom_growth_pct"]) else ""
        axes[2].text(
            idx,
            y_val + rev_vals.max() * 0.045,
            f"KES {y_val/1000:,.1f}k{growth_txt}",
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            color="#1F4E79",
        )

    fig.suptitle(
        "Kisumu Fish Market Association: Q3 2026 Digital Sales Performance",
        fontsize=13.5,
        fontweight="bold",
        y=1.02,
    )
    fig.tight_layout()
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    """Builds DB, runs SQL + pandas analysis, prints summary, and saves chart."""
    initialize_database()
    results = run_analysis()
    print_sponsor_summary(results)
    plot_summary_dashboard(results)
    print(f"Saved database to: {DB_FILE.name}")
    print(f"Saved chart to   : charts/{CHART_FILE.name}")


if __name__ == "__main__":
    main()
