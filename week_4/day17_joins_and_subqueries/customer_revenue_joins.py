"""Nairobi Wholesale Distributor - Customer Tier Joins & Subquery Analysis.

Creates a normalized SQLite schema (customers + orders with foreign keys),
executes JOIN, HAVING, window-function, and LEFT JOIN gap queries via pandas,
prints formatted results, and exports a 300 DPI summary chart.
"""

from pathlib import Path
import sqlite3
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CHARTS_DIR = BASE_DIR / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

SCHEMA_FILE = DATA_DIR / "schema_and_seed.sql"
DB_FILE = DATA_DIR / "distributor_crm.db"
CHART_FILE = CHARTS_DIR / "tier_revenue_and_top_county_customers.png"

QUERIES = {
    "1. Orders Joined with Customer Account Tier (Latest 10)": """
        SELECT
            o.order_id,
            c.customer_name,
            c.county,
            c.account_tier,
            o.product,
            (o.quantity * o.unit_price) AS total_value,
            o.order_date,
            o.status
        FROM orders o
        INNER JOIN customers c ON o.customer_id = c.customer_id
        ORDER BY o.order_date DESC, o.order_id DESC
        LIMIT 10;
    """,
    "2. Repeat Customers with More Than 3 Active Orders": """
        SELECT
            c.customer_name,
            c.county,
            c.account_tier,
            COUNT(o.order_id) AS active_order_count,
            SUM(o.quantity * o.unit_price) AS total_spend,
            ROUND(AVG(o.quantity * o.unit_price), 2) AS avg_order_value
        FROM customers c
        INNER JOIN orders o ON c.customer_id = o.customer_id
        WHERE o.status != 'cancelled'
        GROUP BY c.customer_id, c.customer_name, c.county, c.account_tier
        HAVING COUNT(o.order_id) > 3
        ORDER BY total_spend DESC;
    """,
    "3. Top Customer per County (Window Function)": """
        WITH customer_spend AS (
            SELECT
                c.county,
                c.customer_name,
                c.account_tier,
                COUNT(o.order_id) AS active_orders,
                SUM(o.quantity * o.unit_price) AS total_spend
            FROM customers c
            INNER JOIN orders o ON c.customer_id = o.customer_id
            WHERE o.status != 'cancelled'
            GROUP BY c.customer_id, c.county, c.customer_name, c.account_tier
        ),
        ranked AS (
            SELECT
                county,
                customer_name,
                account_tier,
                active_orders,
                total_spend,
                DENSE_RANK() OVER (
                    PARTITION BY county
                    ORDER BY total_spend DESC
                ) AS county_rank
            FROM customer_spend
        )
        SELECT
            county,
            customer_name,
            account_tier,
            active_orders,
            total_spend
        FROM ranked
        WHERE county_rank = 1
        ORDER BY total_spend DESC;
    """,
    "4. Dormant Customers with Zero Orders (LEFT JOIN + IS NULL)": """
        SELECT
            c.customer_id,
            c.customer_name,
            c.county,
            c.account_tier
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id
        WHERE o.order_id IS NULL;
    """,
    "5. Revenue Breakdown by Account Tier": """
        SELECT
            c.account_tier,
            COUNT(DISTINCT c.customer_id) AS active_customers,
            COUNT(o.order_id) AS active_orders,
            SUM(o.quantity * o.unit_price) AS total_revenue,
            ROUND(AVG(o.quantity * o.unit_price), 2) AS avg_order_value
        FROM customers c
        INNER JOIN orders o ON c.customer_id = o.customer_id
        WHERE o.status != 'cancelled'
        GROUP BY c.account_tier
        ORDER BY total_revenue DESC;
    """,
}


def initialize_database(schema_path: Path = SCHEMA_FILE, db_path: Path = DB_FILE) -> None:
    """Rebuilds the SQLite database from schema_and_seed.sql."""
    if not schema_path.exists():
        raise FileNotFoundError(f"Missing SQL seed script: {schema_path}")

    sql_script = schema_path.read_text(encoding="utf-8")
    with sqlite3.connect(db_path) as conn:
        conn.executescript(sql_script)


