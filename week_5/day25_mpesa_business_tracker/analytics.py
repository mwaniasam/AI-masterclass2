"""KPIs, anomaly detection, CRM aggregations, Excel export, and Plotly chart builders."""

from datetime import date, timedelta
from io import BytesIO
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from styles import PALETTE

WEEKDAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
TICKET_BUCKETS = ["Under KES 500", "KES 500 - 2,000", "KES 2,000 - 10,000", "KES 10,000+"]


def _base_plotly_layout(height: int = 340, margin: dict | None = None) -> dict:
    """Shared transparent Dark Fintech Slate layout for all Plotly charts."""
    return {
        "height": height,
        "margin": margin or {"l": 10, "r": 12, "t": 18, "b": 10},
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(0,0,0,0)",
        "font": {"family": "Inter, sans-serif", "color": PALETTE["muted"], "size": 12},
        "xaxis": {"showgrid": False, "linecolor": PALETTE["border"], "tickfont": {"color": PALETTE["muted"]}},
        "yaxis": {
            "showgrid": True,
            "gridcolor": PALETTE["grid"],
            "zerolinecolor": PALETTE["border"],
            "tickfont": {"color": PALETTE["muted"]},
        },
        "hoverlabel": {
            "bgcolor": "#1E293B",
            "bordercolor": "rgba(255,255,255,0.14)",
            "font": {"color": "#F8FAFC", "family": "Inter, sans-serif", "size": 12},
        },
    }


def _pct_delta(curr: float, prev: float) -> tuple[str, bool | None]:
    """Return formatted delta string and direction flag (True=up, False=down, None=n/a)."""
    if prev <= 0:
        return ("No prior baseline", None)
    pct = (curr - prev) / prev * 100.0
    sign = "+" if pct >= 0 else ""
    return (f"{sign}{pct:.1f}%", pct >= 0)


