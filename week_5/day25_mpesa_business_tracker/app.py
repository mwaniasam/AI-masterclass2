"""M-Pesa Business Tracker - Fintech Cash Flow & Till Analytics Dashboard (Day 25).

Clean, executive-grade Streamlit application for Kenyan SME owners and
accountants to track M-Pesa inflows, supplier payouts, channel mix, weekly net
cash flow, and reconciled transaction statements.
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

EMERALD = "#059669"
EMERALD_BAR = "rgba(5, 150, 105, 0.24)"
CORAL = "#E11D48"
SLATE_MUTED = "#64748B"
ACCENT_BLUE = "#0284C7"

CUSTOM_CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

  html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  }

  .stApp {
    background-color: #F8FAFC;
    color: #0F172A;
  }

  .block-container {
    padding-top: 1.4rem;
    padding-bottom: 2.5rem;
    max-width: 1240px;
  }

  #MainMenu { visibility: hidden; }
  footer { visibility: hidden; }
  header[data-testid="stHeader"] {
    background: transparent;
  }

  /* Hero Banner */
  .hero-banner {
    background: linear-gradient(135deg, #0F172A 0%, #132A2E 55%, #065F46 100%);
    color: #FFFFFF;
    border-radius: 16px;
    padding: 22px 28px;
    margin-bottom: 18px;
    box-shadow: 0 12px 28px -8px rgba(15, 23, 42, 0.22);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 16px;
  }
  .hero-eyebrow {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.11em;
    text-transform: uppercase;
    color: #34D399;
    margin-bottom: 5px;
  }
  .hero-title {
    font-size: 26px;
    font-weight: 700;
    letter-spacing: -0.02em;
    margin: 0 0 4px 0;
    color: #FFFFFF;
  }
  .hero-subtitle {
    font-size: 13.5px;
    color: #CBD5E1;
    margin: 0;
  }
  .hero-badges {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    align-items: center;
  }
  .hero-pill {
    background: rgba(255, 255, 255, 0.10);
    border: 1px solid rgba(255, 255, 255, 0.18);
    color: #F8FAFC;
    padding: 6px 12px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 500;
  }
  .hero-pill strong {
    color: #34D399;
  }

  /* Fintech KPI Cards */
  .kpi-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    padding: 18px 20px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    height: 100%;
  }
  .kpi-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
  }
  .kpi-label {
    font-size: 11.5px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #64748B;
  }
  .kpi-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    display: inline-block;
  }
  .kpi-value {
    font-size: 25px;
    font-weight: 700;
    color: #0F172A;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
    margin-bottom: 10px;
  }
  .kpi-badge {
    display: inline-block;
    font-size: 12px;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 999px;
  }
  .badge-emerald { background: #ECFDF5; color: #047857; }
  .badge-coral   { background: #FFF1F2; color: #BE123C; }
  .badge-blue    { background: #F0F9FF; color: #0369A1; }
  .badge-slate   { background: #F1F5F9; color: #475569; }

  /* Plain-English Insight Bar */
  .insight-strip {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #059669;
    border-radius: 12px;
    padding: 13px 18px;
    margin: 10px 0 18px 0;
    font-size: 13.5px;
    color: #334155;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
  }
  .insight-strip strong { color: #0F172A; }

  .chart-title {
    font-size: 15px;
    font-weight: 700;
    color: #0F172A;
    margin-bottom: 2px;
  }
  .chart-subtitle {
    font-size: 12.5px;
    color: #64748B;
    margin-bottom: 6px;
  }

  /* Emerald accent overrides on Tabs & Segmented Control */
  .stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1px solid #E2E8F0;
    padding-bottom: 4px;
  }
  .stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    padding: 8px 16px;
    font-weight: 600;
    font-size: 13.5px;
    color: #475569;
  }
  .stTabs [aria-selected="true"] {
    background-color: #ECFDF5 !important;
    color: #047857 !important;
  }
  .stTabs [data-baseweb="tab-highlight"] {
    background-color: #059669 !important;
  }
  div[data-testid="stSegmentedControl"] button[aria-checked="true"],
  div[data-testid="stSegmentedControl"] button[aria-pressed="true"] {
    background-color: #ECFDF5 !important;
    border-color: #059669 !important;
    color: #047857 !important;
    font-weight: 600 !important;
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
    """Load, validate, and normalize an M-Pesa business statement CSV."""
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
        lambda row: "Money In" if row["Paid In"] > 0 else ("Money Out" if row["Withdrawn"] > 0 else "Neutral"),
        axis=1,
    )
    return df.sort_values("Completion Time", ascending=False).reset_index(drop=True)


def render_kpi_card(label: str, value: str, badge_text: str, badge_class: str, dot_color: str) -> str:
    """Return escaped HTML for a single fintech KPI card."""
    return f"""
    <div class="kpi-card">
      <div class="kpi-top">
        <span class="kpi-label">{html.escape(label)}</span>
        <span class="kpi-dot" style="background:{dot_color};"></span>
      </div>
      <div class="kpi-value">{html.escape(value)}</div>
      <span class="kpi-badge {badge_class}">{html.escape(badge_text)}</span>
    </div>
    """


def build_daily_cashflow_chart(filtered: pd.DataFrame) -> go.Figure:
    """Daily Money In bars overlaid with 7-day rolling Money In & Money Out trends."""
    daily = (
        filtered.groupby("Date", as_index=False)[["Paid In", "Withdrawn"]]
        .sum()
        .sort_values("Date")
    )
    daily["In_7d"] = daily["Paid In"].rolling(7, min_periods=1).mean()
    daily["Out_7d"] = daily["Withdrawn"].rolling(7, min_periods=1).mean()

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=daily["Date"],
            y=daily["Paid In"],
            name="Daily Money In",
            marker_color=EMERALD_BAR,
            hovertemplate="KES %{y:,.0f}<extra>Daily Money In</extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=daily["Date"],
            y=daily["In_7d"],
            name="7-Day Avg In",
            mode="lines",
            line={"color": EMERALD, "width": 3.0},
            hovertemplate="KES %{y:,.0f}<extra>7-Day Avg In</extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=daily["Date"],
            y=daily["Out_7d"],
            name="7-Day Avg Out",
            mode="lines",
            line={"color": CORAL, "width": 2.2, "dash": "dash"},
            hovertemplate="KES %{y:,.0f}<extra>7-Day Avg Out</extra>",
        )
    )
    fig.update_layout(
        height=330,
        margin={"l": 8, "r": 8, "t": 12, "b": 8},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1},
        xaxis={"showgrid": False, "linecolor": "#E2E8F0"},
        yaxis={
            "title": None,
            "gridcolor": "#F1F5F9",
            "tickprefix": "KES ",
            "tickformat": ",.0f",
        },
        font={"family": "Inter, sans-serif", "color": "#334155", "size": 12},
    )
    return fig


def build_channel_mix_chart(filtered: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart ranking channels colored by Inflow vs Outflow."""
    summary = (
        filtered.groupby("Transaction Type", as_index=False)
        .agg(Paid_In=("Paid In", "sum"), Withdrawn=("Withdrawn", "sum"))
    )
    summary["Volume"] = summary["Paid_In"] + summary["Withdrawn"]
    summary["Kind"] = summary.apply(
        lambda r: "Inflow" if r["Paid_In"] >= r["Withdrawn"] else "Outflow",
        axis=1,
    )
    summary = summary.sort_values("Volume", ascending=True)

    colors = [EMERALD if k == "Inflow" else CORAL for k in summary["Kind"]]
    fig = go.Figure(
        go.Bar(
            x=summary["Volume"],
            y=summary["Transaction Type"],
            orientation="h",
            marker={"color": colors, "cornerradius": 6},
            text=[f"KES {v:,.0f}" for v in summary["Volume"]],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{y}: KES %{x:,.0f}<extra></extra>",
        )
    )
    max_v = summary["Volume"].max() if not summary.empty else 1
    fig.update_layout(
        height=330,
        margin={"l": 8, "r": 24, "t": 12, "b": 8},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis={"showgrid": True, "gridcolor": "#F1F5F9", "range": [0, max_v * 1.40], "tickformat": ",.0s"},
        yaxis={"title": None},
        font={"family": "Inter, sans-serif", "color": "#334155", "size": 12},
    )
    return fig


