"""M-Pesa Business Tracker - Interactive Cash Flow & Till Statement Dashboard (Day 25).

Visualizes M-Pesa business statement CSVs (daily inflows/outflows, top transaction
types, and weekly net trends) with sidebar filters, CSV upload support, and
reconciled statement export.
"""

from io import BytesIO
from pathlib import Path
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATA_FILE = BASE_DIR / "data" / "mpesa_business_statement.csv"
REQUIRED_COLUMNS = {
    "Receipt No.",
    "Completion Time",
    "Details",
    "Transaction Status",
    "Paid In",
    "Withdrawn",
}


def infer_transaction_type(details: str) -> str:
    """Derive a readable transaction category from raw M-Pesa Details text."""
    text = str(details).lower()
    if "paybill" in text and ("utility" in text or "kplc" in text or "water" in text or "rent" in text):
        return "Utility & Rent Paybill"
    if "paybill" in text:
        return "Paybill Settlement"
    if "till" in text or "buy goods" in text:
        return "Buy Goods (Till)"
    if "supplier" in text or "b2b" in text or "distributor" in text:
        return "B2B Supplier Payout"
    if "sweep" in text or "bank" in text:
        return "Bank Float Sweep"
    if "transfer" in text or "c2b" in text:
        return "Customer Transfer (C2B)"
    return "Other M-Pesa Activity"


@st.cache_data
def load_mpesa_statement(raw_bytes: bytes | None, default_path: str) -> pd.DataFrame:
    """Load, validate, and clean an M-Pesa business statement CSV."""
    if raw_bytes is not None:
        df = pd.read_csv(BytesIO(raw_bytes))
    else:
        df = pd.read_csv(default_path)

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required M-Pesa CSV columns: {', '.join(sorted(missing))}")

    df = df.copy()
    df["Completion Time"] = pd.to_datetime(df["Completion Time"], errors="coerce")
    df = df.dropna(subset=["Completion Time"]).copy()

    for col in ("Paid In", "Withdrawn", "Balance"):
        if col in df.columns:
            cleaned = df[col].astype(str).str.replace(",", "", regex=False).str.strip()
            df[col] = pd.to_numeric(cleaned, errors="coerce").fillna(0.0)

    if "Transaction Type" not in df.columns:
        df["Transaction Type"] = df["Details"].apply(infer_transaction_type)

    df["Date"] = df["Completion Time"].dt.date
    df["Net Cash Flow"] = df["Paid In"] - df["Withdrawn"]
    df["Direction"] = df.apply(
        lambda row: "Inflow" if row["Paid In"] > 0 else ("Outflow" if row["Withdrawn"] > 0 else "Neutral"),
        axis=1,
    )
    return df.sort_values("Completion Time", ascending=False).reset_index(drop=True)