@st.cache_data
def compute_kpis_with_deltas(
    completed_all: pd.DataFrame,
    filtered: pd.DataFrame,
    start_date: date,
    end_date: date,
) -> dict:
    """Compute top-4 KPIs and period-over-period deltas cleanly."""
    gross_in = float(filtered["Paid In"].sum())
    total_out = float(filtered["Withdrawn"].sum())
    total_fees = float(filtered["Fee"].sum())
    net_cash = gross_in - total_out - total_fees

    window_days = max((end_date - start_date).days + 1, 1)
    prev_end = start_date - timedelta(days=1)
    prev_start = prev_end - timedelta(days=window_days - 1)
    prior_slice = completed_all[(completed_all["Date"] >= prev_start) & (completed_all["Date"] <= prev_end)]

    if not prior_slice.empty:
        p_in = float(prior_slice["Paid In"].sum())
        p_out = float(prior_slice["Withdrawn"].sum())
        p_fees = float(prior_slice["Fee"].sum())
        p_net = p_in - p_out - p_fees
        label_suffix = f"vs prior {window_days}d"
    else:
        # Fallback when viewing the entire statement: compare second half vs first half
        mid_date = start_date + timedelta(days=window_days // 2)
        h1 = filtered[filtered["Date"] < mid_date]
        h2 = filtered[filtered["Date"] >= mid_date]
        p_in = float(h1["Paid In"].sum())
        p_out = float(h1["Withdrawn"].sum())
        p_fees = float(h1["Fee"].sum())
        p_net = p_in - p_out - p_fees
        # Compute half-over-half comparison on h2 vs h1
        c_in, c_out, c_fees = float(h2["Paid In"].sum()), float(h2["Withdrawn"].sum()), float(h2["Fee"].sum())
        c_net = c_in - c_out - c_fees
        label_suffix = "2nd half vs 1st half"
        return {
            "net_cash": net_cash,
            "gross_in": gross_in,
            "total_out": total_out,
            "total_fees": total_fees,
            "net_delta": _pct_delta(c_net, abs(p_net) if p_net != 0 else 0.0),
            "in_delta": _pct_delta(c_in, p_in),
            "out_delta": _pct_delta(c_out, p_out),
            "fee_delta": _pct_delta(c_fees, p_fees),
            "delta_suffix": label_suffix,
        }

    return {
        "net_cash": net_cash,
        "gross_in": gross_in,
        "total_out": total_out,
        "total_fees": total_fees,
        "net_delta": _pct_delta(net_cash, abs(p_net) if p_net != 0 else 0.0),
        "in_delta": _pct_delta(gross_in, p_in),
        "out_delta": _pct_delta(total_out, p_out),
        "fee_delta": _pct_delta(total_fees, p_fees),
        "delta_suffix": label_suffix,
    }


def build_health_insight(filtered: pd.DataFrame, kpis: dict) -> str:
    """Produce a concise 1-sentence executive cash health takeaway."""
    gross_in = kpis["gross_in"]
    net_cash = kpis["net_cash"]
    outflows = filtered[filtered["Withdrawn"] > 0]
    top_cat = (
        outflows.groupby("Category")["Withdrawn"].sum().idxmax()
        if not outflows.empty
        else "None"
    )
    top_cat_val = (
        float(outflows.groupby("Category")["Withdrawn"].sum().max())
        if not outflows.empty
        else 0.0
    )

    if gross_in > 0:
        margin_pct = net_cash / gross_in * 100.0
        direction = "cash-positive" if net_cash >= 0 else "in net cash deficit"
        return (
            f"Business is {direction} at a {margin_pct:.1f}% net cash margin "
            f"(KES {net_cash:,.0f}), with {top_cat} representing the largest outflow at KES {top_cat_val:,.0f}."
        )
    return f"Outflow-only view totaling KES {kpis['total_out']:,.0f}, led by {top_cat} (KES {top_cat_val:,.0f})."


def chart_cash_flow_velocity(filtered: pd.DataFrame, cadence: str = "Weekly") -> go.Figure:
    """Inflows vs. outflows bar chart overlaid with a cumulative Net Balance line."""
    df = filtered.sort_values("Completion Time").copy()
    freq = "W-MON" if cadence == "Weekly" else "D"
    grouped = (
        df.set_index("Completion Time")[["Paid In", "Withdrawn", "Fee"]]
        .resample(freq)
        .sum()
        .reset_index()
    )
    grouped["Net Flow"] = grouped["Paid In"] - grouped["Withdrawn"] - grouped["Fee"]
    grouped["Cumulative Net"] = grouped["Net Flow"].cumsum()
    grouped["Label"] = (
        grouped["Completion Time"].dt.strftime("%d %b")
        if cadence == "Weekly"
        else grouped["Completion Time"].dt.strftime("%d %b")
    )

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=grouped["Completion Time"],
            y=grouped["Paid In"],
            name="Gross Inflows",
            marker_color=PALETTE["emerald"],
            opacity=0.88,
            hovertemplate="Inflows: <b>KES %{y:,.2f}</b><extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            x=grouped["Completion Time"],
            y=grouped["Withdrawn"],
            name="Outflows",
            marker_color=PALETTE["rose"],
            opacity=0.82,
            hovertemplate="Outflows: <b>KES %{y:,.2f}</b><extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=grouped["Completion Time"],
            y=grouped["Cumulative Net"],
            name="Cumulative Net Cash",
            mode="lines+markers",
            line={"color": PALETTE["sky"], "width": 2.6},
            marker={"size": 5, "color": PALETTE["sky"]},
            yaxis="y2",
            hovertemplate="Cumulative Net: <b>KES %{y:,.2f}</b><extra></extra>",
        )
    )

    layout = _base_plotly_layout(height=360, margin={"l": 10, "r": 14, "t": 22, "b": 10})
    layout.update({
        "barmode": "group",
        "hovermode": "x unified",
        "legend": {
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.03,
            "xanchor": "right",
            "x": 1,
            "font": {"color": PALETTE["text"], "size": 12},
        },
        "yaxis": {
            "showgrid": True,
            "gridcolor": PALETTE["grid"],
            "tickprefix": "KES ",
            "tickformat": ",.0f",
            "tickfont": {"color": PALETTE["muted"]},
        },
        "yaxis2": {
            "overlaying": "y",
            "side": "right",
            "showgrid": False,
            "tickprefix": "KES ",
            "tickformat": ",.0f",
            "tickfont": {"color": PALETTE["sky"]},
        },
    })
    fig.update_layout(**layout)
    return fig