def build_weekly_performance_chart(filtered: pd.DataFrame) -> go.Figure:
    """Grouped weekly bars with negative Net Cash Flow highlighted in Coral."""
    weekly = (
        filtered.set_index("Completion Time")[["Paid In", "Withdrawn", "Net Cash Flow"]]
        .resample("W-MON")
        .sum()
        .reset_index()
    )
    weekly["Week"] = weekly["Completion Time"].dt.strftime("%b %d")
    net_colors = [ACCENT_BLUE if v >= 0 else CORAL for v in weekly["Net Cash Flow"]]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=weekly["Week"],
            y=weekly["Paid In"],
            name="Money In",
            marker_color=EMERALD,
            hovertemplate="KES %{y:,.0f}<extra>Money In</extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            x=weekly["Week"],
            y=weekly["Net Cash Flow"],
            name="Net Cash Retained",
            marker_color=net_colors,
            hovertemplate="KES %{y:,.0f}<extra>Net Cash Retained</extra>",
        )
    )
    fig.update_layout(
        barmode="group",
        height=300,
        margin={"l": 8, "r": 8, "t": 12, "b": 8},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1},
        xaxis={"showgrid": False, "linecolor": "#E2E8F0"},
        yaxis={"gridcolor": "#F1F5F9", "tickprefix": "KES ", "tickformat": ",.0f", "zerolinecolor": "#CBD5E1"},
        font={"family": "Inter, sans-serif", "color": "#334155", "size": 12},
    )
    return fig


