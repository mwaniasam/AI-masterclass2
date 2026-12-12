"""Day 38 service menu (3 offerings x 3 tiers) & quote calculator referencing mwaaniasam.com/consulting/."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CHARTS_DIR = BASE_DIR / "charts"
CSV_OUT = DATA_DIR / "service_menu_3x3.csv"
CHART_OUT = CHARTS_DIR / "pricing_tiers_comparison.png"

# Reference parameters from mwaaniasam.com/consulting/ (never modifies external site)
KES_PER_USD = 129.5
USD_FLOOR = 150.0
KES_STEP = 500

SERVICE_MENU = [
    # Offering 1: Data Cleaning & Audit Pipeline
    {
        "offering": "1. Data Cleaning & Audit",
        "tier": "Basic",
        "kes_price": 10000,
        "usd_ref": 100,
        "turnaround_days": 2,
        "est_hours": 4.0,
        "deliverables": "Clean CSV + audit counts (no analysis or charts)",
    },
    {
        "offering": "1. Data Cleaning & Audit",
        "tier": "Standard",
        "kes_price": 18000,
        "usd_ref": 150,
        "turnaround_days": 3,
        "est_hours": 6.5,
        "deliverables": "Reusable Python clean.py + Data Quality PDF + 1 revision",
    },
    {
        "offering": "1. Data Cleaning & Audit",
        "tier": "Premium",
        "kes_price": 28000,
        "usd_ref": 250,
        "turnaround_days": 4,
        "est_hours": 9.5,
        "deliverables": "Multi-sheet Excel/SQLite pipeline + scheduled CLI + validation suite",
    },
    # Offering 2: One-Time Business Analysis & Executive Report
    {
        "offering": "2. Business Analysis & Report",
        "tier": "Basic",
        "kes_price": 15000,
        "usd_ref": 150,
        "turnaround_days": 4,
        "est_hours": 7.0,
        "deliverables": "3 findings + 3 charts (300 DPI) + action Excel sheet",
    },
    {
        "offering": "2. Business Analysis & Report",
        "tier": "Standard",
        "kes_price": 25000,
        "usd_ref": 250,
        "turnaround_days": 5,
        "est_hours": 11.0,
        "deliverables": "Clean + analysis + 4-page PDF report + 5-slide deck + Excel list",
    },
    {
        "offering": "2. Business Analysis & Report",
        "tier": "Premium",
        "kes_price": 40000,
        "usd_ref": 350,
        "turnaround_days": 5,
        "est_hours": 16.0,
        "deliverables": "Full Week-7 inkOS scope: Report + Deck + Excel + Dashboard + 30m call",
    },
    # Offering 3: Interactive Dashboard & Recurring Retainer
    {
        "offering": "3. Dashboard & Retainer",
        "tier": "Basic",
        "kes_price": 28000,
        "usd_ref": 250,
        "turnaround_days": 5,
        "est_hours": 12.0,
        "deliverables": "Live mobile-ready Streamlit dashboard + CSV upload + Cloud link",
    },
    {
        "offering": "3. Dashboard & Retainer",
        "tier": "Standard",
        "kes_price": 45000,
        "usd_ref": 400,
        "turnaround_days": 7,
        "est_hours": 18.0,
        "deliverables": "Multi-tab Plotly Streamlit app + Excel export + report + walkthrough",
    },
    {
        "offering": "3. Dashboard & Retainer",
        "tier": "Premium",
        "kes_price": 12000,
        "usd_ref": 300,
        "turnaround_days": 30,
        "est_hours": 5.0,
        "deliverables": "Monthly refresh (KES 12K/mo SME | $300/mo consulting retainer)",
    },
]


def round_kes(amount: float, step: int = KES_STEP) -> int:
    """Round KES quotes cleanly to nearest 500 KES."""
    return max(int(round(amount / step) * step), step)


def calculate_consulting_quote(
    hours: float,
    usd_rate: float = 40.0,
    complexity: float = 1.0,
    buffer_pct: float = 0.30,
) -> dict[str, float]:
    """Replicate mwaaniasam.com/consulting quote engine with Week-7 30% buffer."""
    base_usd = hours * usd_rate
    with_cx = base_usd * complexity
    total_usd = max(with_cx * (1.0 + buffer_pct), USD_FLOOR)
    total_kes = round_kes(total_usd * KES_PER_USD)
    deposit_pct = 1.0 if total_usd < 200 else 0.5
    return {
        "hours": hours,
        "usd_rate": usd_rate,
        "complexity": complexity,
        "buffer_pct": buffer_pct,
        "total_usd": round(total_usd, 2),
        "total_kes": total_kes,
        "deposit_usd": round(total_usd * deposit_pct, 2),
        "deposit_kes": round_kes(total_kes * deposit_pct),
    }


def build_pricing_chart(df: pd.DataFrame) -> None:
    """Render 300 DPI grouped bar chart of 3 offerings x 3 pricing tiers in KES."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.sans-serif": ["DejaVu Sans"], "axes.edgecolor": "#CBD5E1"})

    offerings = [
        "1. Data Cleaning & Audit",
        "2. Business Analysis & Report",
        "3. Dashboard & Retainer",
    ]
    tiers = ["Basic", "Standard", "Premium"]
    tier_colors = {"Basic": "#94A3B8", "Standard": "#0EA5E9", "Premium": "#10B981"}

    pivot = df.pivot(index="offering", columns="tier", values="kes_price").reindex(offerings)[tiers]

    fig, ax = plt.subplots(figsize=(11.5, 5.2), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")

    x = list(range(len(offerings)))
    width = 0.25
    offsets = [-width, 0.0, width]

    for tier, offset in zip(tiers, offsets):
        vals = pivot[tier].tolist()
        bars = ax.bar([i + offset for i in x], vals, width=width, color=tier_colors[tier], label=tier)
        for bar, val, off in zip(bars, vals, [offering for offering in offerings]):
            suffix = "/mo" if (off == "3. Dashboard & Retainer" and tier == "Premium") else ""
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                val + 1100,
                f"KES {val // 1000}K{suffix}",
                ha="center",
                fontsize=8.3,
                fontweight="bold",
                color="#0F172A",
            )

    ax.set_xticks(x)
    ax.set_xticklabels(offerings, fontsize=10, fontweight="bold", color="#1E293B")
    ax.set_ylim(0, 54000)
    ax.set_yticks([0, 10000, 20000, 30000, 40000, 50000])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"KES {int(v):,}"))
    ax.set_ylabel("Fixed-Scope Price (KES)", fontsize=9.5, color="#334155")
    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(title="Package Tier", loc="upper left", frameon=True, facecolor="#F8FAFC", edgecolor="#E2E8F0")

    ax.set_title(
        "Day 38 Service Menu: Three Offerings x Three Tiers Anchored Below Consulting Tier 01-02",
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
    df = pd.DataFrame(SERVICE_MENU)
    assert len(df) == 9, "Service menu must contain 3 offerings x 3 tiers = 9 rows"
    df["effective_kes_per_hr"] = (df["kes_price"] / df["est_hours"]).round(0).astype(int)
    df.to_csv(CSV_OUT, index=False)
    build_pricing_chart(df)

    # Sample quote checks (referencing mwaaniasam.com/consulting logic + Week-7 30% buffer)
    q_sme_audit = calculate_consulting_quote(hours=4.0, usd_rate=30.0, complexity=1.0, buffer_pct=0.30)
    q_remote_api = calculate_consulting_quote(hours=16.0, usd_rate=40.0, complexity=1.3, buffer_pct=0.20)

    print("=== DAY 38 SERVICE MENU (3 OFFERINGS x 3 TIERS) ===")
    print(df[["offering", "tier", "kes_price", "usd_ref", "turnaround_days", "effective_kes_per_hr"]].to_string(index=False))
    print("\n=== CONSULTING REFERENCE QUOTE CHECKS ===")
    print(f"  SME Audit Floor Quote  : ${q_sme_audit['total_usd']:.0f} (KES {q_sme_audit['total_kes']:,} | deposit KES {q_sme_audit['deposit_kes']:,})")
    print(f"  Remote Complex 16h Build: ${q_remote_api['total_usd']:.0f} (KES {q_remote_api['total_kes']:,} | 50% deposit ${q_remote_api['deposit_usd']:.0f})")
    print(f"\nSaved CSV  : {CSV_OUT}")
    print(f"Saved Chart: {CHART_OUT}")


if __name__ == "__main__":
    main()
