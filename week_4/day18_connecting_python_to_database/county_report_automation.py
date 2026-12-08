"""Nairobi Wholesale Distributor - Automated Python-to-SQLite County Reporting.

Provides get_county_report(county, start_date, end_date) using parameterized
SQLite queries via pandas.read_sql_query, handles empty result sets gracefully,
persists an enriched orders table via DataFrame.to_sql(), and exports a 300 DPI
summary chart.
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
DB_FILE = DATA_DIR / "distributor_sales.db"
CHART_FILE = CHARTS_DIR / "october_county_product_revenue.png"

REPORT_COLUMNS = [
    "product",
    "total_orders",
    "total_quantity",
    "total_revenue_kes",
]


def initialize_database(schema_path: Path = SCHEMA_FILE, db_path: Path = DB_FILE) -> None:
    """Builds and seeds the SQLite database from schema_and_seed.sql."""
    if not schema_path.exists():
        raise FileNotFoundError(f"Missing SQL seed script: {schema_path}")

    sql_script = schema_path.read_text(encoding="utf-8")
    with sqlite3.connect(db_path) as conn:
        conn.executescript(sql_script)


def get_county_report(
    county: str,
    start_date: str,
    end_date: str,
    db_path: Path = DB_FILE,
) -> pd.DataFrame:
    """Return product-level order summary for a county and inclusive date range.

    Excludes cancelled orders. Returns an empty DataFrame with expected columns
    when no matching records exist.
    """
    query = """
        SELECT
            product,
            COUNT(*) AS total_orders,
            SUM(quantity) AS total_quantity,
            SUM(quantity * unit_price) AS total_revenue_kes
        FROM orders
        WHERE LOWER(county) = LOWER(?)
          AND order_date BETWEEN ? AND ?
          AND status != 'cancelled'
        GROUP BY product
        ORDER BY total_revenue_kes DESC, total_quantity DESC;
    """
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql_query(query, conn, params=(county.strip(), start_date, end_date))

    if df.empty:
        return pd.DataFrame(columns=REPORT_COLUMNS)
    return df


def enrich_and_persist_orders(db_path: Path = DB_FILE) -> pd.DataFrame:
    """Load active orders, categorize order size in pandas, and save back via to_sql."""
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql_query(
            """
            SELECT
                order_id,
                customer_name,
                county,
                product,
                quantity,
                unit_price,
                (quantity * unit_price) AS total_value,
                order_date,
                status
            FROM orders;
            """,
            conn,
        )
        df["revenue_tier"] = df["total_value"].apply(
            lambda val: "high" if val >= 80000 else ("mid" if val >= 40000 else "standard")
        )
        df.to_sql("orders_enriched", conn, if_exists="replace", index=False)
    return df


def print_report_case(county: str, start_date: str, end_date: str) -> pd.DataFrame:
    """Execute get_county_report and print either the table or an empty-state notice."""
    df = get_county_report(county, start_date, end_date)
    print(f"\n--- County Report: {county} ({start_date} to {end_date}) ---")
    if df.empty:
        print(f"No active orders found for '{county}' between {start_date} and {end_date}.")
    else:
        print(df.to_string(index=False))
        print(
            f"Total -> Orders: {int(df['total_orders'].sum())} | "
            f"Units: {int(df['total_quantity'].sum())} | "
            f"Revenue: KES {df['total_revenue_kes'].sum():,.2f}"
        )
    return df


def plot_october_comparison(
    county_frames: dict[str, pd.DataFrame],
    output_path: Path = CHART_FILE,
) -> None:
    """Render a 300 DPI grouped summary chart across tested October county reports."""
    totals = {
        county: df["total_revenue_kes"].sum()
        for county, df in county_frames.items()
        if not df.empty
    }
    ordered = sorted(totals.items(), key=lambda item: item[1], reverse=False)
    counties = [item[0] for item in ordered]
    revenues = [item[1] for item in ordered]

    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    bars = ax.barh(counties, revenues, color="#2E75B6", height=0.52)

    ax.set_title(
        "Active Distributor Revenue by County (October 2026)",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("Total Revenue (KES, excluding cancelled orders)", fontsize=10, labelpad=8)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"KES {x:,.0f}"))
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    max_val = max(revenues) if revenues else 1
    ax.set_xlim(0, max_val * 1.22)

    for bar, county in zip(bars, counties):
        val = bar.get_width()
        orders_cnt = int(county_frames[county]["total_orders"].sum())
        ax.text(
            val + max_val * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"KES {val:,.0f} ({orders_cnt} orders)",
            va="center",
            ha="left",
            fontsize=9,
            fontweight="bold",
            color="#1F4E79",
        )

    fig.tight_layout()
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    """Initialize DB, test multiple county/date filters, enrich table, and plot."""
    initialize_database()

    divider = "=" * 78
    print("\n" + divider)
    print("  NAIROBI WHOLESALE DISTRIBUTOR  |  PARAMETERIZED COUNTY REPORT")
    print(divider)

    # Test cases: 3 active county/date windows + 1 empty-result edge case
    nairobi_oct = print_report_case("Nairobi", "2026-10-01", "2026-10-31")
    mombasa_oct = print_report_case("Mombasa", "2026-10-01", "2026-10-31")
    kisumu_full = print_report_case("Kisumu", "2026-09-01", "2026-11-30")
    nakuru_oct = print_report_case("Nakuru", "2026-10-01", "2026-10-31")
    print_report_case("Turkana", "2026-10-01", "2026-10-31")

    enriched_df = enrich_and_persist_orders()
    print(f"\nPersisted {len(enriched_df)} rows to table 'orders_enriched' via DataFrame.to_sql().")
    print(divider + "\n")

    plot_october_comparison(
        {
            "Nairobi": nairobi_oct,
            "Mombasa": mombasa_oct,
            "Nakuru": nakuru_oct,
            "Kisumu": get_county_report("Kisumu", "2026-10-01", "2026-10-31"),
        }
    )
    print(f"Saved database to: {DB_FILE.name}")
    print(f"Saved chart to   : charts/{CHART_FILE.name}")


if __name__ == "__main__":
    main()