def chart_peak_hours_heatmap(filtered: pd.DataFrame) -> go.Figure:
    """Day-of-Week x Hour-of-Day heatmap for M-Pesa inflow revenue."""
    inflows = filtered[filtered["Paid In"] > 0].copy()
    if inflows.empty:
        return go.Figure()

    pivot = (
        inflows.pivot_table(
            index="Weekday",
            columns="Hour",
            values="Paid In",
            aggfunc="sum",
            fill_value=0.0,
        )
        .reindex(WEEKDAY_ORDER)
        .fillna(0.0)
    )
    # Show operating hours present (or 7..20)
    hours = sorted(pivot.columns.tolist())
    x_labels = [f"{h:02d}:00" for h in hours]

    fig = go.Figure(
        go.Heatmap(
            z=pivot.values,
            x=x_labels,
            y=[d[:3] for d in pivot.index],
            colorscale=[
                [0.0, "#0F172A"],
                [0.25, "#064E3B"],
                [0.6, "#059669"],
                [1.0, "#34D399"],
            ],
            hovertemplate="%{y} @ %{x}<br>Revenue: <b>KES %{z:,.2f}</b><extra></extra>",
            colorbar={
                "title": {"text": "KES", "font": {"color": PALETTE["muted"], "size": 11}},
                "tickfont": {"color": PALETTE["muted"], "size": 11},
                "thickness": 12,
            },
        )
    )
    layout = _base_plotly_layout(height=340, margin={"l": 10, "r": 10, "t": 12, "b": 10})
    layout["yaxis"]["showgrid"] = False
    layout["yaxis"]["autorange"] = "reversed"
    fig.update_layout(**layout)
    return fig


def chart_ticket_distribution(filtered: pd.DataFrame) -> go.Figure:
    """Ticket size distribution across SME order brackets."""
    inflows = filtered[filtered["Paid In"] > 0].copy()
    if inflows.empty:
        return go.Figure()

    bins = [0, 500, 2000, 10000, float("inf")]
    inflows["Bracket"] = pd.cut(inflows["Paid In"], bins=bins, labels=TICKET_BUCKETS, right=False)
    grouped = (
        inflows.groupby("Bracket", observed=False)
        .agg(Count=("Receipt No.", "count"), Revenue=("Paid In", "sum"))
        .reindex(TICKET_BUCKETS)
        .fillna(0)
        .reset_index()
    )

    fig = go.Figure(
        go.Bar(
            x=grouped["Bracket"],
            y=grouped["Count"],
            marker={"color": PALETTE["sky"], "cornerradius": 6},
            text=[f"{int(c)} tx<br>KES {r/1000:,.0f}k" for c, r in zip(grouped["Count"], grouped["Revenue"])],
            textposition="outside",
            textfont={"color": PALETTE["text"], "size": 11},
            cliponaxis=False,
            customdata=grouped["Revenue"],
            hovertemplate="%{x}<br>Transactions: %{y}<br>Revenue: <b>KES %{customdata:,.2f}</b><extra></extra>",
        )
    )
    max_c = grouped["Count"].max() if not grouped.empty else 1
    layout = _base_plotly_layout(height=320, margin={"l": 10, "r": 10, "t": 22, "b": 10})
    layout["yaxis"]["range"] = [0, max_c * 1.28]
    layout["yaxis"]["title"] = "Transactions"
    fig.update_layout(**layout)
    return fig


def chart_channel_donut(filtered: pd.DataFrame) -> go.Figure:
    """Donut chart splitting Buy Goods (Till), Paybill, Pochi la Biashara, Direct Send Money."""
    inflows = filtered[filtered["Paid In"] > 0].copy()
    if inflows.empty:
        return go.Figure()

    ch_df = (
        inflows.groupby("Transaction Type", as_index=False)["Paid In"]
        .sum()
        .sort_values("Paid In", ascending=False)
    )
    colors = [PALETTE["emerald"], PALETTE["sky"], "#818CF8", PALETTE["amber"], "#2DD4BF"]

    fig = go.Figure(
        go.Pie(
            labels=ch_df["Transaction Type"],
            values=ch_df["Paid In"],
            hole=0.58,
            marker={"colors": colors[: len(ch_df)], "line": {"color": PALETTE["surface"], "width": 2}},
            textinfo="percent",
            textfont={"color": "#F8FAFC", "size": 12},
            hovertemplate="%{label}<br><b>KES %{value:,.2f}</b> (%{percent})<extra></extra>",
        )
    )
    layout = _base_plotly_layout(height=320, margin={"l": 8, "r": 8, "t": 16, "b": 16})
    layout["legend"] = {
        "orientation": "h",
        "yanchor": "top",
        "y": -0.04,
        "xanchor": "center",
        "x": 0.5,
        "font": {"color": PALETTE["text"], "size": 11.5},
    }
    fig.update_layout(**layout)
    return fig


