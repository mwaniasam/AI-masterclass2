"""Nakuru Secondary School - Principal's Daily Attendance Dashboard (Day 21).

Streamlit dashboard for tracking daily student attendance rates across 5 classes
over 10 weeks, featuring a date-range slider (defaulting to the last 30 days),
top KPI metric cards, and a multi-class attendance trend line chart.
"""

from datetime import date
from pathlib import Path
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "nakuru_daily_attendance.csv"
REQUIRED_COLUMNS = {"date", "class_name", "students_present", "students_total"}


@st.cache_data
def load_attendance_data(file_path: str) -> pd.DataFrame:
    """Load and validate daily attendance CSV with computed attendance rate."""
    df = pd.read_csv(file_path)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    df["date"] = pd.to_datetime(df["date"]).dt.date
    df["attendance_rate_pct"] = (df["students_present"] / df["students_total"] * 100).round(1)
    return df.sort_values(["date", "class_name"]).reset_index(drop=True)


def compute_class_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate weighted attendance rate per class for the selected window."""
    summary = (
        df.groupby("class_name", as_index=False)
        .agg(
            school_days=("date", "nunique"),
            total_present=("students_present", "sum"),
            total_enrolled=("students_total", "sum"),
        )
    )
    summary["attendance_rate_pct"] = (
        summary["total_present"] / summary["total_enrolled"] * 100
    ).round(1)
    return summary.sort_values("attendance_rate_pct", ascending=False).reset_index(drop=True)


def main() -> None:
    """Render the Nakuru Principal Attendance Dashboard."""
    st.set_page_config(
        page_title="Nakuru School Attendance Monitor",
        layout="wide",
    )

    st.title("Nakuru Secondary School: Daily Attendance Monitor")
    st.caption("Morning attendance check across 5 classes (weighted attendance rate = total present / total enrolled).")

    if not DATA_FILE.exists():
        st.error(f"Dataset not found: {DATA_FILE}")
        st.stop()

    df = load_attendance_data(str(DATA_FILE))

    min_date: date = df["date"].min()
    max_date: date = df["date"].max()
    default_start: date = max(min_date, (pd.Timestamp(max_date) - pd.Timedelta(days=30)).date())

    st.sidebar.header("Date Window")
    selected_range = st.sidebar.slider(
        "Filter date range",
        min_value=min_date,
        max_value=max_date,
        value=(default_start, max_date),
        format="YYYY-MM-DD",
    )

    start_date, end_date = selected_range
    filtered = df[(df["date"] >= start_date) & (df["date"] <= end_date)].copy()

    if filtered.empty:
        st.warning("No attendance records fall inside the selected date range.")
        st.stop()

    overall_rate = filtered["students_present"].sum() / filtered["students_total"].sum() * 100
    class_summary = compute_class_summary(filtered)
    best_row = class_summary.iloc[0]
    worst_row = class_summary.iloc[-1]

    col1, col2, col3 = st.columns(3)
    col1.metric(
        label="Overall Attendance Rate",
        value=f"{overall_rate:.1f}%",
        delta=f"{int(filtered['students_present'].sum()):,} / {int(filtered['students_total'].sum()):,} student-days",
        delta_color="off",
    )
    col2.metric(
        label="Best-Attending Class",
        value=best_row["class_name"],
        delta=f"{best_row['attendance_rate_pct']:.1f}% attendance",
        delta_color="normal",
    )
    col3.metric(
        label="Worst-Attending Class",
        value=worst_row["class_name"],
        delta=f"-{best_row['attendance_rate_pct'] - worst_row['attendance_rate_pct']:.1f}% vs best ({worst_row['attendance_rate_pct']:.1f}%)",
        delta_color="normal",
    )

    st.subheader(f"Daily Attendance Rate by Class ({start_date} to {end_date})")
    trend_pivot = filtered.pivot(index="date", columns="class_name", values="attendance_rate_pct")
    st.line_chart(trend_pivot, height=380)

    st.subheader("Attendance Summary by Class")
    st.dataframe(
        class_summary.rename(
            columns={
                "class_name": "Class",
                "school_days": "School Days",
                "total_present": "Total Present",
                "total_enrolled": "Total Enrolled",
                "attendance_rate_pct": "Attendance Rate (%)",
            }
        ),
        width="stretch",
        hide_index=True,
    )

    with st.expander("View Daily Attendance Records"):
        st.dataframe(filtered, width="stretch", hide_index=True)


if __name__ == "__main__":
    main()
