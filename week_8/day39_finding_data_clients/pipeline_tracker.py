"""Day 39 client pipeline CRM builder & monthly outreach funnel model."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
CHARTS_DIR = BASE_DIR / "charts"

CSV_OUT = DATA_DIR / "outreach_targets.csv"
XLSX_OUT = OUTPUT_DIR / "client_outreach_pipeline.xlsx"
CHART_OUT = CHARTS_DIR / "outreach_funnel_projection.png"

OUTREACH_SLOTS = [
    {
        "slot_id": "OUT-01",
        "channel": "LinkedIn DM",
        "target_segment": "SACCOs & LPO Lenders",
        "observation_hook": "Financing SME LPOs with spreadsheet/manual award checks",
        "recommended_tier": "2. Business Analysis (Premium) / Tier 02",
        "est_value_kes": 40000,
        "proof_url": "https://www.mwaaniasam.com/consulting/",
        "status": "Ready to Send (Manual)",
    },
    {
        "slot_id": "OUT-02",
        "channel": "Facebook (Biashara Kenya)",
        "target_segment": "Retail & SME Service Hubs",
        "observation_hook": "Post asking how to speed up Monday M-Pesa Till reconciliation",
        "recommended_tier": "3. Dashboard & Retainer (Basic)",
        "est_value_kes": 28000,
        "proof_url": "https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/",
        "status": "Ready to Send (Manual)",
    },
    {
        "slot_id": "OUT-03",
        "channel": "Upwork Proposal",
        "target_segment": "NGOs & Development Orgs",
        "observation_hook": "Listing requesting messy donor CSV cleaning + automated charts",
        "recommended_tier": "2. Business Analysis (Standard)",
        "est_value_kes": 25000,
        "proof_url": "https://github.com/mwaniasam/AI-masterclass2/tree/main/week_7/day32_data_acquisition_and_cleaning",
        "status": "Ready to Apply (Manual)",
    },
    {
        "slot_id": "OUT-04",
        "channel": "LinkedIn DM",
        "target_segment": "Wholesale & Distribution",
        "observation_hook": "Operations lead scaling multi-county depot deliveries",
        "recommended_tier": "2. Business Analysis (Standard)",
        "est_value_kes": 25000,
        "proof_url": "https://github.com/mwaniasam/AI-masterclass2/tree/main/week_6/day30_business_analysis_report",
        "status": "Ready to Send (Manual)",
    },
    {
        "slot_id": "OUT-05",
        "channel": "WhatsApp SME Community",
        "target_segment": "Retail & Campus Print/Services",
        "observation_hook": "Discussion on repeat walk-ins and M-Pesa fee leakage",
        "recommended_tier": "1. Data Cleaning & Audit (Standard)",
        "est_value_kes": 18000,
        "proof_url": "https://ai-masterclass2-brlappsretondyan96fjfec.streamlit.app/",
        "status": "Ready to Send (Manual)",
    },
]


def build_funnel_scenarios(monthly_touchpoints: int = 20, avg_deal_kes: int = 25000) -> pd.DataFrame:
    """Compute conservative, target, and strong monthly outreach conversion scenarios."""
    rows = []
    for name, reply_rate, close_from_reply in [
        ("Conservative (5% close)", 0.20, 0.25),
        ("System Baseline (10% close)", 0.25, 0.40),
        ("High-Fit Niche (15% close)", 0.30, 0.50),
    ]:
        replies = round(monthly_touchpoints * reply_rate, 1)
        clients = round(replies * close_from_reply, 1)
        revenue_kes = int(round(clients * avg_deal_kes))
        rows.append({
            "scenario": name,
            "monthly_touchpoints": monthly_touchpoints,
            "replies": replies,
            "closed_clients": clients,
            "avg_deal_kes": avg_deal_kes,
            "monthly_revenue_kes": revenue_kes,
        })
    return pd.DataFrame(rows)


def export_pipeline_workbook(targets: pd.DataFrame, funnel: pd.DataFrame) -> None:
    """Write formatted two-sheet CRM Excel workbook for manual outreach execution."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Day39 Outreach Queue"

    header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")

    headers = [
        "Slot ID",
        "Channel",
        "Target Segment",
        "Specific Observation Hook",
        "Recommended Tier",
        "Est. Value (KES)",
        "Proof URL",
        "Action Status",
    ]
    for c_i, h in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=c_i, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    cols = list(targets.columns)
    for r_i, (_, row) in enumerate(targets.iterrows(), start=2):
        for c_i, col in enumerate(cols, start=1):
            cell = ws.cell(row=r_i, column=c_i, value=row[col])
            if col == "est_value_kes":
                cell.number_format = "#,##0"

    ws.freeze_panes = "A2"
    for i, w in enumerate([10, 24, 26, 46, 32, 16, 48, 22], start=1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w

    # Sheet 2: Weekly Funnel Projections
    f_ws = wb.create_sheet(title="Monthly Funnel Math")
    f_headers = ["Scenario", "Touchpoints / Mo", "Replies", "Closed Clients", "Avg Deal (KES)", "Est. Monthly Rev (KES)"]
    for c_i, h in enumerate(f_headers, start=1):
        cell = f_ws.cell(row=1, column=c_i, value=h)
        cell.fill = header_fill
        cell.font = header_font
    for r_i, (_, row) in enumerate(funnel.iterrows(), start=2):
        vals = list(row.values)
        for c_i, v in enumerate(vals, start=1):
            cell = f_ws.cell(row=r_i, column=c_i, value=v)
            if c_i >= 5:
                cell.number_format = "#,##0"
    for i, w in enumerate([26, 16, 12, 15, 16, 22], start=1):
        f_ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w

    wb.save(XLSX_OUT)


def build_funnel_chart(targets: pd.DataFrame, funnel: pd.DataFrame) -> None:
    """Render 300 DPI two-panel outreach queue & monthly conversion chart."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.sans-serif": ["DejaVu Sans"], "axes.edgecolor": "#CBD5E1"})

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 5.1), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")

    # Panel 1: Immediate 5 Staged Outreach Slots (KES Opportunity)
    t_sorted = targets.sort_values("est_value_kes", ascending=True)
    y = range(len(t_sorted))
    bars1 = ax1.barh(y, t_sorted["est_value_kes"], color="#0EA5E9", height=0.55)
    ax1.set_yticks(list(y))
    ax1.set_yticklabels([f"{r['slot_id']} ({r['channel']})" for _, r in t_sorted.iterrows()], fontsize=8.8, color="#1E293B")
    ax1.set_xlim(0, t_sorted["est_value_kes"].max() * 1.28)
    ax1.set_xticks([0, 15000, 30000, 45000])
    ax1.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"KES {int(x):,}"))
    ax1.set_xlabel("Quoted Scope Potential (KES)", fontsize=9.5, color="#334155")
    ax1.set_title(f"5 Staged Outreach Slots (Total: KES {t_sorted['est_value_kes'].sum():,})", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    ax1.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for bar, (_, row) in zip(bars1, t_sorted.iterrows()):
        val = row["est_value_kes"]
        ax1.text(val + 900, bar.get_y() + bar.get_height() / 2, f"KES {val:,}", va="center", fontsize=8.5, fontweight="bold", color="#0F172A")

    # Panel 2: Monthly Cadence Conversion (20 Touchpoints/mo -> KES Revenue)
    colors2 = ["#94A3B8", "#0EA5E9", "#10B981"]
    short_labels = [s.replace(" (", "\n(") for s in funnel["scenario"]]
    bars2 = ax2.bar(short_labels, funnel["monthly_revenue_kes"], color=colors2, width=0.48)
    ax2.set_ylim(0, funnel["monthly_revenue_kes"].max() * 1.28)
    ax2.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"KES {int(x):,}"))
    ax2.set_title("20 Touchpoints/Mo Pipeline Yield (KES 25K Standard Avg)", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    ax2.tick_params(axis="x", labelsize=8.8, colors="#1E293B")
    ax2.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for bar, (_, row) in zip(bars2, funnel.iterrows()):
        val = row["monthly_revenue_kes"]
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            val + funnel["monthly_revenue_kes"].max() * 0.03,
            f"KES {val:,}\n({row['closed_clients']:.1f} clients/mo)",
            ha="center",
            fontsize=8.5,
            fontweight="bold",
            color="#0F172A",
        )

    fig.suptitle(
        "Day 39 Client Pipeline: KES 136,000 in 5 Staged Conversations & Steady 5/Week System",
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
    targets = pd.DataFrame(OUTREACH_SLOTS)
    assert len(targets) == 5, "Must define 5 immediate outreach targets"
    funnel = build_funnel_scenarios(monthly_touchpoints=20, avg_deal_kes=25000)

    targets.to_csv(CSV_OUT, index=False)
    export_pipeline_workbook(targets, funnel)
    build_funnel_chart(targets, funnel)

    print("=== DAY 39 OUTREACH PIPELINE GENERATED ===")
    print(f"  Staged outreach slots : {len(targets)} (KES {targets['est_value_kes'].sum():,} total scope potential)")
    print("\n--- Monthly 20-Touchpoint Funnel Math ---")
    print(funnel.to_string(index=False))
    print(f"\nSaved CSV  : {CSV_OUT}")
    print(f"Saved Excel: {XLSX_OUT}")
    print(f"Saved Chart: {CHART_OUT}")


if __name__ == "__main__":
    main()
