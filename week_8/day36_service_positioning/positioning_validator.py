"""Validate Day 36 positioning deliverables, verify referenced portfolio paths, and chart target budgets."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parents[1]
DATA_DIR = BASE_DIR / "data"
CHARTS_DIR = BASE_DIR / "charts"
POS_MD = BASE_DIR / "service_positioning.md"
CSV_OUT = DATA_DIR / "target_industries.csv"
CHART_OUT = CHARTS_DIR / "target_market_positioning_matrix.png"

TARGET_VERTICALS = [
    {
        "vertical": "Wholesale & Distribution",
        "budget_min_kes": 15000,
        "budget_max_kes": 45000,
        "turnaround_days": 5,
        "core_data_source": "Excel order books, SQLite/POS logs",
        "primary_buyer": "Sales Manager / Director",
    },
    {
        "vertical": "Retail & SME Service Hubs",
        "budget_min_kes": 15000,
        "budget_max_kes": 45000,
        "turnaround_days": 5,
        "core_data_source": "M-Pesa statements, WhatsApp/counter logs",
        "primary_buyer": "Founder / Ops Lead",
    },
    {
        "vertical": "NGOs, SACCOs & Schools",
        "budget_min_kes": 20000,
        "budget_max_kes": 50000,
        "turnaround_days": 5,
        "core_data_source": "Field CSVs, attendance & member exports",
        "primary_buyer": "Program Lead / Principal",
    },
]


def verify_positioning_assets() -> None:
    """Confirm positioning markdown headings and referenced portfolio deliverables exist."""
    text = POS_MD.read_text(encoding="utf-8")
    for required in (
        "What I Deliver Reliably Today",
        "Out of Scope / Not Offered Yet",
        "Primary Positioning Statement",
        "How I Work",
        "M-Pesa Business Tracker",
    ):
        assert required in text, f"Missing required section: {required}"

    proof_paths = [
        REPO_ROOT / "week_5" / "day25_mpesa_business_tracker" / "app.py",
        REPO_ROOT / "week_7" / "day35_delivery_and_retrospective" / "delivery_inkos" / "1_inkOS_Customer_Risk_Report.pdf",
        REPO_ROOT / "week_6" / "day30_business_analysis_report" / "output" / "otieno_executive_workbook.xlsx",
    ]
    for path in proof_paths:
        assert path.exists(), f"Missing referenced portfolio proof asset: {path}"


def build_positioning_chart(df: pd.DataFrame) -> None:
    """Render 300 DPI horizontal range bar chart of target Kenyan market KES project bands."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.sans-serif": ["DejaVu Sans"], "axes.edgecolor": "#CBD5E1"})

    fig, ax = plt.subplots(figsize=(10.5, 4.6), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")

    y = list(range(len(df)))
    widths = df["budget_max_kes"] - df["budget_min_kes"]
    colors = ["#0EA5E9", "#10B981", "#6366F1"]

    ax.barh(y, widths, left=df["budget_min_kes"], height=0.48, color=colors, edgecolor="#0F172A", linewidth=0.6)
    ax.scatter(df["budget_min_kes"], y, color="#0F172A", zorder=5, s=42)
    ax.scatter(df["budget_max_kes"], y, color="#0F172A", zorder=5, s=42)

    ax.set_yticks(y)
    ax.set_yticklabels(df["vertical"], fontsize=10, fontweight="bold", color="#1E293B")
    ax.invert_yaxis()
    ax.set_xlim(0, 69000)
    ax.set_xticks([0, 15000, 30000, 45000, 60000])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"KES {int(x):,}"))
    ax.set_xlabel("Typical Single-Engagement Scope Budget (KES)", fontsize=9.5, color="#334155")
    ax.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for idx, row in df.iterrows():
        label = f"KES {row['budget_min_kes']//1000}K - {row['budget_max_kes']//1000}K ({row['turnaround_days']}d delivery)"
        ax.text(
            row["budget_max_kes"] + 1200,
            idx,
            label,
            va="center",
            fontsize=9,
            fontweight="bold",
            color="#0F172A",
        )

    ax.set_title(
        "Kenya Target Verticals: KES 15K-50K Fixed-Scope Analytics Band With 5-Day Turnaround",
        fontsize=11.5,
        fontweight="bold",
        color="#0F172A",
        pad=12,
    )
    fig.tight_layout()
    fig.savefig(CHART_OUT, dpi=300)
    plt.close(fig)


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    verify_positioning_assets()
    df = pd.DataFrame(TARGET_VERTICALS)
    df.to_csv(CSV_OUT, index=False)
    build_positioning_chart(df)

    print("=== DAY 36 POSITIONING VALIDATION PASSED ===")
    print(df[["vertical", "budget_min_kes", "budget_max_kes", "turnaround_days"]].to_string(index=False))
    print(f"Saved CSV  : {CSV_OUT}")
    print(f"Saved Chart: {CHART_OUT}")


if __name__ == "__main__":
    main()