def main() -> None:
    """Render the redesigned M-Pesa Business Tracker dashboard."""
    st.set_page_config(
        page_title="M-Pesa Business Tracker",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    # Popover uploader right in the main bar + optional sidebar template download
    if "uploaded_csv_bytes" not in st.session_state:
        st.session_state["uploaded_csv_bytes"] = None
        st.session_state["uploaded_csv_name"] = None

    with st.sidebar:
        st.subheader("M-Pesa Statement Guide")
        st.caption(
            "Required columns: Receipt No., Completion Time, Details, "
            "Transaction Status, Paid In, Withdrawn."
        )
        if DEFAULT_DATA_FILE.exists():
            st.download_button(
                label="Download Sample CSV Template",
                data=DEFAULT_DATA_FILE.read_bytes(),
                file_name="mpesa_sample_template.csv",
                mime="text/csv",
                width="stretch",
            )

    # Top control bar placed cleanly below hero banner
    uploaded_file = None

    # First read default or session state to render hero immediately
    # We'll mount the uploader inside an obvious top-bar popover right below the hero
    raw_bytes = st.session_state.get("uploaded_csv_bytes")

    # Wait: let's evaluate upload widget cleanly before rendering hero so hero reflects newly uploaded file in 1 pass
    hero_slot = st.empty()

    min_placeholder = None
    ctrl_time, ctrl_ch, ctrl_dir, ctrl_up = st.columns([2.1, 1.25, 1.05, 0.9])
    with ctrl_up:
        st.markdown("<div style='height: 27px;'></div>", unsafe_allow_html=True)
        with st.popover("Upload CSV", width="stretch"):
            st.caption("Upload a Safaricom M-Pesa Till or Paybill statement CSV.")
            uploaded_file = st.file_uploader(
                "Choose CSV file",
                type=["csv"],
                label_visibility="collapsed",
            )
            if uploaded_file is not None:
                st.session_state["uploaded_csv_bytes"] = uploaded_file.getvalue()
                st.session_state["uploaded_csv_name"] = uploaded_file.name
                raw_bytes = st.session_state["uploaded_csv_bytes"]
            if st.session_state.get("uploaded_csv_name") and st.button("Reset to Demo Statement", width="stretch"):
                st.session_state["uploaded_csv_bytes"] = None
                st.session_state["uploaded_csv_name"] = None
                raw_bytes = None
            if DEFAULT_DATA_FILE.exists():
                st.download_button(
                    label="Sample CSV Template",
                    data=DEFAULT_DATA_FILE.read_bytes(),
                    file_name="mpesa_sample_template.csv",
                    mime="text/csv",
                    width="stretch",
                )

    try:
        raw_df = load_mpesa_statement(raw_bytes, str(DEFAULT_DATA_FILE))
    except Exception as exc:
        st.error(f"Could not read the uploaded M-Pesa CSV: {exc}")
        st.stop()

    completed_df = raw_df[raw_df["Transaction Status"].str.lower() == "completed"].copy()
    failed_df = raw_df[raw_df["Transaction Status"].str.lower() != "completed"].copy()

    if completed_df.empty:
        st.warning("No completed transactions were found in this statement.")
        st.stop()

    latest_dt = completed_df["Completion Time"].max()
    active_name = st.session_state.get("uploaded_csv_name")
    source_label = (
        f"Uploaded Statement: {html.escape(str(active_name))}"
        if active_name
        else "Savannah Fresh Mart · Till 847291"
    )

    hero_slot.markdown(
        f"""
        <div class="hero-banner">
          <div>
            <div class="hero-eyebrow">M-Pesa Business Intelligence</div>
            <div class="hero-title">M-Pesa Business Tracker</div>
            <p class="hero-subtitle">{source_label}</p>
          </div>
          <div class="hero-badges">
            <span class="hero-pill"><strong>{len(completed_df)}</strong> Completed Tx</span>
            <span class="hero-pill">{len(failed_df)} Failed Excluded</span>
            <span class="hero-pill">Latest: {latest_dt.strftime("%d %b %Y")}</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    min_date = completed_df["Date"].min()
    max_date = completed_df["Date"].max()

    with ctrl_time:
        period_choice = st.segmented_control(
            "Time Window",
            options=["Last 7 Days", "Last 30 Days", "Full Period", "Custom"],
            default="Full Period",
        )
        if period_choice is None:
            period_choice = "Full Period"

    channel_options = ["All Channels"] + sorted(completed_df["Transaction Type"].unique().tolist())
    with ctrl_ch:
        selected_channel = st.selectbox("Channel", options=channel_options)

    with ctrl_dir:
        direction_choice = st.selectbox(
            "Cash Direction",
            options=["All Cash Flow", "Money In Only", "Money Out Only"],
        )

    if period_choice == "Last 7 Days":
        start_date = max(min_date, max_date - timedelta(days=6))
        end_date = max_date
    elif period_choice == "Last 30 Days":
        start_date = max(min_date, max_date - timedelta(days=29))
        end_date = max_date
    elif period_choice == "Custom":
        d_col1, d_col2 = st.columns(2)
        with d_col1:
            start_date = st.date_input("From Date", value=min_date, min_value=min_date, max_value=max_date)
        with d_col2:
            end_date = st.date_input("To Date", value=max_date, min_value=min_date, max_value=max_date)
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
        st.warning("No completed transactions match your selected window and filters.")
        st.stop()

    total_in = float(filtered["Paid In"].sum())
    total_out = float(filtered["Withdrawn"].sum())
    net_cash = total_in - total_out
    inflows_only = filtered[filtered["Paid In"] > 0]
    outflows_only = filtered[filtered["Withdrawn"] > 0]
    avg_ticket = float(inflows_only["Paid In"].mean()) if not inflows_only.empty else 0.0
    retention_pct = (net_cash / total_in * 100) if total_in > 0 else 0.0

    # 4 Fintech KPI Cards
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(
        render_kpi_card(
            "Money In",
            f"KES {total_in:,.0f}",
            f"{len(inflows_only)} customer payments",
            "badge-emerald",
            EMERALD,
        ),
        unsafe_allow_html=True,
    )
    k2.markdown(
        render_kpi_card(
            "Money Out",
            f"KES {total_out:,.0f}",
            f"{len(outflows_only)} payouts & sweeps",
            "badge-coral",
            CORAL,
        ),
        unsafe_allow_html=True,
    )
    k3.markdown(
        render_kpi_card(
            "Net Cash Retained",
            f"KES {net_cash:,.0f}",
            f"{retention_pct:.1f}% retention" if total_in > 0 else "Outflow-only view",
            "badge-blue" if net_cash >= 0 else "badge-coral",
            ACCENT_BLUE if net_cash >= 0 else CORAL,
        ),
        unsafe_allow_html=True,
    )
    k4.markdown(
        render_kpi_card(
            "Avg Sale Ticket",
            f"KES {avg_ticket:,.0f}",
            f"{start_date.strftime('%d %b')} - {end_date.strftime('%d %b')}",
            "badge-slate",
            SLATE_MUTED,
        ),
        unsafe_allow_html=True,
    )

    # Smart Plain-English Insight Strip
    top_channel_row = (
        inflows_only.groupby("Transaction Type")["Paid In"].sum().sort_values(ascending=False)
        if not inflows_only.empty
        else pd.Series(dtype=float)
    )
    top_ch_txt = (
        f"<strong>Top Inflow Channel:</strong> {html.escape(str(top_channel_row.index[0]))} "
        f"(KES {top_channel_row.iloc[0]:,.0f}, {top_channel_row.iloc[0] / total_in * 100:.1f}% of money in)"
        if not top_channel_row.empty and total_in > 0
        else "<strong>Current View:</strong> Outflow transactions only"
    )
    weekly_totals = filtered.set_index("Completion Time")["Paid In"].resample("W-MON").sum()
    best_week_txt = (
        f" · <strong>Best Week:</strong> {weekly_totals.idxmax().strftime('%d %b %Y')} (KES {weekly_totals.max():,.0f})"
        if not weekly_totals.empty and weekly_totals.max() > 0
        else ""
    )
    st.markdown(
        f'<div class="insight-strip">{top_ch_txt}{best_week_txt}</div>',
        unsafe_allow_html=True,
    )

    # Clean Tabbed Workspace
    tab_overview, tab_channels, tab_statements = st.tabs(
        ["Overview & Trends", "Channel Breakdown", "Statements & Export"]
    )

    with tab_overview:
        c_left, c_right = st.columns([1.42, 1.0])
        with c_left:
            with st.container(border=True):
                st.markdown('<div class="chart-title">Daily Cash Flow Trend</div>', unsafe_allow_html=True)
                st.markdown(
                    '<div class="chart-subtitle">Daily inflows (bars) with 7-day rolling averages showing growth vs. payouts</div>',
                    unsafe_allow_html=True,
                )
                st.plotly_chart(build_daily_cashflow_chart(filtered), width="stretch")

        with c_right:
            with st.container(border=True):
                st.markdown('<div class="chart-title">Volume by Payment Channel</div>', unsafe_allow_html=True)
                st.markdown(
                    '<div class="chart-subtitle">Green = customer inflows · Red = supplier, utility & bank payouts</div>',
                    unsafe_allow_html=True,
                )
                st.plotly_chart(build_channel_mix_chart(filtered), width="stretch")

        with st.container(border=True):
            st.markdown('<div class="chart-title">Weekly Revenue vs. Net Cash Retained</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="chart-subtitle">Blue = positive net retention · Red = weeks with large bulk supplier or bank sweeps</div>',
                unsafe_allow_html=True,
            )
            st.plotly_chart(build_weekly_performance_chart(filtered), width="stretch")

    with tab_channels:
        in_col, out_col = st.columns(2)
        with in_col:
            with st.container(border=True):
                st.markdown('<div class="chart-title">Customer Inflow Channels</div>', unsafe_allow_html=True)
                st.markdown('<div class="chart-subtitle">Share of completed money received</div>', unsafe_allow_html=True)
                if inflows_only.empty:
                    st.info("No inflow transactions in the current filter.")
                else:
                    in_tbl = (
                        inflows_only.groupby("Transaction Type", as_index=False)
                        .agg(Transactions=("Receipt No.", "count"), Total_KES=("Paid In", "sum"))
                        .sort_values("Total_KES", ascending=False)
                    )
                    in_tbl["Share %"] = (in_tbl["Total_KES"] / in_tbl["Total_KES"].sum() * 100).round(1)
                    st.dataframe(
                        in_tbl,
                        width="stretch",
                        hide_index=True,
                        column_config={
                            "Transaction Type": "Channel",
                            "Total_KES": st.column_config.NumberColumn("Total In (KES)", format="KES %,.0f"),
                            "Share %": st.column_config.ProgressColumn("Share", min_value=0, max_value=100, format="%.1f%%"),
                        },
                    )

        with out_col:
            with st.container(border=True):
                st.markdown('<div class="chart-title">Supplier, Utility & Float Payouts</div>', unsafe_allow_html=True)
                st.markdown('<div class="chart-subtitle">Where business cash is spent or swept</div>', unsafe_allow_html=True)
                if outflows_only.empty:
                    st.info("No outflow transactions in the current filter.")
                else:
                    out_tbl = (
                        outflows_only.groupby("Transaction Type", as_index=False)
                        .agg(Transactions=("Receipt No.", "count"), Total_KES=("Withdrawn", "sum"))
                        .sort_values("Total_KES", ascending=False)
                    )
                    out_tbl["Share %"] = (out_tbl["Total_KES"] / out_tbl["Total_KES"].sum() * 100).round(1)
                    st.dataframe(
                        out_tbl,
                        width="stretch",
                        hide_index=True,
                        column_config={
                            "Transaction Type": "Category",
                            "Total_KES": st.column_config.NumberColumn("Total Out (KES)", format="KES %,.0f"),
                            "Share %": st.column_config.ProgressColumn("Share", min_value=0, max_value=100, format="%.1f%%"),
                        },
                    )

    with tab_statements:
        with st.container(border=True):
            s_col1, s_col2 = st.columns([2.2, 1.0])
            with s_col1:
                search_term = st.text_input(
                    "Search receipt number or details",
                    placeholder="e.g. UI1005 or Paybill or Supplier...",
                )
            with s_col2:
                st.markdown("<div style='height: 27px;'></div>", unsafe_allow_html=True)
                include_failed = st.toggle("Show Failed / Excluded Rows", value=False)

            table_source = raw_df[
                (raw_df["Date"] >= start_date) & (raw_df["Date"] <= end_date)
            ].copy()
            if not include_failed:
                table_source = filtered.copy()
            if search_term.strip():
                mask = (
                    table_source["Receipt No."].astype(str).str.contains(search_term, case=False, na=False)
                    | table_source["Details"].astype(str).str.contains(search_term, case=False, na=False)
                    | table_source["Transaction Type"].astype(str).str.contains(search_term, case=False, na=False)
                )
                table_source = table_source[mask].copy()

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
            if "Balance" in table_source.columns:
                export_cols.append("Balance")

            display_tx = table_source[export_cols].copy()
            display_tx["Completion Time"] = display_tx["Completion Time"].dt.strftime("%Y-%m-%d %H:%M")

            st.dataframe(
                display_tx,
                width="stretch",
                hide_index=True,
                column_config={
                    "Paid In": st.column_config.NumberColumn("Paid In", format="KES %,.0f"),
                    "Withdrawn": st.column_config.NumberColumn("Withdrawn", format="KES %,.0f"),
                    "Net Cash Flow": st.column_config.NumberColumn("Net Cash", format="KES %,.0f"),
                    "Balance": st.column_config.NumberColumn("Balance", format="KES %,.0f"),
                },
            )

            st.download_button(
                label=f"Export {len(display_tx)} Transactions to CSV",
                data=display_tx.to_csv(index=False).encode("utf-8"),
                file_name=f"mpesa_statement_{start_date}_{end_date}.csv",
                mime="text/csv",
                type="primary",
            )


if __name__ == "__main__":
    main()
