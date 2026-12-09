"""M-Pesa Business Tracker - Executive Cash Flow & Reconciliation Workbench.

Clean, Stripe/Mercury-inspired Streamlit dashboard for Kenyan SME owners and
accountants: tracks M-Pesa float balance, weekly inflows vs. outflows, peak
trading days, channel mix, exact balance reconciliation, failed-transaction
revenue at risk, and exportable statements.
"""

from datetime import timedelta
import html
from io import BytesIO
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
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

INK = "#111827"
MUTED = "#6B7280"
BORDER = "#E5E7EB"
GREEN = "#00875A"
GREEN_FILL = "rgba(0, 135, 90, 0.09)"
SLATE_BAR = "#94A3B8"
RED = "#DC2626"
AMBER = "#D97706"
WEEKDAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

WORKBENCH_CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

  html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  }

  .stApp {
    background-color: #F7F8FA;
    color: #111827;
  }

  .block-container {
    padding-top: 1.4rem;
    padding-bottom: 2.5rem;
    max-width: 1260px;
  }

  #MainMenu { visibility: hidden; }
  footer { visibility: hidden; }
  header[data-testid="stHeader"] { background: transparent; }

  /* Clean Executive Header */
  .top-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    padding-bottom: 14px;
    margin-bottom: 16px;
    border-bottom: 1px solid #E5E7EB;
  }
  .merchant-name {
    font-size: 22px;
    font-weight: 700;
    color: #111827;
    letter-spacing: -0.02em;
    margin: 0 0 2px 0;
  }
  .merchant-meta {
    font-size: 13px;
    color: #6B7280;
    margin: 0;
  }
  .status-dot {
    display: inline-block;
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #00875A;
    margin-right: 6px;
    vertical-align: middle;
  }

  /* Restraint-driven Metric Cards */
  .metric-card {
    background: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 10px;
    padding: 16px 18px;
    height: 100%;
  }
  .metric-label {
    font-size: 12px;
    font-weight: 500;
    color: #6B7280;
    margin-bottom: 6px;
  }
  .metric-val {
    font-size: 24px;
    font-weight: 700;
    color: #111827;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
    line-height: 1.2;
    margin-bottom: 6px;
  }
  .metric-sub {
    font-size: 12px;
    font-weight: 500;
    color: #6B7280;
  }
  .sub-pos { color: #00875A; font-weight: 600; }
  .sub-neg { color: #DC2626; font-weight: 600; }

  /* Chart / Section Typography */
  .card-title {
    font-size: 14.5px;
    font-weight: 600;
    color: #111827;
    margin-bottom: 2px;
  }
  .card-desc {
    font-size: 12.5px;
    color: #6B7280;
    margin-bottom: 8px;
  }

  /* Reconciliation ledger rows */
  .recon-row {
    display: flex;
    justify-content: space-between;
    padding: 9px 0;
    border-bottom: 1px solid #F3F4F6;
    font-size: 13.5px;
    color: #374151;
  }
  .recon-row.total {
    border-top: 1px solid #D1D5DB;
    border-bottom: none;
    padding-top: 12px;
    margin-top: 4px;
    font-weight: 700;
    color: #111827;
  }
  .recon-num {
    font-variant-numeric: tabular-nums;
    font-weight: 600;
  }

  /* Quiet refined Tabs & Segmented Control */
  .stTabs [data-baseweb="tab-list"] {
    gap: 24px;
    border-bottom: 1px solid #E5E7EB;
    padding-bottom: 0;
  }
  .stTabs [data-baseweb="tab"] {
    padding: 10px 2px;
    font-weight: 500;
    font-size: 13.5px;
    color: #6B7280;
    background: transparent !important;
  }
  .stTabs [aria-selected="true"] {
    color: #111827 !important;
    font-weight: 600 !important;
  }
  .stTabs [data-baseweb="tab-highlight"] {
    background-color: #00875A !important;
    height: 2px !important;
  }
  div[data-testid="stSegmentedControl"] button[aria-checked="true"],
  div[data-testid="stSegmentedControl"] button[aria-pressed="true"] {
    background-color: #FFFFFF !important;
    border-color: #00875A !important;
    color: #00875A !important;
    font-weight: 600 !important;
  }

  /* Make bordered containers clean flat white */
  div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border-color: #E5E7EB !important;
    border-radius: 10px !important;
  }
</style>
"""


def infer_transaction_type(details: str) -> str:
    """Derive a clean transaction category from raw M-Pesa Details text."""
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
    """Load, validate, and chronologically normalize an M-Pesa statement CSV."""
    if raw_bytes is not None:
        df = pd.read_csv(BytesIO(raw_bytes))
    else:
        df = pd.read_csv(default_path)

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")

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
    df["Weekday"] = df["Completion Time"].dt.day_name()
    df["Net Cash Flow"] = df["Paid In"] - df["Withdrawn"]
    return df.sort_values("Completion Time", ascending=True).reset_index(drop=True)


def metric_card_html(label: str, value: str, sub_html: str) -> str:
    """Render a clean Stripe-style metric card."""
    return f"""
    <div class="metric-card">
      <div class="metric-label">{html.escape(label)}</div>
      <div class="metric-val">{html.escape(value)}</div>
      <div class="metric-sub">{sub_html}</div>
    </div>
    """


def compute_inflow_momentum(completed_df: pd.DataFrame, start_date, end_date) -> str:
    """Compare selected window inflows against the immediately preceding equal-length period."""
    window_days = (end_date - start_date).days + 1
    prev_end = start_date - timedelta(days=1)
    prev_start = prev_end - timedelta(days=window_days - 1)

    curr = completed_df[(completed_df["Date"] >= start_date) & (completed_df["Date"] <= end_date)]["Paid In"].sum()
    prev = completed_df[(completed_df["Date"] >= prev_start) & (completed_df["Date"] <= prev_end)]["Paid In"].sum()

    if prev > 0:
        pct = (curr - prev) / prev * 100
        cls = "sub-pos" if pct >= 0 else "sub-neg"
        sign = "+" if pct >= 0 else ""
        return f'<span class="{cls}">{sign}{pct:.1f}%</span> vs prior {window_days}d'

    # Full-period fallback: compare second half vs first half
    mid = start_date + timedelta(days=window_days // 2)
    h1 = completed_df[(completed_df["Date"] >= start_date) & (completed_df["Date"] < mid)]["Paid In"].sum()
    h2 = completed_df[(completed_df["Date"] >= mid) & (completed_df["Date"] <= end_date)]["Paid In"].sum()
    if h1 > 0:
        pct = (h2 - h1) / h1 * 100
        cls = "sub-pos" if pct >= 0 else "sub-neg"
        sign = "+" if pct >= 0 else ""
        return f'<span class="{cls}">{sign}{pct:.1f}%</span> 2nd half vs 1st half'
    return "Selected period inflows"


def chart_float_balance(filtered: pd.DataFrame) -> go.Figure:
    """Line/area chart of actual closing daily M-Pesa balance with KES 50k floor reference."""
    if "Balance" in filtered.columns:
        daily_bal = filtered.groupby("Date", as_index=False)["Balance"].last().sort_values("Date")
        y_col = "Balance"
        series_name = "Closing Float"
    else:
        daily_bal = (
            filtered.groupby("Date", as_index=False)["Net Cash Flow"]
            .sum()
            .sort_values("Date")
        )
        daily_bal["Cumulative Net"] = daily_bal["Net Cash Flow"].cumsum()
        y_col = "Cumulative Net"
        series_name = "Cumulative Net"

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=daily_bal["Date"],
            y=daily_bal[y_col],
            name=series_name,
            mode="lines",
            line={"color": GREEN, "width": 2.4},
            fill="tozeroy",
            fillcolor=GREEN_FILL,
            hovertemplate="%{x|%d %b}: <b>KES %{y:,.0f}</b><extra></extra>",
        )
    )
    if y_col == "Balance":
        fig.add_hline(
            y=50000,
            line_dash="dot",
            line_color=AMBER,
            line_width=1.4,
            annotation_text="KES 50k min float buffer",
            annotation_position="bottom right",
            annotation_font={"size": 11, "color": AMBER},
        )
    fig.update_layout(
        height=315,
        margin={"l": 6, "r": 6, "t": 8, "b": 6},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        hovermode="x",
        xaxis={"showgrid": False, "linecolor": BORDER},
        yaxis={"gridcolor": "#F3F4F6", "tickprefix": "KES ", "tickformat": ",.0f", "rangemode": "tozero"},
        font={"family": "Inter, sans-serif", "color": "#374151", "size": 12},
    )
    return fig


def chart_weekly_in_out(filtered: pd.DataFrame) -> go.Figure:
    """Grouped weekly bars: Money In (Green) vs Money Out (Slate)."""
    weekly = (
        filtered.set_index("Completion Time")[["Paid In", "Withdrawn"]]
        .resample("W-MON")
        .sum()
        .reset_index()
    )
    weekly["Week"] = weekly["Completion Time"].dt.strftime("%b %d")

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=weekly["Week"],
            y=weekly["Paid In"],
            name="Money In",
            marker_color=GREEN,
            hovertemplate="KES %{y:,.0f}<extra>Money In</extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            x=weekly["Week"],
            y=weekly["Withdrawn"],
            name="Money Out",
            marker_color=SLATE_BAR,
            hovertemplate="KES %{y:,.0f}<extra>Money Out</extra>",
        )
    )
    fig.update_layout(
        barmode="group",
        height=315,
        margin={"l": 6, "r": 6, "t": 8, "b": 6},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1},
        xaxis={"showgrid": False, "linecolor": BORDER},
        yaxis={"gridcolor": "#F3F4F6", "tickprefix": "KES ", "tickformat": ",.0s"},
        font={"family": "Inter, sans-serif", "color": "#374151", "size": 12},
    )
    return fig


def chart_weekday_trading(filtered: pd.DataFrame) -> go.Figure:
    """Average daily inflows by day of week so owners spot peak weekend cash days."""
    inflows = filtered[filtered["Paid In"] > 0].copy()
    if inflows.empty:
        return go.Figure()

    daily_totals = inflows.groupby(["Date", "Weekday"], as_index=False)["Paid In"].sum()
    wk = (
        daily_totals.groupby("Weekday")["Paid In"]
        .mean()
        .reindex(WEEKDAY_ORDER)
        .dropna()
    )
    top_day = wk.idxmax() if not wk.empty else None
    colors = [GREEN if day == top_day else "#CBD5E1" for day in wk.index]

    fig = go.Figure(
        go.Bar(
            x=[d[:3] for d in wk.index],
            y=wk.values,
            marker={"color": colors, "cornerradius": 4},
            text=[f"{v/1000:.1f}k" for v in wk.values],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{x}: avg KES %{y:,.0f}/day<extra></extra>",
        )
    )
    max_y = wk.max() if not wk.empty else 1
    fig.update_layout(
        height=275,
        margin={"l": 6, "r": 6, "t": 12, "b": 6},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis={"showgrid": False, "linecolor": BORDER},
        yaxis={"gridcolor": "#F3F4F6", "range": [0, max_y * 1.24], "tickprefix": "KES ", "tickformat": ",.0s"},
        font={"family": "Inter, sans-serif", "color": "#374151", "size": 12},
    )
    return fig


def chart_channel_mix(filtered: pd.DataFrame) -> go.Figure:
    """Clean horizontal ranking of payment channels by KES volume."""
    summary = (
        filtered.groupby("Transaction Type", as_index=False)
        .agg(Paid_In=("Paid In", "sum"), Withdrawn=("Withdrawn", "sum"))
    )
    summary["Volume"] = summary["Paid_In"] + summary["Withdrawn"]
    summary["Is_Inflow"] = summary["Paid_In"] >= summary["Withdrawn"]
    summary = summary.sort_values("Volume", ascending=True)

    colors = [GREEN if is_in else SLATE_BAR for is_in in summary["Is_Inflow"]]
    max_v = summary["Volume"].max() if not summary.empty else 1

    fig = go.Figure(
        go.Bar(
            x=summary["Volume"],
            y=summary["Transaction Type"],
            orientation="h",
            marker={"color": colors, "cornerradius": 4},
            text=[f"KES {v:,.0f}" for v in summary["Volume"]],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{y}: KES %{x:,.0f}<extra></extra>",
        )
    )
    fig.update_layout(
        height=275,
        margin={"l": 6, "r": 24, "t": 12, "b": 6},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis={"gridcolor": "#F3F4F6", "range": [0, max_v * 1.38], "tickformat": ",.0s"},
        yaxis={"title": None},
        font={"family": "Inter, sans-serif", "color": "#374151", "size": 12},
    )
    return fig


def main() -> None:
    """Render the M-Pesa Financial Workbench."""
    st.set_page_config(
        page_title="M-Pesa Business Tracker",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    st.markdown(WORKBENCH_CSS, unsafe_allow_html=True)

    if "uploaded_csv_bytes" not in st.session_state:
        st.session_state["uploaded_csv_bytes"] = None
        st.session_state["uploaded_csv_name"] = None

    raw_bytes = st.session_state.get("uploaded_csv_bytes")

    # Reserve clean top header row + right-aligned Upload CSV popover
    header_col, upload_col = st.columns([3.4, 1.0])
    with upload_col:
        st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
        with st.popover("Upload M-Pesa CSV", width="stretch"):
            st.caption("Upload a Safaricom Till or Paybill statement CSV.")
            uploaded_file = st.file_uploader(
                "Select statement CSV",
                type=["csv"],
                label_visibility="collapsed",
            )
            if uploaded_file is not None:
                st.session_state["uploaded_csv_bytes"] = uploaded_file.getvalue()
                st.session_state["uploaded_csv_name"] = uploaded_file.name
                raw_bytes = st.session_state["uploaded_csv_bytes"]
            if st.session_state.get("uploaded_csv_name") and st.button("Use Demo Statement", width="stretch"):
                st.session_state["uploaded_csv_bytes"] = None
                st.session_state["uploaded_csv_name"] = None
                raw_bytes = None
            if DEFAULT_DATA_FILE.exists():
                st.download_button(
                    label="Download Sample CSV",
                    data=DEFAULT_DATA_FILE.read_bytes(),
                    file_name="mpesa_sample_template.csv",
                    mime="text/csv",
                    width="stretch",
                )

    try:
        raw_df = load_mpesa_statement(raw_bytes, str(DEFAULT_DATA_FILE))
    except Exception as exc:
        st.error(f"Could not read M-Pesa statement CSV: {exc}")
        st.stop()

    completed_df = raw_df[raw_df["Transaction Status"].str.lower() == "completed"].copy()
    failed_df = raw_df[raw_df["Transaction Status"].str.lower() != "completed"].copy()

    if completed_df.empty:
        st.warning("No completed transactions found in the loaded CSV.")
        st.stop()

    min_date = completed_df["Date"].min()
    max_date = completed_df["Date"].max()
    active_name = st.session_state.get("uploaded_csv_name")
    subtitle_src = (
        f"Uploaded Statement: {html.escape(str(active_name))}"
        if active_name
        else "Savannah Fresh Mart · Till 847291"
    )

    with header_col:
        st.markdown(
            f"""
            <div class="top-header">
              <div>
                <h1 class="merchant-name">M-Pesa Cash Flow &amp; Reconciliation</h1>
                <p class="merchant-meta">
                  <span class="status-dot"></span>{subtitle_src} &nbsp;&middot;&nbsp;
                  {min_date.strftime("%d %b %Y")} – {max_date.strftime("%d %b %Y")} &nbsp;&middot;&nbsp;
                  {len(completed_df)} completed transactions
                </p>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Single clean filter strip
    f_time, f_channel, f_dir = st.columns([2.2, 1.3, 1.0])
    with f_time:
        period_choice = st.segmented_control(
            "Period",
            options=["Last 7 Days", "Last 30 Days", "Full 12 Weeks", "Custom"],
            default="Full 12 Weeks",
        )
        if period_choice is None:
            period_choice = "Full 12 Weeks"

    with f_channel:
        channel_options = ["All Channels"] + sorted(completed_df["Transaction Type"].unique().tolist())
        selected_channel = st.selectbox("Channel", options=channel_options)

    with f_dir:
        direction_choice = st.selectbox(
            "Direction",
            options=["All Cash Flow", "Money In Only", "Money Out Only"],
        )

    if period_choice == "Last 7 Days":
        start_date = max(min_date, max_date - timedelta(days=6))
        end_date = max_date
    elif period_choice == "Last 30 Days":
        start_date = max(min_date, max_date - timedelta(days=29))
        end_date = max_date
    elif period_choice == "Custom":
        d1, d2 = st.columns(2)
        with d1:
            start_date = st.date_input("From", value=min_date, min_value=min_date, max_value=max_date)
        with d2:
            end_date = st.date_input("To", value=max_date, min_value=min_date, max_value=max_date)
    else:
        start_date, end_date = min_date, max_date

    if start_date > end_date:
        st.error("Start date must be on or before end date.")
        st.stop()

    filtered = completed_df[
        (completed_df["Date"] >= start_date) & (completed_df["Date"] <= end_date)
    ].copy()
    if selected_channel != "All Channels":
        filtered = filtered[filtered["Transaction Type"] == selected_channel].copy()
    if direction_choice == "Money In Only":
        filtered = filtered[filtered["Paid In"] > 0].copy()
    elif direction_choice == "Money Out Only":
        filtered = filtered[filtered["Withdrawn"] > 0].copy()

    if filtered.empty:
        st.warning("No completed transactions match the selected filters.")
        st.stop()

    total_in = float(filtered["Paid In"].sum())
    total_out = float(filtered["Withdrawn"].sum())
    net_cash = total_in - total_out
    inflows_only = filtered[filtered["Paid In"] > 0]
    outflows_only = filtered[filtered["Withdrawn"] > 0]
    margin_pct = (net_cash / total_in * 100) if total_in > 0 else 0.0

    # Balance stats for closing float card
    period_all = completed_df[(completed_df["Date"] >= start_date) & (completed_df["Date"] <= end_date)]
    if "Balance" in period_all.columns and not period_all.empty:
        first_row = period_all.iloc[0]
        opening_bal = float(first_row["Balance"] - first_row["Paid In"] + first_row["Withdrawn"])
        closing_bal = float(period_all.iloc[-1]["Balance"])
        lowest_bal = float(period_all["Balance"].min())
    else:
        opening_bal, closing_bal, lowest_bal = 0.0, net_cash, net_cash

    momentum_html = compute_inflow_momentum(completed_df, start_date, end_date)

    # 4 Clean Stripe-style Metric Cards
    m1, m2, m3, m4 = st.columns(4)
    m1.markdown(
        metric_card_html(
            "Gross Inflows",
            f"KES {total_in:,.0f}",
            f"{momentum_html} &middot; {len(inflows_only)} receipts",
        ),
        unsafe_allow_html=True,
    )
    m2.markdown(
        metric_card_html(
            "Total Outflows",
            f"KES {total_out:,.0f}",
            f"{len(outflows_only)} payouts &amp; sweeps",
        ),
        unsafe_allow_html=True,
    )
    net_cls = "sub-pos" if net_cash >= 0 else "sub-neg"
    net_sign = "+" if net_cash >= 0 else ""
    m3.markdown(
        metric_card_html(
            "Net Cash Flow",
            f"{net_sign}KES {net_cash:,.0f}",
            f'<span class="{net_cls}">{margin_pct:.1f}%</span> cash retention'
            if total_in > 0
            else "Outflow-only filter",
        ),
        unsafe_allow_html=True,
    )
    m4.markdown(
        metric_card_html(
            "Closing M-Pesa Float",
            f"KES {closing_bal:,.0f}",
            f"Open KES {opening_bal:,.0f} &middot; Low KES {lowest_bal:,.0f}",
        ),
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    tab_cash, tab_recon, tab_ledger = st.tabs(
        ["Cash Flow & Float", "Reconciliation & Exceptions", "Transactions & Export"]
    )

    with tab_cash:
        r1_left, r1_right = st.columns([1.45, 1.0])
        with r1_left:
            with st.container(border=True):
                st.markdown('<div class="card-title">M-Pesa Float Balance Over Time</div>', unsafe_allow_html=True)
                st.markdown(
                    '<div class="card-desc">Daily closing Till balance against the KES 50,000 minimum operating float buffer</div>',
                    unsafe_allow_html=True,
                )
                st.plotly_chart(chart_float_balance(period_all), width="stretch")

        with r1_right:
            with st.container(border=True):
                st.markdown('<div class="card-title">Weekly Inflows vs. Outflows</div>', unsafe_allow_html=True)
                st.markdown(
                    '<div class="card-desc">Green = customer money in &middot; Slate = supplier, utility &amp; bank payouts</div>',
                    unsafe_allow_html=True,
                )
                st.plotly_chart(chart_weekly_in_out(filtered), width="stretch")

        r2_left, r2_right = st.columns(2)
        with r2_left:
            with st.container(border=True):
                st.markdown('<div class="card-title">Peak Trading Days (Avg Daily Inflows)</div>', unsafe_allow_html=True)
                st.markdown(
                    '<div class="card-desc">Highest-earning weekday highlighted in green to guide stock &amp; float planning</div>',
                    unsafe_allow_html=True,
                )
                st.plotly_chart(chart_weekday_trading(filtered), width="stretch")

        with r2_right:
            with st.container(border=True):
                st.markdown('<div class="card-title">Payment Channel Mix</div>', unsafe_allow_html=True)
                st.markdown(
                    '<div class="card-desc">Total volume across inflow channels (green) and payout categories (slate)</div>',
                    unsafe_allow_html=True,
                )
                st.plotly_chart(chart_channel_mix(filtered), width="stretch")

    with tab_recon:
        rec_left, rec_right = st.columns([1.0, 1.35])
        with rec_left:
            with st.container(border=True):
                st.markdown('<div class="card-title">Balance Reconciliation Check</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="card-desc">Audits {start_date.strftime("%d %b")} – {end_date.strftime("%d %b %Y")} completed activity</div>',
                    unsafe_allow_html=True,
                )
                p_in = float(period_all["Paid In"].sum())
                p_out = float(period_all["Withdrawn"].sum())
                calc_close = opening_bal + p_in - p_out
                variance = closing_bal - calc_close
                var_color = GREEN if abs(variance) < 0.01 else RED
                st.markdown(
                    f"""
                    <div class="recon-row"><span>Opening Float Balance</span><span class="recon-num">KES {opening_bal:,.2f}</span></div>
                    <div class="recon-row"><span>+ Completed Paid In</span><span class="recon-num" style="color:{GREEN};">+ KES {p_in:,.2f}</span></div>
                    <div class="recon-row"><span>- Completed Withdrawn</span><span class="recon-num" style="color:{RED};">- KES {p_out:,.2f}</span></div>
                    <div class="recon-row"><span>= Expected Closing Balance</span><span class="recon-num">KES {calc_close:,.2f}</span></div>
                    <div class="recon-row"><span>Statement Closing Balance</span><span class="recon-num">KES {closing_bal:,.2f}</span></div>
                    <div class="recon-row total"><span>Reconciliation Variance</span><span class="recon-num" style="color:{var_color};">KES {variance:,.2f}</span></div>
                    """,
                    unsafe_allow_html=True,
                )

        with rec_right:
            with st.container(border=True):
                failed_period = failed_df[
                    (failed_df["Date"] >= start_date) & (failed_df["Date"] <= end_date)
                ].copy()
                failed_in_val = float(failed_period["Paid In"].sum())
                st.markdown(
                    f'<div class="card-title">Failed Transactions ({len(failed_period)} excluded)</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f'<div class="card-desc">Uncompleted inflow attempts worth KES {failed_in_val:,.0f} excluded from revenue totals</div>',
                    unsafe_allow_html=True,
                )
                if failed_period.empty:
                    st.info("Zero failed transactions in this date range.")
                else:
                    f_disp = failed_period[
                        ["Receipt No.", "Completion Time", "Transaction Type", "Paid In", "Withdrawn", "Transaction Status"]
                    ].copy()
                    f_disp["Completion Time"] = f_disp["Completion Time"].dt.strftime("%Y-%m-%d %H:%M")
                    st.dataframe(
                        f_disp,
                        width="stretch",
                        hide_index=True,
                        column_config={
                            "Transaction Status": "Status",
                            "Paid In": st.column_config.NumberColumn("Paid In", format="KES %,.0f"),
                            "Withdrawn": st.column_config.NumberColumn("Withdrawn", format="KES %,.0f"),
                        },
                    )

        with st.container(border=True):
            st.markdown('<div class="card-title">Large Payout Review (&gt; 1.5x Median Payout)</div>', unsafe_allow_html=True)
            if outflows_only.empty:
                st.info("No payouts in current filter.")
            else:
                med_out = float(outflows_only["Withdrawn"].median())
                threshold = med_out * 1.5
                large_out = outflows_only[outflows_only["Withdrawn"] > threshold].sort_values(
                    "Withdrawn", ascending=False
                )
                st.markdown(
                    f'<div class="card-desc">Median payout is KES {med_out:,.0f}. Flagging {len(large_out)} payouts above KES {threshold:,.0f} for owner sign-off.</div>',
                    unsafe_allow_html=True,
                )
                if large_out.empty:
                    st.info("No payouts exceed 1.5x the median payout.")
                else:
                    l_disp = large_out[
                        ["Receipt No.", "Completion Time", "Transaction Type", "Details", "Withdrawn"]
                    ].copy()
                    l_disp["Completion Time"] = l_disp["Completion Time"].dt.strftime("%Y-%m-%d %H:%M")
                    st.dataframe(
                        l_disp,
                        width="stretch",
                        hide_index=True,
                        column_config={"Withdrawn": st.column_config.NumberColumn("Amount", format="KES %,.0f")},
                    )

    with tab_ledger:
        with st.container(border=True):
            s1, s2 = st.columns([2.4, 1.0])
            with s1:
                search_term = st.text_input(
                    "Search receipt number, channel, or details",
                    placeholder="e.g. UI1005, Paybill, Supplier...",
                )
            with s2:
                st.markdown("<div style='height: 27px;'></div>", unsafe_allow_html=True)
                include_failed = st.toggle("Include Failed Rows", value=False)

            ledger = (
                raw_df[(raw_df["Date"] >= start_date) & (raw_df["Date"] <= end_date)].copy()
                if include_failed
                else filtered.copy()
            )
            if search_term.strip():
                mask = (
                    ledger["Receipt No."].astype(str).str.contains(search_term, case=False, na=False)
                    | ledger["Details"].astype(str).str.contains(search_term, case=False, na=False)
                    | ledger["Transaction Type"].astype(str).str.contains(search_term, case=False, na=False)
                )
                ledger = ledger[mask].copy()

            ledger = ledger.sort_values("Completion Time", ascending=False)
            export_cols = [
                "Receipt No.",
                "Completion Time",
                "Transaction Type",
                "Details",
                "Transaction Status",
                "Paid In",
                "Withdrawn",
            ]
            if "Balance" in ledger.columns:
                export_cols.append("Balance")

            disp = ledger[export_cols].copy()
            disp["Completion Time"] = disp["Completion Time"].dt.strftime("%Y-%m-%d %H:%M")

            st.dataframe(
                disp,
                width="stretch",
                hide_index=True,
                column_config={
                    "Paid In": st.column_config.NumberColumn("Paid In", format="KES %,.0f"),
                    "Withdrawn": st.column_config.NumberColumn("Withdrawn", format="KES %,.0f"),
                    "Balance": st.column_config.NumberColumn("Balance", format="KES %,.0f"),
                },
            )

            st.download_button(
                label=f"Export {len(disp)} Transactions (CSV)",
                data=disp.to_csv(index=False).encode("utf-8"),
                file_name=f"mpesa_ledger_{start_date}_{end_date}.csv",
                mime="text/csv",
                type="primary",
            )


if __name__ == "__main__":
    main()
