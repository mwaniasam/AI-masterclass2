"""Nairobi NGO Nutrition Program - Automated Weekly HTML Report Generator (Day 24).

Reads ngo_nutrition_outcomes.csv, renders three 300 DPI PNG charts, embeds them
as base64 data URIs into a self-contained dated HTML report (report_YYYY-MM-DD.html),
and supports scheduled execution every Monday at 07:00 via the schedule library.
"""

import argparse
import base64
import datetime as dt
import html
import logging
from pathlib import Path
import time
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import schedule
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "ngo_nutrition_outcomes.csv"
CHARTS_DIR = BASE_DIR / "charts"
REPORTS_DIR = BASE_DIR / "reports"
LOG_FILE = BASE_DIR / "report_scheduler.log"


def configure_logging() -> None:
    """Configure file and console logging for automated report runs."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def analyze_and_chart(csv_path: Path = DATA_FILE) -> tuple[dict, list[tuple[str, Path]]]:
    """Load fresh nutrition CSV, compute KPIs, and render 3 PNG charts."""
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing nutrition CSV: {csv_path}")

    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(csv_path)

    county_means = df.groupby("county")["weight_gain_kg"].mean().sort_values(ascending=False)
    age_means = df.groupby("participant_age_group")["weight_gain_kg"].mean().sort_values(ascending=False)
    slope, intercept, r_val, _, _ = stats.linregress(df["sessions_attended"], df["weight_gain_kg"])

    metrics = {
        "total_participants": int(len(df)),
        "avg_gain_kg": float(df["weight_gain_kg"].mean()),
        "avg_sessions": float(df["sessions_attended"].mean()),
        "top_county": str(county_means.index[0]),
        "top_county_gain": float(county_means.iloc[0]),
        "lowest_county": str(county_means.index[-1]),
        "lowest_county_gain": float(county_means.iloc[-1]),
        "top_age_group": str(age_means.index[0]),
        "top_age_gain": float(age_means.iloc[0]),
        "attendance_corr": float(r_val),
        "gain_per_session": float(slope),
    }

    chart_specs: list[tuple[str, Path]] = []

    # Chart 1: County weight gain
    c_sorted = county_means.sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(8.5, 4.0))
    colors = ["#1F4E79" if c == c_sorted.index[-1] else "#9BB7D4" for c in c_sorted.index]
    bars = ax.barh(c_sorted.index, c_sorted.values, color=colors, height=0.52)
    ax.set_title("Average Weight Gain by County (kg)", fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel("Average Weight Gain (kg)", fontsize=9.5)
    ax.set_xlim(0, c_sorted.max() * 1.22)
    ax.grid(axis="x", linestyle=":", alpha=0.4)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 0.08, bar.get_y() + bar.get_height() / 2, f"{w:.2f} kg", va="center", fontsize=9, fontweight="bold")
    c1_path = CHARTS_DIR / "county_weight_gain.png"
    fig.tight_layout()
    fig.savefig(c1_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    chart_specs.append(("County Performance Comparison", c1_path))

    # Chart 2: Attendance vs weight gain
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    x = df["sessions_attended"].to_numpy()
    y = df["weight_gain_kg"].to_numpy()
    ax.scatter(x, y, color="#2E75B6", alpha=0.65, edgecolors="white", linewidth=0.5, s=40)
    x_line = np.linspace(x.min(), x.max(), 100)
    ax.plot(x_line, slope * x_line + intercept, color="#1F4E79", linewidth=2.2)
    ax.set_title(f"Clinic Attendance vs. Weight Gain (r = {r_val:.2f})", fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel("Sessions Attended", fontsize=9.5)
    ax.set_ylabel("Weight Gain (kg)", fontsize=9.5)
    ax.grid(True, linestyle=":", alpha=0.4)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    c2_path = CHARTS_DIR / "attendance_vs_gain.png"
    fig.tight_layout()
    fig.savefig(c2_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    chart_specs.append(("Session Attendance Impact", c2_path))

    # Chart 3: Age group outcomes
    fig, ax = plt.subplots(figsize=(8.5, 4.0))
    a_colors = ["#1F4E79" if i == 0 else "#9BB7D4" for i in range(len(age_means))]
    bars3 = ax.bar(age_means.index, age_means.values, color=a_colors, width=0.48)
    ax.set_title("Average Weight Gain by Participant Age Group (kg)", fontsize=12, fontweight="bold", pad=10)
    ax.set_ylabel("Average Weight Gain (kg)", fontsize=9.5)
    ax.set_ylim(0, age_means.max() * 1.22)
    ax.grid(axis="y", linestyle=":", alpha=0.4)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for bar in bars3:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 0.08, f"{h:.2f} kg", ha="center", va="bottom", fontsize=9, fontweight="bold")
    c3_path = CHARTS_DIR / "age_group_weight_gain.png"
    fig.tight_layout()
    fig.savefig(c3_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    chart_specs.append(("Outcomes by Age Cohort", c3_path))

    return metrics, chart_specs


def encode_png_base64(png_path: Path) -> str:
    """Read a PNG file and return a base64-encoded ASCII string."""
    return base64.b64encode(png_path.read_bytes()).decode("ascii")


def build_html_report(
    metrics: dict,
    chart_specs: list[tuple[str, Path]],
    report_date: dt.date,
    generated_at: dt.datetime,
) -> Path:
    """Build a self-contained HTML report with all charts embedded as base64."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    date_iso = report_date.strftime("%Y-%m-%d")
    readable_ts = generated_at.strftime("%A %d %B %Y at %H:%M")

    chart_blocks = []
    for title, png_path in chart_specs:
        b64 = encode_png_base64(png_path)
        safe_title = html.escape(title)
        chart_blocks.append(
            f"""
            <section class="chart-card">
              <h3>{safe_title}</h3>
              <img src="data:image/png;base64,{b64}" alt="{safe_title}">
            </section>
            """
        )

    summary_paragraph = (
        f"Across {metrics['total_participants']} active nutrition program enrollees, "
        f"participants achieved an overall average weight gain of {metrics['avg_gain_kg']:.2f} kg "
        f"over an average of {metrics['avg_sessions']:.1f} clinic visits. "
        f"{html.escape(metrics['top_county'])} led regional recovery at {metrics['top_county_gain']:.2f} kg "
        f"compared to {html.escape(metrics['lowest_county'])} at {metrics['lowest_county_gain']:.2f} kg, "
        f"while attendance remains strongly linked to recovery outcomes (r = {metrics['attendance_corr']:.2f}, "
        f"~{metrics['gain_per_session']:.2f} kg per added visit) and the {html.escape(metrics['top_age_group'])} "
        f"cohort posted the highest mean gain at {metrics['top_age_gain']:.2f} kg."
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>NGO Nutrition Weekly Report - {date_iso}</title>
  <style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; color: #1a1a1a; background: #f5f7fa; margin: 0; padding: 24px; }}
    .container {{ max-width: 920px; margin: 0 auto; background: #ffffff; border-radius: 10px; padding: 32px; box-shadow: 0 2px 12px rgba(0,0,0,0.06); }}
    header {{ border-bottom: 2px solid #e3ebf3; padding-bottom: 16px; margin-bottom: 22px; }}
    .eyebrow {{ font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: #2E75B6; }}
    h1 {{ margin: 6px 0 4px 0; color: #1F4E79; font-size: 26px; }}
    .timestamp {{ font-size: 13px; color: #555; }}
    .kpi-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin: 20px 0; }}
    .kpi {{ background: #f7f9fc; border: 1px solid #d7e3f0; border-radius: 8px; padding: 14px 16px; }}
    .kpi-label {{ font-size: 12px; color: #555; text-transform: uppercase; letter-spacing: 0.04em; }}
    .kpi-value {{ font-size: 22px; font-weight: 700; color: #1F4E79; margin-top: 4px; }}
    .summary {{ background: #edf4fb; border-left: 4px solid #1F4E79; padding: 14px 18px; border-radius: 0 6px 6px 0; line-height: 1.65; font-size: 15px; margin: 20px 0 28px 0; }}
    .chart-card {{ border: 1px solid #e0e7ef; border-radius: 8px; padding: 16px 20px; margin-bottom: 22px; page-break-inside: avoid; }}
    .chart-card h3 {{ margin: 0 0 12px 0; font-size: 16px; color: #1F4E79; }}
    .chart-card img {{ width: 100%; height: auto; display: block; }}
    footer {{ font-size: 12px; color: #666; border-top: 1px solid #e3ebf3; padding-top: 12px; margin-top: 24px; }}
    @media print {{
      body {{ background: #ffffff; padding: 0; }}
      .container {{ box-shadow: none; padding: 12px; }}
    }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div class="eyebrow">Nairobi NGO Nutrition Program &middot; Weekly Director Briefing</div>
      <h1>Program Outcomes Report ({date_iso})</h1>
      <div class="timestamp">Generated: {html.escape(readable_ts)}</div>
    </header>

    <section class="kpi-grid">
      <div class="kpi">
        <div class="kpi-label">Active Enrollees</div>
        <div class="kpi-value">{metrics['total_participants']}</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">Mean Weight Gain</div>
        <div class="kpi-value">{metrics['avg_gain_kg']:.2f} kg</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">Top County</div>
        <div class="kpi-value">{html.escape(metrics['top_county'])} ({metrics['top_county_gain']:.2f} kg)</div>
      </div>
    </section>

    <section class="summary">
      <strong>Executive Summary:</strong> {summary_paragraph}
    </section>

    {"".join(chart_blocks)}

    <footer>
      Self-contained automated HTML report. Safe to forward or print directly with no external image files required.
    </footer>
  </div>
</body>
</html>
"""

    out_path = REPORTS_DIR / f"report_{date_iso}.html"
    out_path.write_text(html_doc, encoding="utf-8")
    return out_path


def run_report_job(target_date: dt.date | None = None) -> Path:
    """Execute one full report generation cycle and log the output."""
    now = dt.datetime.now()
    report_date = target_date or now.date()
    metrics, charts = analyze_and_chart()
    out_path = build_html_report(metrics, charts, report_date=report_date, generated_at=now)
    logging.info("Generated self-contained report: %s", out_path.name)
    return out_path


def start_monday_scheduler() -> None:
    """Schedule weekly Monday 07:00 report execution indefinitely."""
    schedule.every().monday.at("07:00").do(run_report_job)
    logging.info("Scheduler active: Monday at 07:00. Press Ctrl+C to stop.")
    while True:
        schedule.run_pending()
        time.sleep(60)


def parse_args() -> argparse.Namespace:
    """Parse CLI options for immediate execution vs Monday scheduler daemon."""
    parser = argparse.ArgumentParser(description="Automated NGO Nutrition HTML Report Generator")
    parser.add_argument(
        "--date",
        type=str,
        default=None,
        help="Optional report date override in YYYY-MM-DD format (for reproducible/backdated runs).",
    )
    parser.add_argument(
        "--schedule",
        action="store_true",
        help="Run the Monday 07:00 recurring scheduler loop instead of exiting after one run.",
    )
    return parser.parse_args()


def main() -> None:
    """CLI entrypoint."""
    configure_logging()
    args = parse_args()
    if args.schedule:
        start_monday_scheduler()
    else:
        parsed_date = dt.date.fromisoformat(args.date) if args.date else None
        out_path = run_report_job(target_date=parsed_date)
        print(f"Report saved to: reports/{out_path.name}")


if __name__ == "__main__":
    main()
