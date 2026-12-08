"""Nairobi Wholesale Distributor - CFO Analytical SQL Queries & Query Plan Check.

Answers three board-level analytical questions using conditional aggregation,
LAG() window functions for consecutive month-on-month growth, and cumulative
SUM() OVER (ORDER BY ...) running totals, plus demonstrates index optimization
via EXPLAIN QUERY PLAN.
"""

from pathlib import Path
import sqlite3
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CHARTS_DIR = BASE_DIR / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

SCHEMA_FILE = DATA_DIR / "schema_and_seed.sql"
DB_FILE = DATA_DIR / "distributor_analytics.db"
CHART_FILE = CHARTS_DIR / "cfo_analytical_trends.png"

# Query 1 Business Interpretation:
# Kisumu and Mombasa lead fulfillment at 71.4% completed orders, whereas Nairobi (22.2% pending, 11.1% cancelled), Nakuru (16.7% pending, 16.7% cancelled), and Eldoret (33.3% pending) carry higher unfinished order exposure.
QUERY_COUNTY_STATUS_PCT = """
SELECT
    c.county,
    COUNT(o.order_id) AS total_orders,
    ROUND(100.0 * SUM(CASE WHEN o.status = 'completed' THEN 1 ELSE 0 END) / COUNT(o.order_id), 1) AS completed_pct,
    ROUND(100.0 * SUM(CASE WHEN o.status = 'pending'   THEN 1 ELSE 0 END) / COUNT(o.order_id), 1) AS pending_pct,
    ROUND(100.0 * SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END) / COUNT(o.order_id), 1) AS cancelled_pct
FROM customers c
INNER JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.county
ORDER BY completed_pct DESC, total_orders DESC;
"""

# Query 2 Business Interpretation:
# Three gold-tier accounts (Hassan Traders, Kamau Stores, and Otieno Wholesale) expanded order values for two or more consecutive months, confirming reliable organic up-sell momentum among core regional buyers.
QUERY_CONSECUTIVE_MOM_GROWTH = """
WITH order_values AS (
    SELECT
        c.customer_id,
        c.customer_name,
        c.county,
        c.account_tier,
        o.order_id,
        o.order_date,
        strftime('%Y-%m', o.order_date) AS order_month,
        (
            CAST(strftime('%Y', o.order_date) AS INTEGER) * 12
            + CAST(strftime('%m', o.order_date) AS INTEGER)
        ) AS month_idx,
        (o.quantity * o.unit_price) AS order_value
    FROM orders o
    INNER JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.status != 'cancelled'
),
lagged AS (
    SELECT
        customer_id,
        customer_name,
        county,
        account_tier,
        order_month,
        month_idx,
        order_value,
        LAG(month_idx, 1) OVER (PARTITION BY customer_id ORDER BY order_date) AS prev_month_idx,
        LAG(month_idx, 2) OVER (PARTITION BY customer_id ORDER BY order_date) AS prev2_month_idx,
        LAG(order_month, 2) OVER (PARTITION BY customer_id ORDER BY order_date) AS start_month,
        LAG(order_value, 1) OVER (PARTITION BY customer_id ORDER BY order_date) AS prev_order_value,
        LAG(order_value, 2) OVER (PARTITION BY customer_id ORDER BY order_date) AS prev2_order_value
    FROM order_values
)
SELECT
    customer_name,
    county,
    account_tier,
    start_month || ' -> ' || order_month AS streak_window,
    prev2_order_value AS month_1_kes,
    prev_order_value  AS month_2_kes,
    order_value       AS month_3_kes
FROM lagged
WHERE month_idx = prev_month_idx + 1
  AND prev_month_idx = prev2_month_idx + 1
  AND order_value > prev_order_value
  AND prev_order_value > prev2_order_value
ORDER BY customer_name, order_month;
"""

# Query 3 Business Interpretation:
# Active cumulative revenue expanded steadily from KES 50,400 on July 6 to KES 1,883,300 by October 25, adding over KES 650,000 in October alone as key wholesale accounts scaled reorder sizes.
QUERY_RUNNING_TOTAL_REVENUE = """
WITH daily_sales AS (
    SELECT
        order_date,
        COUNT(order_id) AS active_orders,
        SUM(quantity * unit_price) AS daily_revenue_kes
    FROM orders
    WHERE status != 'cancelled'
    GROUP BY order_date
)
SELECT
    order_date,
    active_orders,
    daily_revenue_kes,
    SUM(daily_revenue_kes) OVER (
        ORDER BY order_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS running_total_kes
FROM daily_sales
ORDER BY order_date ASC;
"""


def initialize_database(schema_path: Path = SCHEMA_FILE, db_path: Path = DB_FILE) -> None:
    """Rebuilds the analytics SQLite database from schema_and_seed.sql."""
    if not schema_path.exists():
        raise FileNotFoundError(f"Missing SQL seed script: {schema_path}")

    sql_script = schema_path.read_text(encoding="utf-8")
    with sqlite3.connect(db_path) as conn:
        conn.executescript(sql_script)


def benchmark_query_plan(db_path: Path = DB_FILE) -> tuple[list[str], list[str]]:
    """Compares EXPLAIN QUERY PLAN before and after adding a county index."""
    explain_sql = """
        EXPLAIN QUERY PLAN
        SELECT customer_name, account_tier
        FROM customers
        WHERE county = 'Mombasa';
    """
    with sqlite3.connect(db_path) as conn:
        before_rows = [row[3] for row in conn.execute(explain_sql).fetchall()]
        conn.execute("CREATE INDEX IF NOT EXISTS idx_customers_county ON customers (county);")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_orders_customer_date ON orders (customer_id, order_date);")
        after_rows = [row[3] for row in conn.execute(explain_sql).fetchall()]
    return before_rows, after_rows