def run_analysis(db_path: Path = DB_FILE) -> dict[str, pd.DataFrame]:
    """Runs all relational SQL queries via pandas.read_sql_query."""
    results: dict[str, pd.DataFrame] = {}
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        for title, sql in QUERIES.items():
            results[title] = pd.read_sql_query(sql, conn)
    return results


def print_analysis(results: dict[str, pd.DataFrame]) -> None:
    """Prints all query outputs cleanly."""
    divider = "=" * 88
    print("\n" + divider)
    print("  NAIROBI WHOLESALE DISTRIBUTOR  |  CUSTOMER TIER & COUNTY CONCENTRATION REPORT")
    print(divider)

    for title, df in results.items():
        print(f"\n--- {title} ({len(df)} rows) ---")
        print(df.to_string(index=False))

    print("\n" + divider + "\n")


def plot_tier_and_county_leaders(
    tier_df: pd.DataFrame,
    county_top_df: pd.DataFrame,
    output_path: Path = CHART_FILE,
) -> None:
    """Renders a 2-panel 300 DPI chart of revenue by account tier and top customer per county."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.8))

    tier_colors = {"gold": "#C99700", "silver": "#5C768D", "bronze": "#9C623E"}
    tiers_ordered = tier_df.sort_values("total_revenue", ascending=False)
    colors_left = [tier_colors.get(t, "#1F4E79") for t in tiers_ordered["account_tier"]]

    bars1 = ax1.bar(
        tiers_ordered["account_tier"].str.title(),
        tiers_ordered["total_revenue"],
        color=colors_left,
        width=0.52,
    )
    ax1.set_title("Active Revenue by Account Tier", fontsize=12, fontweight="bold", pad=12)
    ax1.set_ylabel("Total Revenue (KES)", fontsize=10)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda y, _: f"KES {y/1000:,.0f}k"))
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    max_tier = tiers_ordered["total_revenue"].max()
    ax1.set_ylim(0, max_tier * 1.18)

    for bar, (_, row) in zip(bars1, tiers_ordered.iterrows()):
        h = bar.get_height()
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            h + max_tier * 0.025,
            f"KES {h:,.0f}\n({int(row['active_orders'])} orders)",
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            color="#1a1a1a",
        )

    top_sorted = county_top_df.sort_values("total_spend", ascending=True)
    labels = [f"{r['customer_name']}\n({r['county']})" for _, r in top_sorted.iterrows()]
    colors_right = [tier_colors.get(t, "#1F4E79") for t in top_sorted["account_tier"]]

    bars2 = ax2.barh(labels, top_sorted["total_spend"], color=colors_right, height=0.55)
    ax2.set_title("Top Revenue Customer per County", fontsize=12, fontweight="bold", pad=12)
    ax2.set_xlabel("Total Active Spend (KES)", fontsize=10)
    ax2.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"KES {x/1000:,.0f}k"))
    ax2.grid(axis="x", linestyle="--", alpha=0.4)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    max_top = top_sorted["total_spend"].max()
    ax2.set_xlim(0, max_top * 1.28)

    for bar, (_, row) in zip(bars2, top_sorted.iterrows()):
        w = bar.get_width()
        ax2.text(
            w + max_top * 0.02,
            bar.get_y() + bar.get_height() / 2,
            f"KES {w:,.0f} ({row['account_tier']})",
            va="center",
            ha="left",
            fontsize=8.5,
            fontweight="bold",
            color="#1a1a1a",
        )

    fig.suptitle(
        "Nairobi Wholesale Distributor: Tier Performance & County Leaders (Sep-Oct 2026)",
        fontsize=13.5,
        fontweight="bold",
        y=1.01,
    )
    fig.tight_layout()
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    """Initializes the CRM database, runs all join/subquery reports, and plots results."""
    initialize_database()
    results = run_analysis()
    print_analysis(results)
    plot_tier_and_county_leaders(
        results["5. Revenue Breakdown by Account Tier"],
        results["3. Top Customer per County (Window Function)"],
    )
    print(f"Saved database to: {DB_FILE.name}")
    print(f"Saved chart to   : charts/{CHART_FILE.name}")


if __name__ == "__main__":
    main()