def chart_fee_breakdown(filtered: pd.DataFrame) -> go.Figure:
    """Safaricom transaction fees broken down by transaction channel."""
    fees_df = (
        filtered[filtered["Fee"] > 0]
        .groupby("Transaction Type", as_index=False)
        .agg(Total_Fee=("Fee", "sum"), Tx_Count=("Receipt No.", "count"))
        .sort_values("Total_Fee", ascending=True)
    )
    if fees_df.empty:
        return go.Figure()

    max_f = fees_df["Total_Fee"].max()
    fig = go.Figure(
        go.Bar(
            x=fees_df["Total_Fee"],
            y=fees_df["Transaction Type"],
            orientation="h",
            marker={"color": PALETTE["amber"], "cornerradius": 6},
            text=[f"KES {f:,.0f} ({int(c)} tx)" for f, c in zip(fees_df["Total_Fee"], fees_df["Tx_Count"])],
            textposition="outside",
            textfont={"color": PALETTE["text"], "size": 11.5},
            cliponaxis=False,
            hovertemplate="%{y}<br>Fees: <b>KES %{x:,.2f}</b><extra></extra>",
        )
    )
    layout = _base_plotly_layout(height=300, margin={"l": 10, "r": 30, "t": 12, "b": 10})
    layout["xaxis"] = {"showgrid": True, "gridcolor": PALETTE["grid"], "range": [0, max_f * 1.42], "tickprefix": "KES "}
    layout["yaxis"] = {"showgrid": False, "tickfont": {"color": PALETTE["text"]}}
    fig.update_layout(**layout)
    return fig


def chart_expense_categories(filtered: pd.DataFrame) -> go.Figure:
    """Horizontal bar breakdown of outgoing spending by category."""
    outflows = filtered[filtered["Withdrawn"] > 0]
    if outflows.empty:
        return go.Figure()

    cat_df = (
        outflows.groupby("Category", as_index=False)["Withdrawn"]
        .sum()
        .sort_values("Withdrawn", ascending=True)
    )
    max_v = cat_df["Withdrawn"].max()
    fig = go.Figure(
        go.Bar(
            x=cat_df["Withdrawn"],
            y=cat_df["Category"],
            orientation="h",
            marker={"color": PALETTE["rose"], "cornerradius": 6},
            text=[f"KES {v:,.0f}" for v in cat_df["Withdrawn"]],
            textposition="outside",
            textfont={"color": PALETTE["text"], "size": 11.5},
            cliponaxis=False,
            hovertemplate="%{y}<br>Spent: <b>KES %{x:,.2f}</b><extra></extra>",
        )
    )
    layout = _base_plotly_layout(height=320, margin={"l": 10, "r": 30, "t": 12, "b": 10})
    layout["xaxis"] = {"showgrid": True, "gridcolor": PALETTE["grid"], "range": [0, max_v * 1.35], "tickprefix": "KES "}
    layout["yaxis"] = {"showgrid": False, "tickfont": {"color": PALETTE["text"]}}
    fig.update_layout(**layout)
    return fig


def analyze_fee_optimization(filtered: pd.DataFrame) -> dict:
    """Identify small frequent withdrawals (<= KES 2,500) that inflate M-Pesa charges."""
    small_wd = filtered[
        (filtered["Transaction Type"] == "Withdrawal")
        & (filtered["Withdrawn"] > 0)
        & (filtered["Withdrawn"] <= 2500)
    ]
    count = int(len(small_wd))
    fees_paid = float(small_wd["Fee"].sum())
    total_wd_val = float(small_wd["Withdrawn"].sum())
    # Estimate batched fee: consolidating into ~KES 18,000 tranches (KES 185/withdrawal tier)
    n_batches = max(int(np.ceil(total_wd_val / 18000.0)), 1) if count > 0 else 0
    batched_est = n_batches * 185.0
    potential_savings = max(fees_paid - batched_est, 0.0)
    return {
        "small_wd_count": count,
        "small_wd_total": total_wd_val,
        "small_wd_fees": fees_paid,
        "potential_savings": potential_savings,
    }


