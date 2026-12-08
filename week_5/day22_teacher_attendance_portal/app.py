"""Nakuru Secondary School - Class Teacher Self-Service Attendance Portal (Day 22).

Extends the attendance dashboard with CSV upload, class dropdown filter,
date-range picker, dual side-by-side charts, cached parsing, and filtered CSV
export via download_button.
"""

from pathlib import Path
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATA_FILE = BASE_DIR / "data" / "term3_all_classes.csv"
REQUIRED_COLUMNS = {"date", "class_name", "students_present", "students_total"}
WEEKDAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]


@st.cache_data
def prepare_attendance_df(raw_bytes: bytes | None, default_path: str) -> pd.DataFrame:
    """Load attendance CSV from uploaded bytes or default file and validate schema."""
    if raw_bytes is not None:
        from io import BytesIO

        df = pd.read_csv(BytesIO(raw_bytes))
    else:
        df = pd.read_csv(default_path)

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Uploaded CSV is missing required columns: {', '.join(sorted(missing))}")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", "class_name", "students_present", "students_total"])
    df["students_present"] = pd.to_numeric(df["students_present"], errors="coerce")
    df["students_total"] = pd.to_numeric(df["students_total"], errors="coerce")
    df = df[(df["students_total"] > 0) & (df["students_present"] >= 0)].copy()
    df["attendance_rate_pct"] = (df["students_present"] / df["students_total"] * 100).round(1)
    df["weekday"] = df["date"].dt.day_name()
    return df.sort_values(["date", "class_name"]).reset_index(drop=True)


def main() -> None:
    """Render the Teacher Self-Service Attendance Portal."""
    st.set_page_config(
        page_title="Teacher Attendance Portal",
        layout="wide",
    )

    st.title("Nakuru School: Class Teacher Attendance Portal")
    st.caption(
        "Upload your class attendance CSV or explore the school sample dataset using class and date filters."
    )

    st.sidebar.header("1. Upload Attendance CSV")
    uploaded_file = st.sidebar.file_uploader(
        "Choose a CSV file",
        type=["csv"],
        help="Expected columns: date, class_name, students_present, students_total",
    )

    try:
        raw_bytes = uploaded_file.getvalue() if uploaded_file is not None else None
        df = prepare_attendance_df(raw_bytes, str(DEFAULT_DATA_FILE))
    except Exception as exc:
        st.error(f"Could not load CSV: {exc}")
        st.stop()

    if uploaded_file is not None:
        st.sidebar.success(f"Loaded '{uploaded_file.name}' ({len(df)} rows)")
    else:
        st.sidebar.info("Using default Term 3 dataset. Upload a teacher CSV to replace it.")

    if df.empty:
        st.warning("The loaded CSV contains no valid attendance rows.")
        st.stop()

    st.sidebar.header("2. Filter View")
    class_options = ["All"] + sorted(df["class_name"].unique().tolist())
    selected_class = st.sidebar.selectbox("Filter by class", options=class_options)

    min_dt = df["date"].min().date()
    max_dt = df["date"].max().date()
    col_start, col_end = st.sidebar.columns(2)
    with col_start:
        start_date = st.date_input("From", value=min_dt, min_value=min_dt, max_value=max_dt)
    with col_end:
        end_date = st.date_input("To", value=max_dt, min_value=min_dt, max_value=max_dt)

    if start_date > end_date:
        st.error("Start date must be on or before end date.")
        st.stop()

    filtered = df[
        (df["date"] >= pd.Timestamp(start_date)) & (df["date"] <= pd.Timestamp(end_date))
    ].copy()
    if selected_class != "All":
        filtered = filtered[filtered["class_name"] == selected_class].copy()

    if filtered.empty:
        st.warning(f"No records match class '{selected_class}' from {start_date} to {end_date}.")
        st.stop()

    overall_rate = filtered["students_present"].sum() / filtered["students_total"].sum() * 100
    avg_present = filtered["students_present"].mean()
    lowest_row = filtered.loc[filtered["attendance_rate_pct"].idxmin()]

    kpi1, kpi2, kpi3 = st.columns(3)
    kpi1.metric(
        label="Overall Attendance Rate",
        value=f"{overall_rate:.1f}%",
        delta=f"{len(filtered)} daily records",
        delta_color="off",
    )
    kpi2.metric(
        label="Avg Students Present / Day",
        value=f"{avg_present:.1f}",
        delta=f"Class filter: {selected_class}",
        delta_color="off",
    )
    kpi3.metric(
        label="Lowest Attendance Day",
        value=f"{lowest_row['attendance_rate_pct']:.1f}%",
        delta=f"{lowest_row['class_name']} on {lowest_row['date'].strftime('%Y-%m-%d')}",
        delta_color="off",
    )

    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.subheader("Daily Attendance Trend (%)")
        trend_pivot = (
            filtered.assign(date_str=filtered["date"].dt.strftime("%Y-%m-%d"))
            .pivot(index="date_str", columns="class_name", values="attendance_rate_pct")
        )
        st.line_chart(trend_pivot, height=330)

    with chart_col2:
        if filtered["class_name"].nunique() > 1:
            st.subheader("Attendance Rate by Class (%)")
            class_rates = (
                filtered.groupby("class_name")
                .apply(lambda g: g["students_present"].sum() / g["students_total"].sum() * 100, include_groups=False)
                .round(1)
                .sort_values(ascending=True)
            )
            st.bar_chart(class_rates, height=330)
        else:
            st.subheader("Attendance Rate by Weekday (%)")
            weekday_rates = (
                filtered.groupby("weekday")
                .apply(lambda g: g["students_present"].sum() / g["students_total"].sum() * 100, include_groups=False)
                .reindex(WEEKDAY_ORDER)
                .dropna()
                .round(1)
            )
            st.bar_chart(weekday_rates, height=330)

    st.subheader("Filtered Attendance Records")
    display_df = filtered.assign(date=filtered["date"].dt.strftime("%Y-%m-%d"))[
        ["date", "class_name", "students_present", "students_total", "attendance_rate_pct", "weekday"]
    ]
    st.dataframe(display_df, width="stretch", hide_index=True)

    csv_export = display_df.to_csv(index=False).encode("utf-8")
    file_slug = selected_class.lower().replace(" ", "_")
    st.download_button(
        label="Download Filtered Attendance CSV",
        data=csv_export,
        file_name=f"attendance_{file_slug}_{start_date}_{end_date}.csv",
        mime="text/csv",
    )


if __name__ == "__main__":
    main()