def run_analytical_queries(db_path: Path = DB_FILE) -> dict[str, pd.DataFrame]:
    """Executes all three CFO analytical SQL queries via pandas.read_sql_query."""
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        return {
            "status_pct": pd.read_sql_query(QUERY_COUNTY_STATUS_PCT, conn),
            "mom_growth": pd.read_sql_query(QUERY_CONSECUTIVE_MOM_GROWTH, conn),
            "running_total": pd.read_sql_query(QUERY_RUNNING_TOTAL_REVENUE, conn),
        }


def print_board_report(
    results: dict[str, pd.DataFrame],
    before_plan: list[str],
    after_plan: list[str],
) -> None:
    """Prints clean DataFrames and query-plan diagnostics to stdout."""
    divider = "=" * 90
    print("\n" + divider)
    print("  NAIROBI WHOLESALE DISTRIBUTOR  |  CFO ANALYTICAL SQL REPORT")
    print(divider)

    print("\n--- 1. Order Status Percentage by County ---")
    print(results["status_pct"].to_string(index=False))

    print("\n--- 2. Customers with 2+ Consecutive Month-on-Month Order Increases (LAG) ---")
    print(results["mom_growth"].to_string(index=False))

    print("\n--- 3. Cumulative Revenue Running Total by Date (Active Orders) ---")
    print(results["running_total"].to_string(index=False))

    print("\n--- 4. EXPLAIN QUERY PLAN (County Filter Optimization) ---")
    print("Before index:", " | ".join(before_plan))
    print("After index :", " | ".join(after_plan))
    print("\n" + divider + "\n")


def plot_cfo_trends(
    status_df: pd.DataFrame,
    running_df: pd.DataFrame,
    output_path: Path = CHART_FILE,
) -> None:
    """Renders a 2-panel 300 DPI board chart of county status mix and cumulative revenue."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.8))

    counties = status_df["county"]
    completed = status_df["completed_pct"]
    pending = status_df["pending_pct"]
    cancelled = status_df["cancelled_pct"]

    ax1.barh(counties, completed, color="#2E7D32", label="Completed (%)", height=0.55)
    ax1.barh(counties, pending, left=completed, color="#F0A500", label="Pending (%)", height=0.55)
    ax1.barh(
        counties,
        cancelled,
        left=completed + pending,
        color="#C0392B",
        label="Cancelled (%)",
        height=0.55,
    )
    ax1.invert_yaxis()
    ax1.set_xlim(0, 100)
    ax1.set_title("Order Fulfillment Mix by County", fontsize=12, fontweight="bold", pad=12)
    ax1.set_xlabel("Share of County Orders (%)", fontsize=10)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3, frameon=False, fontsize=9)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    for idx, row in status_df.iterrows():
        if row["completed_pct"] >= 18:
            ax1.text(
                row["completed_pct"] / 2,
                idx,
                f"{row['completed_pct']:.0f}%",
                va="center",
                ha="center",
                color="white",
                fontsize=8.5,
                fontweight="bold",
            )

    dates = pd.to_datetime(running_df["order_date"])
    cum_rev = running_df["running_total_kes"]

    ax2.plot(dates, cum_rev, color="#1F4E79", linewidth=2.4, marker="o", markersize=4)
    ax2.fill_between(dates, cum_rev, color="#2E75B6", alpha=0.14)
    ax2.set_title("Cumulative Active Revenue Trend", fontsize=12, fontweight="bold", pad=12)
    ax2.set_ylabel("Cumulative Revenue (KES)", fontsize=10)
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda y, _: f"KES {y/1000:,.0f}k"))
    ax2.xaxis.set_major_locator(mdates.MonthLocator())
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax2.grid(True, linestyle="--", alpha=0.35)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    final_date = dates.iloc[-1]
    final_rev = cum_rev.iloc[-1]
    ax2.set_ylim(0, final_rev * 1.14)
    ax2.set_xlim(dates.iloc[0] - pd.Timedelta(days=6), final_date + pd.Timedelta(days=10))
    ax2.annotate(
        f"KES {final_rev:,.0f}",
        xy=(final_date, final_rev),
        xytext=(-92, 8),
        textcoords="offset points",
        fontsize=9,
        fontweight="bold",
        color="#1F4E79",
        bbox={"boxstyle": "round,pad=0.25", "facecolor": "white", "edgecolor": "#d0dff0", "alpha": 0.92},
    )

    fig.suptitle(
        "Nairobi Wholesale Distributor: CFO Analytical Review (Jul-Oct 2026)",
        fontsize=13.5,
        fontweight="bold",
        y=1.01,
    )
    fig.tight_layout()
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    """Initialize DB, run analytical queries and query-plan check, and save chart."""
    initialize_database()
    before_plan, after_plan = benchmark_query_plan()
    results = run_analytical_queries()
    print_board_report(results, before_plan, after_plan)
    plot_cfo_trends(results["status_pct"], results["running_total"])
    print(f"Saved database to: {DB_FILE.name}")
    print(f"Saved chart to   : charts/{CHART_FILE.name}")


if __name__ == "__main__":
    main()