def build_customer_crm(filtered: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Build repeat customers leaderboard and repeat vs one-time revenue split."""
    inflows = filtered[filtered["Paid In"] > 0].copy()
    if inflows.empty:
        return pd.DataFrame(), {"repeat_rev": 0.0, "onetime_rev": 0.0, "repeat_pct": 0.0, "repeat_count": 0}

    crm = (
        inflows.groupby("Counterparty", as_index=False)
        .agg(
            Total_Spent=("Paid In", "sum"),
            Visits=("Receipt No.", "count"),
            Avg_Spend=("Paid In", "mean"),
            Last_Seen=("Completion Time", "max"),
        )
        .sort_values("Total_Spent", ascending=False)
        .reset_index(drop=True)
    )
    total_rev = float(crm["Total_Spent"].sum())
    crm["Share_Pct"] = (crm["Total_Spent"] / total_rev * 100.0).round(1) if total_rev > 0 else 0.0

    repeat_mask = crm["Visits"] > 1
    repeat_rev = float(crm.loc[repeat_mask, "Total_Spent"].sum())
    onetime_rev = float(crm.loc[~repeat_mask, "Total_Spent"].sum())
    repeat_pct = (repeat_rev / total_rev * 100.0) if total_rev > 0 else 0.0

    stats_dict = {
        "repeat_rev": repeat_rev,
        "onetime_rev": onetime_rev,
        "repeat_pct": repeat_pct,
        "repeat_count": int(repeat_mask.sum()),
        "total_customers": int(len(crm)),
    }
    return crm[crm["Visits"] > 1].head(15).copy(), stats_dict


def build_supplier_crm(filtered: pd.DataFrame) -> pd.DataFrame:
    """Build ranked outgoing payee/supplier breakdown."""
    outflows = filtered[filtered["Withdrawn"] > 0].copy()
    if outflows.empty:
        return pd.DataFrame()

    sup = (
        outflows.groupby(["Counterparty", "Category"], as_index=False)
        .agg(
            Total_Paid=("Withdrawn", "sum"),
            Payout_Count=("Receipt No.", "count"),
            Avg_Payout=("Withdrawn", "mean"),
            Fees_Paid=("Fee", "sum"),
            Last_Paid=("Completion Time", "max"),
        )
        .sort_values("Total_Paid", ascending=False)
        .reset_index(drop=True)
    )
    total_out = float(sup["Total_Paid"].sum())
    sup["Share_Pct"] = (sup["Total_Paid"] / total_out * 100.0).round(1) if total_out > 0 else 0.0
    return sup


def detect_anomalies(filtered: pd.DataFrame) -> pd.DataFrame:
    """Flag duplicate payouts (<=10 min), large outflow outliers (>2.5 std), and after-hours withdrawals."""
    flags: list[dict] = []
    outflows = filtered[filtered["Withdrawn"] > 0].sort_values("Completion Time").copy()
    if outflows.empty:
        return pd.DataFrame(columns=["Flag Type", "Severity", "Receipt No.", "Completion Time", "Counterparty", "Amount (KES)", "Reason"])

    # 1. Duplicate outgoing amounts within 10 minutes
    outflows["prev_time"] = outflows["Completion Time"].shift(1)
    outflows["prev_amt"] = outflows["Withdrawn"].shift(1)
    outflows["prev_cp"] = outflows["Counterparty"].shift(1)
    outflows["mins_diff"] = (outflows["Completion Time"] - outflows["prev_time"]).dt.total_seconds() / 60.0

    dups = outflows[
        (outflows["Withdrawn"] == outflows["prev_amt"])
        & (outflows["Counterparty"] == outflows["prev_cp"])
        & (outflows["mins_diff"] <= 10.0)
    ]
    for _, row in dups.iterrows():
        flags.append({
            "Flag Type": "Duplicate Payout (<=10m)",
            "Severity": "High",
            "Receipt No.": row["Receipt No."],
            "Completion Time": row["Completion Time"].strftime("%Y-%m-%d %H:%M"),
            "Counterparty": row["Counterparty"],
            "Amount (KES)": float(row["Withdrawn"]),
            "Reason": f"Repeated identical KES {row['Withdrawn']:,.0f} payout {row['mins_diff']:.1f} min after prior payment",
        })

    # 2. Large outflow outliers (> mean + 2.5 * std)
    if len(outflows) >= 5:
        mean_out = float(outflows["Withdrawn"].mean())
        std_out = float(outflows["Withdrawn"].std(ddof=0))
        cutoff = mean_out + 2.5 * std_out
        if std_out > 0:
            outliers = outflows[outflows["Withdrawn"] > cutoff]
            for _, row in outliers.iterrows():
                flags.append({
                    "Flag Type": "Large Outflow (>2.5 SD)",
                    "Severity": "Medium",
                    "Receipt No.": row["Receipt No."],
                    "Completion Time": row["Completion Time"].strftime("%Y-%m-%d %H:%M"),
                    "Counterparty": row["Counterparty"],
                    "Amount (KES)": float(row["Withdrawn"]),
                    "Reason": f"Exceeds 2.5-SD threshold (KES {cutoff:,.0f}); verify invoice/bank transfer",
                })

    # 3. After-hours withdrawals (22:00 to 04:59)
    ah = outflows[
        (outflows["Transaction Type"] == "Withdrawal")
        & ((outflows["Hour"] >= 22) | (outflows["Hour"] < 5))
    ]
    for _, row in ah.iterrows():
        flags.append({
            "Flag Type": "After-Hours Withdrawal",
            "Severity": "High",
            "Receipt No.": row["Receipt No."],
            "Completion Time": row["Completion Time"].strftime("%Y-%m-%d %H:%M"),
            "Counterparty": row["Counterparty"],
            "Amount (KES)": float(row["Withdrawn"]),
            "Reason": f"Cash withdrawal recorded outside business hours ({int(row['Hour']):02d}:00)",
        })

    if not flags:
        return pd.DataFrame(columns=["Flag Type", "Severity", "Receipt No.", "Completion Time", "Counterparty", "Amount (KES)", "Reason"])
    return pd.DataFrame(flags).sort_values("Amount (KES)", ascending=False).reset_index(drop=True)


def export_excel_workbook(filtered: pd.DataFrame, anomalies_df: pd.DataFrame, kpis: dict) -> bytes:
    """Create a multi-sheet accountant-ready Excel workbook in memory."""
    buf = BytesIO()
    pnl_rows = [
        {"Line Item": "Gross M-Pesa Inflows", "Amount (KES)": round(kpis["gross_in"], 2)},
        {"Line Item": "Total Outgoing Payouts", "Amount (KES)": -round(kpis["total_out"], 2)},
        {"Line Item": "Total Safaricom Transaction Fees", "Amount (KES)": -round(kpis["total_fees"], 2)},
        {"Line Item": "Net Cash Flow", "Amount (KES)": round(kpis["net_cash"], 2)},
    ]
    pnl_df = pd.DataFrame(pnl_rows)

    cat_summary = (
        filtered.groupby("Category", as_index=False)
        .agg(
            Transactions=("Receipt No.", "count"),
            Paid_In_KES=("Paid In", "sum"),
            Withdrawn_KES=("Withdrawn", "sum"),
            Fees_KES=("Fee", "sum"),
        )
        .sort_values("Withdrawn_KES", ascending=False)
    )

    tx_export = filtered[
        [
            "Receipt No.",
            "Completion Time",
            "Transaction Type",
            "Category",
            "Counterparty",
            "Details",
            "Transaction Status",
            "Paid In",
            "Withdrawn",
            "Fee",
            "Net Cash Flow",
            "Balance",
        ]
    ].copy()
    tx_export["Completion Time"] = tx_export["Completion Time"].dt.strftime("%Y-%m-%d %H:%M:%S")

    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        pnl_df.to_excel(writer, sheet_name="Summary P&L", index=False)
        cat_summary.to_excel(writer, sheet_name="Category Summary", index=False)
        tx_export.to_excel(writer, sheet_name="Categorized Transactions", index=False)
        anomalies_df.to_excel(writer, sheet_name="Anomaly Flags", index=False)

    return buf.getvalue()