def main() -> None:
    """Render the M-Pesa Business Tracker Streamlit app."""
    st.set_page_config(
        page_title="M-Pesa Business Tracker",
        layout="wide",
    )

    st.title("M-Pesa Business Tracker")
    st.caption(
        "Savannah Fresh Mart (Till 847291) — Monitor daily M-Pesa inflows, supplier payouts, "
        "top transaction channels, and weekly cash flow trends."
    )

    st.sidebar.header("1. Statement CSV")
    uploaded = st.sidebar.file_uploader(
        "Upload M-Pesa statement CSV",
        type=["csv"],
        help="Required columns: Receipt No., Completion Time, Details, Transaction Status, Paid In, Withdrawn",
    )

    try:
        raw_bytes = uploaded.getvalue() if uploaded is not None else None
        raw_df = load_mpesa_statement(raw_bytes, str(DEFAULT_DATA_FILE))
    except Exception as exc:
        st.error(f"Could not load M-Pesa statement: {exc}")
        st.stop()

    if uploaded is not None:
        st.sidebar.success(f"Loaded '{uploaded.name}' ({len(raw_df)} rows)")
    else:
        st.sidebar.info("Using sample 12-week Till statement (301 rows).")

    completed_df = raw_df[raw_df["Transaction Status"].str.lower() == "completed"].copy()
    failed_count = len(raw_df) - len(completed_df)

    if completed_df.empty:
        st.warning("No completed transactions found in the loaded statement.")
        st.stop()

    last_ts = completed_df["Completion Time"].max().strftime("%A %d %B %Y at %H:%M")
    st.info(
        f"Track business cash flow by transaction channel and date window using the sidebar filters. "
        f"Latest completed transaction: {last_ts}. "
        f"(Excluded {failed_count} non-completed/failed entries from revenue totals.)"
    )

    st.sidebar.header("2. Filters")
    all_types = sorted(completed_df["Transaction Type"].unique().tolist())
    selected_types = st.sidebar.multiselect(
        "Transaction types",
        options=all_types,
        default=all_types,
    )

    direction_filter = st.sidebar.selectbox(
        "Cash flow direction",
        options=["All Completed", "Inflows Only", "Outflows Only"],
    )

    min_date = completed_df["Date"].min()
    max_date = completed_df["Date"].max()
    col_from, col_to = st.sidebar.columns(2)
    with col_from:
        start_date = st.date_input("From", value=min_date, min_value=min_date, max_value=max_date)
    with col_to:
        end_date = st.date_input("To", value=max_date, min_value=min_date, max_value=max_date)

    if start_date > end_date:
        st.error("Start date must be on or before end date.")
        st.stop()

    filtered = completed_df[
        (completed_df["Date"] >= start_date)
        & (completed_df["Date"] <= end_date)
        & (completed_df["Transaction Type"].isin(selected_types))
    ].copy()

    if direction_filter == "Inflows Only":
        filtered = filtered[filtered["Paid In"] > 0].copy()
    elif direction_filter == "Outflows Only":
        filtered = filtered[filtered["Withdrawn"] > 0].copy()

    if filtered.empty:
        st.warning("No completed transactions match the selected filters.")
        st.stop()

    total_in = filtered["Paid In"].sum()
    total_out = filtered["Withdrawn"].sum()
    net_flow = total_in - total_out
    inflow_tx = filtered[filtered["Paid In"] > 0]
    avg_inflow = inflow_tx["Paid In"].mean() if not inflow_tx.empty else 0.0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric(
        "Total Paid In",
        f"KES {total_in:,.0f}",
        delta=f"{len(inflow_tx)} inflow tx",
        delta_color="off",
    )
    k2.metric(
        "Total Withdrawn",
        f"KES {total_out:,.0f}",
        delta=f"{len(filtered[filtered['Withdrawn'] > 0])} outflow tx",
        delta_color="off",
    )
    k3.metric(
        "Net Cash Flow",
        f"KES {net_flow:,.0f}",
        delta="Positive net balance" if net_flow >= 0 else "Net cash outflow",
        delta_color="normal" if net_flow >= 0 else "inverse",
    )
    k4.metric(
        "Avg Inflow Ticket",
        f"KES {avg_inflow:,.0f}",
        delta=f"{len(filtered)} completed total",
        delta_color="off",
    )

    # Chart 1 & Chart 2 side by side
    c_left, c_right = st.columns(2)
    with c_left:
        st.subheader("Daily Inflows vs. Outflows (KES)")
        daily_df = (
            filtered.groupby("Date")[["Paid In", "Withdrawn"]]
            .sum()
            .sort_index()
        )
        st.line_chart(daily_df, height=320)

    with c_right:
        st.subheader("Weekly Revenue vs. Net Flow (KES)")
        weekly_df = (
            filtered.set_index("Completion Time")[["Paid In", "Withdrawn", "Net Cash Flow"]]
            .resample("W-MON")
            .sum()
        )
        weekly_df.index = weekly_df.index.strftime("%Y-%m-%d")
        st.bar_chart(weekly_df[["Paid In", "Net Cash Flow"]], height=320, stack=False)

    # Chart 3: Top Transaction Types + Summary Table
    ch_col, tbl_col = st.columns([1.2, 1.0])
    with ch_col:
        st.subheader("Volume by Transaction Type (KES)")
        type_summary = (
            filtered.groupby("Transaction Type", as_index=False)
            .agg(
                Transactions=("Receipt No.", "count"),
                Paid_In_KES=("Paid In", "sum"),
                Withdrawn_KES=("Withdrawn", "sum"),
            )
        )
        type_summary["Total_Volume_KES"] = (
            type_summary["Paid_In_KES"] + type_summary["Withdrawn_KES"]
        )
        type_summary = type_summary.sort_values("Total_Volume_KES", ascending=False)
        st.bar_chart(
            type_summary.set_index("Transaction Type")["Total_Volume_KES"],
            height=300,
        )

    with tbl_col:
        st.subheader("Channel Breakdown")
        display_types = type_summary.rename(
            columns={
                "Transaction Type": "Channel",
                "Paid_In_KES": "Paid In (KES)",
                "Withdrawn_KES": "Withdrawn (KES)",
                "Total_Volume_KES": "Total Volume (KES)",
            }
        )
        st.dataframe(display_types, width="stretch", hide_index=True)

    st.subheader("Filtered Statement Records")
    export_cols = [
        "Receipt No.",
        "Completion Time",
        "Transaction Type",
        "Details",
        "Transaction Status",
        "Paid In",
        "Withdrawn",
        "Net Cash Flow",
    ]
    if "Balance" in filtered.columns:
        export_cols.append("Balance")

    display_tx = filtered[export_cols].copy()
    display_tx["Completion Time"] = display_tx["Completion Time"].dt.strftime("%Y-%m-%d %H:%M:%S")
    st.dataframe(display_tx, width="stretch", hide_index=True)

    st.download_button(
        label="Download Filtered Statement CSV",
        data=display_tx.to_csv(index=False).encode("utf-8"),
        file_name=f"mpesa_filtered_{start_date}_{end_date}.csv",
        mime="text/csv",
    )


if __name__ == "__main__":
    main()
