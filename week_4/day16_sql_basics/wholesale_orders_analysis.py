"""Nairobi Wholesale Distributor - Monday Morning SQL Reporting Automation.

Builds a SQLite database from schema_and_seed.sql, runs the five core
sales-manager SQL queries via pandas.read_sql_query, prints formatted tables,
and renders a 300 DPI county revenue summary chart.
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
DB_FILE = DATA_DIR / "distributor_orders.db"
CHART_FILE = CHARTS_DIR / "county_revenue_summary.png"

QUERIES = {
    "1. All Orders from Mombasa County": """
        SELECT
            order_id,
            customer_name,
            product,
            quantity,
            unit_price,
            (quantity * unit_price) AS total_value,
            order_date,
            status
        FROM orders
        WHERE county = ?
        ORDER BY order_date ASC;
    """,
    "2. Top 10 Orders by Total Value": """
        SELECT
            order_id,
            customer_name,
            county,
            product,
            quantity,
            (quantity * unit_price) AS total_value,
            status
        FROM orders
        ORDER BY total_value DESC
        LIMIT ?;
    """,
    "3. Total Revenue per County": """
        SELECT
            county,
            COUNT(*) AS order_count,
            SUM(quantity) AS total_units,
            SUM(quantity * unit_price) AS total_revenue,
            ROUND(AVG(quantity * unit_price), 2) AS avg_order_value
        FROM orders
        WHERE status != 'cancelled'
        GROUP BY county
        ORDER BY total_revenue DESC;
    """,
    "4. Pending Orders Over KES 50,000": """
        SELECT
            order_id,
            customer_name,
            county,
            product,
            (quantity * unit_price) AS total_value,
            order_date
        FROM orders
        WHERE status = ?
          AND (quantity * unit_price) > ?
        ORDER BY total_value DESC;
    """,
    "5. Top 3 Best-Selling Products by Quantity": """
        SELECT
            product,
            COUNT(*) AS order_count,
            SUM(quantity) AS total_units,
            SUM(quantity * unit_price) AS total_revenue
        FROM orders
        WHERE status != 'cancelled'
        GROUP BY product
        ORDER BY total_units DESC
        LIMIT ?;
    """,
}


def initialize_database(schema_path: Path = SCHEMA_FILE, db_path: Path = DB_FILE) -> None:
    """Creates and seeds the SQLite database from the SQL schema script."""
    if not schema_path.exists():
        raise FileNotFoundError(f"Missing SQL seed script: {schema_path}")

    sql_script = schema_path.read_text(encoding="utf-8")
    with sqlite3.connect(db_path) as conn:
        conn.executescript(sql_script)


def run_reports(db_path: Path = DB_FILE) -> dict[str, pd.DataFrame]:
    """Executes all five Monday morning reporting queries using parameterized SQL."""
    params_map = {
        "1. All Orders from Mombasa County": ("Mombasa",),
        "2. Top 10 Orders by Total Value": (10,),
        "3. Total Revenue per County": (),
        "4. Pending Orders Over KES 50,000": ("pending", 50000),
        "5. Top 3 Best-Selling Products by Quantity": (3,),
    }

    results: dict[str, pd.DataFrame] = {}
    with sqlite3.connect(db_path) as conn:
        for title, sql in QUERIES.items():
            results[title] = pd.read_sql_query(sql, conn, params=params_map[title])
    return results


def print_reports(results: dict[str, pd.DataFrame]) -> None:
    """Prints each query DataFrame cleanly to stdout."""
    divider = "=" * 82
    print("\n" + divider)
    print("  NAIROBI WHOLESALE DISTRIBUTOR  |  MONDAY MORNING SQL REPORT")
    print(divider)

    for title, df in results.items():
        print(f"\n--- {title} ({len(df)} rows) ---")
        print(df.to_string(index=False))

    print("\n" + divider + "\n")


def plot_county_revenue(county_df: pd.DataFrame, output_path: Path = CHART_FILE) -> None:
    """Saves a 300 DPI horizontal bar chart of active revenue per county."""
    ordered = county_df.sort_values("total_revenue", ascending=True)

    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.barh(ordered["county"], ordered["total_revenue"], color="#1F4E79", height=0.58)

    ax.set_title(
        "Nairobi Wholesale Distributor: Active Revenue by County (Oct 2026)",
        fontsize=13,
        fontweight="bold",
        pad=14,
        color="#1a1a1a",
    )
    ax.set_xlabel("Total Revenue (KES, excluding cancelled orders)", fontsize=10, labelpad=8)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"KES {x:,.0f}"))
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    max_rev = ordered["total_revenue"].max()
    ax.set_xlim(0, max_rev * 1.24)

    for bar, (_, row) in zip(bars, ordered.iterrows()):
        width = bar.get_width()
        ax.text(
            width + max_rev * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"KES {width:,.0f} ({int(row['order_count'])} orders)",
            va="center",
            ha="left",
            fontsize=9,
            color="#1F4E79",
            fontweight="bold",
        )

    fig.tight_layout()
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    """Rebuilds the database, executes reports, and exports the summary chart."""
    initialize_database()
    results = run_reports()
    print_reports(results)
    plot_county_revenue(results["3. Total Revenue per County"])
    print(f"Saved database to: {DB_FILE.name}")
    print(f"Saved chart to   : charts/{CHART_FILE.name}")


if __name__ == "__main__":
    main()
