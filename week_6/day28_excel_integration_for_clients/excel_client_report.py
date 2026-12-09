"""Day 28: Client-ready Excel integration with pandas and openpyxl.

Reads a multi-sheet regional workbook (Nairobi, Mombasa, Kisumu), aggregates
regional and product performance, writes a formatted multi-sheet Excel report
with bold headers, currency formatting, auto-fitted column widths, frozen
panes, and an embedded openpyxl BarChart, plus a companion 300 DPI PNG chart.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
CHARTS_DIR = BASE_DIR / "charts"

RAW_XLSX = DATA_DIR / "atieno_sales_raw.xlsx"
REPORT_XLSX = OUTPUT_DIR / "atieno_report.xlsx"
CHART_PNG = CHARTS_DIR / "atieno_regional_summary.png"


def generate_multi_sheet_workbook(target_path: Path = RAW_XLSX) -> Path:
    """Create a deterministic multi-sheet client sales workbook (Nairobi, Mombasa, Kisumu)."""
    target_path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(28)

    catalog = [
        ("Maize Flour 2kg", 135.0),
        ("Cooking Oil 5L", 920.0),
        ("Sugar 1kg", 145.0),
        ("Rice 25kg", 3350.0),
        ("Beans 2kg", 260.0),
    ]

    region_counts = {"Nairobi": 140, "Mombasa": 70, "Kisumu": 50}
    region_frames: dict[str, pd.DataFrame] = {}
    order_seq = 5001

    for county, n_rows in region_counts.items():
        rows = []
        for _ in range(n_rows):
            prod, unit_price = catalog[int(rng.integers(0, len(catalog)))]
            qty_mult = 1.25 if county == "Nairobi" else (1.05 if county == "Mombasa" else 0.9)
            qty = max(int(np.round(rng.integers(6, 45) * qty_mult)), 4)
            day = int(rng.integers(1, 31))
            rows.append({
                "order_id": f"AT-{order_seq}",
                "order_date": f"2026-11-{day:02d}",
                "county": county,
                "product": prod,
                "quantity": qty,
                "unit_price": unit_price,
                "channel": str(rng.choice(["M-Pesa Till", "Paybill", "Bank"], p=[0.55, 0.30, 0.15])),
            })
            order_seq += 1
        region_frames[county] = pd.DataFrame(rows)

    meta_df = pd.DataFrame([
        {"field": "Client", "value": "Atieno Wholesale Ltd"},
        {"field": "Period", "value": "November 2026"},
        {"field": "Currency", "value": "KES"},
    ])

    with pd.ExcelWriter(target_path, engine="openpyxl") as writer:
        for county, df in region_frames.items():
            df.to_excel(writer, sheet_name=county, index=False)
        meta_df.to_excel(writer, sheet_name="Summary", index=False)

    return target_path


def _style_worksheet(ws, currency_cols: tuple[int, ...], freeze_header: bool = True) -> None:
    """Apply navy header fill, white bold font, currency number formatting, and auto-fit widths."""
    header_fill = PatternFill("solid", fgColor="1F4E79")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center" if cell.column in currency_cols else "left", vertical="center")
    ws.row_dimensions[1].height = 24

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            if cell.column in currency_cols:
                cell.number_format = "#,##0"
                cell.alignment = Alignment(horizontal="right", vertical="center")

    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        ws.column_dimensions[get_column_letter(col[0].column)].width = max(max_len + 4, 12)

    if freeze_header:
        ws.freeze_panes = "A2"


def build_client_excel_report(raw_xlsx: Path = RAW_XLSX, report_xlsx: Path = REPORT_XLSX) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Read multi-sheet workbook, aggregate metrics, and write formatted Excel workbook with BarChart."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    sheets = pd.read_excel(raw_xlsx, sheet_name=None)

    regional_tabs = [sheets[name] for name in ("Nairobi", "Mombasa", "Kisumu") if name in sheets]
    all_data = pd.concat(regional_tabs, ignore_index=True)
    all_data["revenue_kes"] = all_data["quantity"] * all_data["unit_price"]

    regional_summary = (
        all_data.groupby("county", as_index=False)
        .agg(
            orders=("order_id", "count"),
            total_units=("quantity", "sum"),
            total_revenue_kes=("revenue_kes", "sum"),
            avg_order_kes=("revenue_kes", "mean"),
        )
        .sort_values("total_revenue_kes", ascending=False)
        .reset_index(drop=True)
    )
    regional_summary["avg_order_kes"] = regional_summary["avg_order_kes"].round(0)

    product_summary = (
        all_data.groupby("product", as_index=False)
        .agg(
            orders=("order_id", "count"),
            total_units=("quantity", "sum"),
            total_revenue_kes=("revenue_kes", "sum"),
        )
        .sort_values("total_revenue_kes", ascending=False)
        .reset_index(drop=True)
    )

    wb = Workbook()

    # Sheet 1: Regional Summary + embedded BarChart
    ws_reg = wb.active
    ws_reg.title = "Regional Summary"
    for row in dataframe_to_rows(regional_summary, index=False, header=True):
        ws_reg.append(row)
    _style_worksheet(ws_reg, currency_cols=(2, 3, 4, 5))

    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Revenue by County (KES)"
    chart.y_axis.title = "Total Revenue (KES)"
    chart.x_axis.title = "County"
    chart.legend = None
    chart.width = 16
    chart.height = 10

    data_ref = Reference(ws_reg, min_col=4, min_row=1, max_row=ws_reg.max_row)
    cats_ref = Reference(ws_reg, min_col=1, min_row=2, max_row=ws_reg.max_row)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    ws_reg.add_chart(chart, "G2")

    # Sheet 2: Product Breakdown
    ws_prod = wb.create_sheet(title="Product Breakdown")
    for row in dataframe_to_rows(product_summary, index=False, header=True):
        ws_prod.append(row)
    _style_worksheet(ws_prod, currency_cols=(2, 3, 4))

    # Sheet 3: Combined Order Data
    ws_data = wb.create_sheet(title="Cleaned Orders")
    export_cols = ["order_id", "order_date", "county", "product", "quantity", "unit_price", "revenue_kes", "channel"]
    for row in dataframe_to_rows(all_data[export_cols].sort_values(["order_date", "order_id"]), index=False, header=True):
        ws_data.append(row)
    _style_worksheet(ws_data, currency_cols=(5, 6, 7))

    wb.save(report_xlsx)
    return regional_summary, product_summary, all_data


def build_companion_png(regional_summary: pd.DataFrame, product_summary: pd.DataFrame) -> None:
    """Save a 300 DPI companion PNG matching the Excel workbook charts."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.0), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")

    bars = ax1.bar(regional_summary["county"], regional_summary["total_revenue_kes"], color=["#1F4E79", "#2E75B6", "#64748B"], width=0.52)
    ax1.set_title("Regional Revenue Summary (KES)", fontsize=12, fontweight="bold", color="#0F172A", pad=12)
    ax1.set_ylabel("Total Revenue (KES)", fontsize=10, color="#334155")
    max_r = regional_summary["total_revenue_kes"].max()
    ax1.set_ylim(0, max_r * 1.2)
    ax1.grid(axis="y", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for b, v in zip(bars, regional_summary["total_revenue_kes"]):
        ax1.text(b.get_x() + b.get_width() / 2, v + max_r * 0.025, f"KES {v:,.0f}", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#0F172A")

    prod_sorted = product_summary.sort_values("total_revenue_kes", ascending=True)
    hbars = ax2.barh(prod_sorted["product"], prod_sorted["total_revenue_kes"], color="#059669", height=0.56)
    ax2.set_title("Revenue by Product SKU", fontsize=12, fontweight="bold", color="#0F172A", pad=12)
    ax2.set_xlabel("Total Revenue (KES)", fontsize=10, color="#334155")
    max_p = prod_sorted["total_revenue_kes"].max()
    ax2.set_xlim(0, max_p * 1.28)
    ax2.grid(axis="x", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for b, v in zip(hbars, prod_sorted["total_revenue_kes"]):
        ax2.text(v + max_p * 0.02, b.get_y() + b.get_height() / 2, f"KES {v:,.0f}", va="center", ha="left", fontsize=9, color="#0F172A")

    fig.suptitle("Day 28: Atieno Wholesale Multi-Sheet Excel Report Summary", fontsize=13.5, fontweight="bold", color="#0F172A", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(CHART_PNG, dpi=300, facecolor="#FFFFFF")
    plt.close(fig)


def verify_workbook(report_xlsx: Path) -> None:
    """Verify the saved workbook opens cleanly and contains formatted sheets and chart."""
    wb = load_workbook(report_xlsx)
    assert wb.sheetnames == ["Regional Summary", "Product Breakdown", "Cleaned Orders"], f"Unexpected sheets: {wb.sheetnames}"
    ws_reg = wb["Regional Summary"]
    assert len(ws_reg._charts) == 1, "Missing embedded BarChart on Regional Summary"
    assert ws_reg["A1"].font.bold is True, "Header font should be bold"
    assert ws_reg.freeze_panes == "A2", "Freeze panes missing on Regional Summary"


def main() -> None:
    """Generate raw multi-sheet workbook if missing, build formatted Excel report, and verify."""
    if not RAW_XLSX.exists():
        generate_multi_sheet_workbook(RAW_XLSX)

    regional_summary, product_summary, all_data = build_client_excel_report(RAW_XLSX, REPORT_XLSX)
    verify_workbook(REPORT_XLSX)
    build_companion_png(regional_summary, product_summary)

    print(f"Combined Orders : {len(all_data)} rows across {regional_summary['county'].nunique()} regions")
    print("\nRegional Summary:")
    print(regional_summary.to_string(index=False))
    print("\nProduct Breakdown:")
    print(product_summary.to_string(index=False))
    print(f"\nVerified Excel Report : {REPORT_XLSX} (3 sheets + embedded BarChart)")
    print(f"Saved Companion PNG   : {CHART_PNG}")


if __name__ == "__main__":
    main()
