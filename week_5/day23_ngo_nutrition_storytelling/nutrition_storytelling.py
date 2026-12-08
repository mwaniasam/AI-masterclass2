"""Nairobi NGO Nutrition Program - Donor Data Storytelling Charts (Day 23).

Analyzes 6 months of nutrition program outcomes across Kajiado, Kiambu, and
Turkana (180 participants), prints three plain-language donor headlines, and
exports three dedicated 300 DPI storytelling charts.
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "ngo_nutrition_outcomes.csv"
CHARTS_DIR = BASE_DIR / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

HEADLINE_1 = "Kajiado clinics delivered the strongest child and maternal recovery gains"
HEADLINE_2 = "Participants who attended nutrition sessions consistently gained more weight"
HEADLINE_3 = "Younger children aged six to twenty-three months responded fastest to support"


def load_data(file_path: Path = DATA_FILE) -> pd.DataFrame:
    """Load the 6-month NGO nutrition outcomes CSV."""
    if not file_path.exists():
        raise FileNotFoundError(f"Missing required dataset: {file_path}")
    return pd.read_csv(file_path)


def plot_finding_1_county(df: pd.DataFrame) -> Path:
    """Horizontal bar chart highlighting the top-performing county."""
    county_avg = (
        df.groupby("county")["weight_gain_kg"]
        .agg(["mean", "count"])
        .sort_values("mean", ascending=True)
    )
    colors = ["#1F4E79" if c == county_avg.index[-1] else "#9BB7D4" for c in county_avg.index]

    fig, ax = plt.subplots(figsize=(9.5, 4.7))
    bars = ax.barh(county_avg.index, county_avg["mean"], color=colors, height=0.52)

    fig.suptitle(HEADLINE_1, fontsize=12.5, fontweight="bold", x=0.08, y=0.97, ha="left", color="#1a1a1a")
    ax.set_title(
        "Average 6-month weight gain per participant (Target benchmark: 3.0 kg across 180 enrollees)",
        fontsize=9.5,
        color="#555555",
        loc="left",
        pad=10,
    )
    ax.axvline(3.0, color="#666666", linestyle="--", linewidth=1.1, zorder=1, label="Program Benchmark (3.0 kg)")
    ax.set_xlabel("Average Weight Gain (kg)", fontsize=10)
    ax.set_xlim(0, county_avg["mean"].max() * 1.24)
    ax.grid(axis="x", linestyle=":", alpha=0.45)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="lower right", frameon=False, fontsize=9)

    for bar, (county, row) in zip(bars, county_avg.iterrows()):
        w = bar.get_width()
        ax.text(
            w + 0.08,
            bar.get_y() + bar.get_height() / 2,
            f"{w:.2f} kg (n={int(row['count'])})",
            va="center",
            ha="left",
            fontsize=9.5,
            zorder=4,
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.92, "pad": 1.2},
            fontweight="bold" if county == county_avg.index[-1] else "normal",
            color="#1F4E79" if county == county_avg.index[-1] else "#333333",
        )

    out_path = CHARTS_DIR / "finding1_county_performance.png"
    fig.tight_layout(rect=[0, 0, 1, 0.91])
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_finding_2_attendance(df: pd.DataFrame) -> tuple[Path, float, float]:
    """Scatter plot with trendline showing session attendance vs weight gain."""
    x = df["sessions_attended"].to_numpy()
    y = df["weight_gain_kg"].to_numpy()
    slope, intercept, r_val, p_val, _ = stats.linregress(x, y)

    fig, ax = plt.subplots(figsize=(9.5, 5.0))
    ax.scatter(x, y, color="#2E75B6", alpha=0.65, edgecolors="white", linewidth=0.5, s=46)
    x_line = np.linspace(x.min(), x.max(), 100)
    ax.plot(x_line, slope * x_line + intercept, color="#1F4E79", linewidth=2.3, label="Trendline")

    fig.suptitle(HEADLINE_2, fontsize=12.5, fontweight="bold", x=0.08, y=0.97, ha="left", color="#1a1a1a")
    ax.set_title(
        f"Each extra nutrition clinic session adds ~{slope:.2f} kg of gain over the program (r = {r_val:.2f})",
        fontsize=9.5,
        color="#555555",
        loc="left",
        pad=10,
    )
    ax.set_xlabel("Nutrition Clinic Sessions Attended", fontsize=10)
    ax.set_ylabel("Total Weight Gain (kg)", fontsize=10)
    ax.grid(True, linestyle=":", alpha=0.45)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=False, fontsize=9.5)

    out_path = CHARTS_DIR / "finding2_attendance_vs_weight_gain.png"
    fig.tight_layout(rect=[0, 0, 1, 0.91])
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path, float(r_val), float(p_val)


def plot_finding_3_age_groups(df: pd.DataFrame) -> Path:
    """Bar chart comparing recovery gains across participant age groups."""
    age_avg = (
        df.groupby("participant_age_group")["weight_gain_kg"]
        .agg(["mean", "count"])
        .sort_values("mean", ascending=False)
    )
    colors = ["#1F4E79" if idx == 0 else "#9BB7D4" for idx in range(len(age_avg))]

    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    bars = ax.bar(age_avg.index, age_avg["mean"], color=colors, width=0.48)

    fig.suptitle(HEADLINE_3, fontsize=12.5, fontweight="bold", x=0.08, y=0.97, ha="left", color="#1a1a1a")
    ax.set_title(
        "Mean weight gain by participant cohort (60 participants per cohort)",
        fontsize=9.5,
        color="#555555",
        loc="left",
        pad=10,
    )
    ax.set_ylabel("Average Weight Gain (kg)", fontsize=10)
    ax.set_ylim(0, age_avg["mean"].max() * 1.24)
    ax.grid(axis="y", linestyle=":", alpha=0.45)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for idx, (bar, (_, row)) in enumerate(zip(bars, age_avg.iterrows())):
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            h + 0.08,
            f"{h:.2f} kg\n(n={int(row['count'])})",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold" if idx == 0 else "normal",
            color="#1F4E79" if idx == 0 else "#333333",
        )

    out_path = CHARTS_DIR / "finding3_age_group_outcomes.png"
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


def main() -> None:
    """Compute findings, generate all 3 storytelling charts, and print donor summary."""
    df = load_data()
    p1 = plot_finding_1_county(df)
    p2, r_val, p_val = plot_finding_2_attendance(df)
    p3 = plot_finding_3_age_groups(df)

    county_means = df.groupby("county")["weight_gain_kg"].mean().sort_values(ascending=False)
    age_means = df.groupby("participant_age_group")["weight_gain_kg"].mean().sort_values(ascending=False)

    divider = "=" * 82
    print("\n" + divider)
    print("  NAIROBI NGO NUTRITION PROGRAM  |  DONOR STORYTELLING SUMMARY")
    print(divider)
    print(f"Records Analyzed: {len(df)} participants across 3 counties")
    print("\n1. " + HEADLINE_1)
    print(f"   Context: Kajiado ({county_means.iloc[0]:.2f} kg) vs Kiambu ({county_means.iloc[1]:.2f} kg) vs Turkana ({county_means.iloc[2]:.2f} kg)")
    print("\n2. " + HEADLINE_2)
    print(f"   Context: Pearson r = {r_val:.3f} (p = {p_val:.2e})")
    print("\n3. " + HEADLINE_3)
    print(f"   Context: 6-23 mo ({age_means.iloc[0]:.2f} kg) vs 24-59 mo ({age_means.iloc[1]:.2f} kg) vs Pregnant & Lactating ({age_means.iloc[2]:.2f} kg)")
    print("\nSaved charts:")
    for chart in (p1, p2, p3):
        print(f" - charts/{chart.name}")
    print(divider + "\n")


if __name__ == "__main__":
    main()
