"""Day 40 Track B final readiness audit across Weeks 4-8 + 90-day launch roadmap chart."""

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

INV_CSV = DATA_DIR / "track_b_completion_inventory.csv"
ROADMAP_CSV = DATA_DIR / "ninety_day_roadmap.csv"
CHART_OUT = CHARTS_DIR / "ninety_day_launch_roadmap.png"

WEEK_DIRS = [
    ("Week 1", "week_1", "APIs, CLI Tools & Browser Fetch"),
    ("Week 2", "week_2", "Python Packaging, Scheduling & Docs"),
    ("Week 3", "week_3", "Pandas EDA & Kenyan Market Analytics (Days 11-15)"),
    ("Week 4", "week_4", "SQL, Joins, Python DB & Kisumu Fish SQL (Days 16-20)"),
    ("Week 5", "week_5", "Streamlit Dashboards & M-Pesa Tracker (Days 21-25)"),
    ("Week 6", "week_6", "Business Cleaning, KPIs, Excel & Deck (Days 26-30)"),
    ("Week 7", "week_7", "inklessHQ Juja (inkOS) Client Engagement (Days 31-35)"),
    ("Week 8", "week_8", "Positioning, Portfolio, Pricing, Outreach & Launch (Days 36-40)"),
]

NINETY_DAY_TARGETS = [
    {"month": "Month 1", "milestone": "First Paid Build", "new_project_kes": 25000, "retainer_kes": 0, "total_kes": 25000, "touchpoints": 20},
    {"month": "Month 2", "milestone": "Delivery + Referral", "new_project_kes": 40000, "retainer_kes": 0, "total_kes": 40000, "touchpoints": 20},
    {"month": "Month 3", "milestone": "Build + Retainer", "new_project_kes": 40000, "retainer_kes": 12000, "total_kes": 52000, "touchpoints": 20},
    {"month": "Big Anchor", "milestone": "NGO / SACCO", "new_project_kes": 80000, "retainer_kes": 12000, "total_kes": 92000, "touchpoints": 25},
]


def audit_all_weeks() -> pd.DataFrame:
    """Count verified artifacts across Weeks 1-8 on disk."""
    rows = []
    for label, rel, focus in WEEK_DIRS:
        p = REPO_ROOT / rel
        assert p.exists(), f"Missing completed course directory: {p}"
        py_files = list(p.rglob("*.py"))
        charts = list(p.rglob("*.png"))
        workbooks = list(p.rglob("*.xlsx"))
        pdfs = list(p.rglob("*.pdf"))
        notes = list(p.rglob("*.md"))
        rows.append({
            "week": label,
            "folder": rel,
            "focus": focus,
            "py_scripts": len(py_files),
            "charts_png": len(charts),
            "excel_xlsx": len(workbooks),
            "pdf_reports": len(pdfs),
            "markdown_docs": len(notes),
        })
    return pd.DataFrame(rows)


def build_roadmap_chart(roadmap: pd.DataFrame) -> None:
    """Render 300 DPI stacked bar chart of 90-day monthly target ramp & cumulative revenue."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.sans-serif": ["DejaVu Sans"], "axes.edgecolor": "#CBD5E1"})

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.2), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")

    # Left panel: Monthly Target Breakdown (Project Builds vs Monthly Retainer)
    x = list(range(len(roadmap)))
    ax1.bar(x, roadmap["new_project_kes"], width=0.50, color="#0EA5E9", label="Fixed-Scope Builds")
    ax1.bar(x, roadmap["retainer_kes"], bottom=roadmap["new_project_kes"], width=0.50, color="#10B981", label="Recurring Retainer")
    ax1.set_xticks(x)
    ax1.set_xticklabels([f"{r['month']}\n({r['milestone']})" for _, r in roadmap.iterrows()], fontsize=8.4, color="#1E293B")
    ax1.set_ylim(0, roadmap["total_kes"].max() * 1.24)
    ax1.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"KES {int(v):,}"))
    ax1.set_ylabel("Monthly Target Revenue (KES)", fontsize=9.5, color="#334155")
    ax1.set_title("90-Day Commercial Target + Anchor Goal", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    ax1.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="upper left", frameon=True, facecolor="#F8FAFC", edgecolor="#E2E8F0", fontsize=8.5)
    for i, (_, r) in enumerate(roadmap.iterrows()):
        ax1.text(i, r["total_kes"] + 2500, f"KES {r['total_kes']:,}", ha="center", fontsize=8.8, fontweight="bold", color="#0F172A")

    # Right panel: Cumulative Target Revenue Trajectory
    roadmap_cum = roadmap["total_kes"].cumsum()
    ax2.plot(x, roadmap_cum, marker="o", linewidth=2.6, markersize=7, color="#0F172A")
    ax2.fill_between(x, roadmap_cum, color="#0EA5E9", alpha=0.14)
    ax2.set_xticks(x)
    ax2.set_xticklabels(roadmap["month"].tolist(), fontsize=9, color="#1E293B")
    ax2.set_xlim(-0.32, 3.32)
    ax2.set_ylim(0, roadmap_cum.max() * 1.24)
    ax2.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"KES {int(v):,}"))
    ax2.set_title("Cumulative Revenue Across Launch Milestones", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    ax2.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for i, val in enumerate(roadmap_cum):
        ax2.text(i, val + roadmap_cum.max() * 0.04, f"KES {int(val):,}", ha="center", fontsize=8.8, fontweight="bold", color="#0369A1")

    fig.suptitle(
        "Day 40 Launch Plan: Path From First KES 25K Build to Recurring Retainer & Anchor Pipeline",
        fontsize=11.8,
        fontweight="bold",
        color="#0F172A",
        y=0.98,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(CHART_OUT, dpi=300)
    plt.close(fig)


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    inv = audit_all_weeks()
    roadmap = pd.DataFrame(NINETY_DAY_TARGETS)

    inv.to_csv(INV_CSV, index=False)
    roadmap.to_csv(ROADMAP_CSV, index=False)
    build_roadmap_chart(roadmap)

    print("=== TRACK B (WEEKS 1-8) FINAL REPOSITORY INVENTORY ===")
    print(inv[["week", "py_scripts", "charts_png", "excel_xlsx", "pdf_reports", "markdown_docs"]].to_string(index=False))
    print(
        f"\nTotals -> {inv['py_scripts'].sum()} Python scripts | "
        f"{inv['charts_png'].sum()} PNG charts | "
        f"{inv['excel_xlsx'].sum()} Excel workbooks | "
        f"{inv['pdf_reports'].sum()} PDF deliverables | "
        f"{inv['markdown_docs'].sum()} Markdown docs"
    )
    print(f"Saved Inventory: {INV_CSV}")
    print(f"Saved Roadmap  : {ROADMAP_CSV}")
    print(f"Saved Chart    : {CHART_OUT}")


if __name__ == "__main__":
    main()
