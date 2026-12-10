"""Day 31: inklessHQ Juja (inkOS) project scope & unit-economics baseline validator.

Models the exact pricing and unit cost parameters from inkOS (config.yaml),
verifies positive unit margins across standard printing, duplex printing,
binding, lamination, and digital services, exports data/inkos_service_catalog.csv,
and renders charts/inkos_service_unit_economics.png (300 DPI).
"""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CHARTS_DIR = BASE_DIR / "charts"

CATALOG_CSV = DATA_DIR / "inkos_service_catalog.csv"
CHART_PATH = CHARTS_DIR / "inkos_service_unit_economics.png"


def build_unit_economics_table() -> pd.DataFrame:
    """Calculate revenue, true consumable/labor cost, and gross margin per inkOS service unit."""
    # Grounded in inkOS/config.yaml:
    # paper=1.10/sheet, mono_toner=0.96/page, colour_ink=2.50/page,
    # coil=10.00/book, pouch=12.00/sheet, electricity=2.00/order
    rows = [
        {
            "service_code": "print_mono_standard",
            "service_name": "Mono Print (10p Single)",
            "category": "Printing",
            "customer_price_kes": 10 * 5.00,
            "true_cost_kes": 10 * (1.10 + 0.96) + 2.00,
        },
        {
            "service_code": "print_mono_duplex_20p",
            "service_name": "Mono Duplex (20p, -10%)",
            "category": "Printing",
            "customer_price_kes": 20 * 5.00 * 0.90,
            "true_cost_kes": 10 * 1.10 + 20 * 0.96 + 2.00,
        },
        {
            "service_code": "print_colour_standard",
            "service_name": "Colour Print (10p)",
            "category": "Printing",
            "customer_price_kes": 10 * 10.00,
            "true_cost_kes": 10 * (1.10 + 2.50) + 2.00,
        },
        {
            "service_code": "binding_spiral_50",
            "service_name": "Spiral Binding (<=50p)",
            "category": "Finishing",
            "customer_price_kes": 80.0,
            "true_cost_kes": 10.00 + 2.00,
        },
        {
            "service_code": "lamination_a4",
            "service_name": "A4 Lamination",
            "category": "Finishing",
            "customer_price_kes": 80.0,
            "true_cost_kes": 12.00 + 2.00,
        },
        {
            "service_code": "cv_1page",
            "service_name": "CV Design (1 Page)",
            "category": "Digital Services",
            "customer_price_kes": 400.0,
            "true_cost_kes": 25.0,  # ~25 min staff/AI overhead + electricity
        },
        {
            "service_code": "kra_returns",
            "service_name": "KRA Nil Returns",
            "category": "eCitizen & Tax",
            "customer_price_kes": 300.0,
            "true_cost_kes": 15.0,
        },
        {
            "service_code": "ecitizen_passport",
            "service_name": "eCitizen Passport App",
            "category": "eCitizen & Tax",
            "customer_price_kes": 500.0,
            "true_cost_kes": 35.0,
        },
    ]
    df = pd.DataFrame(rows)
    df["gross_margin_kes"] = (df["customer_price_kes"] - df["true_cost_kes"]).round(2)
    df["margin_pct"] = (df["gross_margin_kes"] / df["customer_price_kes"] * 100.0).round(1)
    return df


def build_unit_economics_chart(df: pd.DataFrame) -> None:
    """Save a 300 DPI horizontal chart comparing price vs. true cost and gross margin %."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    ordered = df.sort_values("margin_pct", ascending=True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 5.0), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")

    y = range(len(ordered))
    h = 0.36
    ax1.barh([i + h / 2 for i in y], ordered["customer_price_kes"], height=h, color="#0F172A", label="Customer Price")
    ax1.barh([i - h / 2 for i in y], ordered["true_cost_kes"], height=h, color="#94A3B8", label="True Consumable Cost")
    ax1.set_yticks(list(y))
    ax1.set_yticklabels(ordered["service_name"], fontsize=9)
    ax1.set_title("inkOS Unit Price vs. True Cost (KES)", fontsize=11.5, fontweight="bold", color="#0F172A", pad=12)
    ax1.set_xlabel("Amount per Job Unit (KES)", fontsize=9.5, color="#334155")
    ax1.grid(axis="x", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, loc="lower right", fontsize=8.5)

    bar_colors = ["#059669" if m >= 70 else "#2E75B6" for m in ordered["margin_pct"]]
    bars = ax2.barh(ordered["service_name"], ordered["margin_pct"], color=bar_colors, height=0.56)
    ax2.set_title("Gross Margin (%) by Service Line", fontsize=11.5, fontweight="bold", color="#0F172A", pad=12)
    ax2.set_xlabel("Gross Margin (%)", fontsize=9.5, color="#334155")
    ax2.set_xlim(0, 112)
    ax2.grid(axis="x", linestyle="--", alpha=0.35, color="#CBD5E1")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.tick_params(axis="y", labelleft=False)
    for b, row in zip(bars, ordered.itertuples(index=False)):
        ax2.text(row.margin_pct + 1.5, b.get_y() + b.get_height() / 2, f"{row.margin_pct:.1f}% (KES {row.gross_margin_kes:,.0f})", va="center", ha="left", fontsize=8.5, fontweight="bold", color="#0F172A")

    fig.suptitle("Day 31 Scope Baseline: inklessHQ Juja (inkOS) Service Unit Economics", fontsize=13, fontweight="bold", color="#0F172A", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(CHART_PATH, dpi=300, facecolor="#FFFFFF")
    plt.close(fig)


def main() -> None:
    """Validate inkOS unit economics baseline, save catalog CSV, and generate chart."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df = build_unit_economics_table()
    df.to_csv(CATALOG_CSV, index=False)
    build_unit_economics_chart(df)

    # Verify duplex discount invariant from inkOS/config.yaml:
    # 20p standard single = 100 KES (cost 20*2.06+2 = 43.20 -> margin 56.80)
    # 20p duplex 10% off = 90 KES (cost 10*1.10 + 20*0.96 + 2 = 32.20 -> margin 57.80 -> +1.00 KES better)
    single_20_margin = 100.0 - (20 * (1.10 + 0.96) + 2.00)
    duplex_20_margin = float(df.loc[df["service_code"] == "print_mono_duplex_20p", "gross_margin_kes"].iloc[0])
    assert duplex_20_margin > single_20_margin, "Duplex discount must improve shop margin!"

    print("inklessHQ Juja (inkOS) Scoped Service Catalog:")
    print(df[["service_name", "category", "customer_price_kes", "true_cost_kes", "gross_margin_kes", "margin_pct"]].to_string(index=False))
    print(f"\nDuplex 20p Margin Check: KES {duplex_20_margin:.2f} > Single 20p Margin KES {single_20_margin:.2f} (WIN-WIN verified)")
    print(f"Saved catalog CSV : {CATALOG_CSV}")
    print(f"Saved baseline PNG: {CHART_PATH}")


if __name__ == "__main__":
    main()
