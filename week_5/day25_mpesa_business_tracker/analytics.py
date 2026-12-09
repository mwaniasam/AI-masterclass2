"""KPIs, treasury metrics, anomaly detection, CRM aggregations, Excel export, and Plotly chart builders."""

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
    """Shared Light Editorial layout for all Plotly charts."""
    return {
        "height": height,
        "margin": margin or {"l": 8, "r": 12, "t": 16, "b": 8},
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(0,0,0,0)",
        "font": {"family": "Inter, -apple-system, sans-serif", "color": PALETTE["muted"], "size": 12},
        "xaxis": {
            "showgrid": False,
            "linecolor": PALETTE["border"],
            "tickfont": {"color": PALETTE["muted"], "size": 11.5},
        },
        "yaxis": {
            "showgrid": True,
            "gridcolor": "#F1F5F9",
            "griddash": "dot",
            "zerolinecolor": PALETTE["border"],
            "tickfont": {"color": PALETTE["muted"], "size": 11.5},
        },
        "hoverlabel": {
            "bgcolor": "#FFFFFF",
            "bordercolor": "#CBD5E1",
            "font": {"color": "#0F172A", "family": "Inter, sans-serif", "size": 12},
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

    mid_date = start_date + timedelta(days=window_days // 2)
    h1 = filtered[filtered["Date"] < mid_date]
    h2 = filtered[filtered["Date"] >= mid_date]
    p_in, p_out, p_fees = float(h1["Paid In"].sum()), float(h1["Withdrawn"].sum()), float(h1["Fee"].sum())
    p_net = p_in - p_out - p_fees
    c_in, c_out, c_fees = float(h2["Paid In"].sum()), float(h2["Withdrawn"].sum()), float(h2["Fee"].sum())
    c_net = c_in - c_out - c_fees
    return {
        "net_cash": net_cash,
        "gross_in": gross_in,
        "total_out": total_out,
        "total_fees": total_fees,
        "net_delta": _pct_delta(c_net, abs(p_net) if p_net != 0 else 0.0),
        "in_delta": _pct_delta(c_in, p_in),
        "out_delta": _pct_delta(c_out, p_out),
        "fee_delta": _pct_delta(c_fees, p_fees),
        "delta_suffix": "vs prior half",
    }


def compute_sparklines(filtered: pd.DataFrame) -> dict[str, list[float]]:
    """Compute weekly series for inline KPI sparklines."""
    if filtered.empty:
        return {"net": [0.0, 0.0], "in": [0.0, 0.0], "out": [0.0, 0.0], "fees": [0.0, 0.0]}
    df = filtered.sort_values("Completion Time")
    weekly = df.set_index("Completion Time")[["Paid In", "Withdrawn", "Fee"]].resample("W-MON").sum()
    if len(weekly) < 2:
        weekly = df.set_index("Completion Time")[["Paid In", "Withdrawn", "Fee"]].resample("D").sum()
    net_series = (weekly["Paid In"] - weekly["Withdrawn"] - weekly["Fee"]).cumsum()
    return {
        "net": net_series.tolist(),
        "in": weekly["Paid In"].tolist(),
        "out": weekly["Withdrawn"].tolist(),
        "fees": weekly["Fee"].tolist(),
    }


def compute_treasury_metrics(filtered: pd.DataFrame, kpis: dict, start_date: date, end_date: date) -> dict:
    """Compute working capital, float balance, velocity, and estimated cash-advance capacity."""
    ordered = filtered.sort_values("Completion Time")
    closing_balance = float(ordered["Balance"].iloc[-1]) if not ordered.empty else 0.0
    days = max((end_date - start_date).days + 1, 1)
    daily_inflow = kpis["gross_in"] / days
    daily_burn = (kpis["total_out"] + kpis["total_fees"]) / days
    net_margin_pct = (kpis["net_cash"] / kpis["gross_in"] * 100.0) if kpis["gross_in"] > 0 else 0.0

    # Trailing 60-day throughput estimate for SME working capital benchmark
    cutoff_60d = end_date - timedelta(days=59)
    in_60d = float(filtered[filtered["Date"] >= cutoff_60d]["Paid In"].sum())
    credit_capacity = round((in_60d * 0.22) / 1000.0) * 1000.0

    total_vol = kpis["gross_in"] + kpis["total_out"] + kpis["total_fees"]
    inflow_share_pct = (kpis["gross_in"] / total_vol * 100.0) if total_vol > 0 else 50.0

    return {
        "closing_balance": closing_balance,
        "daily_inflow": daily_inflow,
        "daily_burn": daily_burn,
        "net_margin_pct": net_margin_pct,
        "credit_capacity": credit_capacity,
        "inflow_share_pct": inflow_share_pct,
    }


def build_health_insight(filtered: pd.DataFrame, kpis: dict) -> str:
    """Produce a concise 1-sentence executive cash health takeaway."""
    gross_in = kpis["gross_in"]
    net_cash = kpis["net_cash"]
    outflows = filtered[filtered["Withdrawn"] > 0]
    top_cat = outflows.groupby("Category")["Withdrawn"].sum().idxmax() if not outflows.empty else "None"
    top_cat_val = float(outflows.groupby("Category")["Withdrawn"].sum().max()) if not outflows.empty else 0.0

    if gross_in > 0:
        margin_pct = net_cash / gross_in * 100.0
        direction = "cash-positive" if net_cash >= 0 else "in net cash deficit"
        return (
            f"Business is {direction} at a {margin_pct:.1f}% net cash margin "
            f"(KES {net_cash:,.0f}), with {top_cat} representing the largest outflow at KES {top_cat_val:,.0f}."
        )
    return f"Outflow-only view totaling KES {kpis['total_out']:,.0f}, led by {top_cat} (KES {top_cat_val:,.0f})."


def build_action_queue(filtered: pd.DataFrame, anomalies_df: pd.DataFrame, opt: dict, failed_count: int) -> list[dict]:
    """Generate prioritized Ramp-style treasury and operational action items."""
    actions: list[dict] = []
    high_flags = int((anomalies_df["Severity"] == "High").sum()) if not anomalies_df.empty else 0
    if not anomalies_df.empty:
        actions.append({
            "severity": "high" if high_flags > 0 else "amber",
            "title": f"{len(anomalies_df)} flagged outflows require review",
            "desc": f"{high_flags} high-severity duplicate/after-hours alerts detected across outgoing payouts.",
            "badge": "Audit",
        })

    if opt["small_wd_count"] > 0:
        actions.append({
            "severity": "amber",
            "title": f"Consolidate {opt['small_wd_count']} small withdrawals",
            "desc": f"Sub-KES 2,500 cashouts cost KES {opt['small_wd_fees']:,.0f}. Weekly sweeps save ~KES {opt['potential_savings']:,.0f}.",
            "badge": f"-KES {opt['potential_savings']:,.0f}",
        })

    outflows = filtered[filtered["Withdrawn"] > 0]
    if not outflows.empty:
        cat_sums = outflows.groupby("Category")["Withdrawn"].sum()
        top_cat = str(cat_sums.idxmax())
        top_val = float(cat_sums.max())
        share = top_val / float(cat_sums.sum()) * 100.0
        actions.append({
            "severity": "emerald",
            "title": f"Top outflow driver: {top_cat}",
            "desc": f"Accounts for {share:.1f}% of outgoing cash (KES {top_val:,.0f}).",
            "badge": f"{share:.0f}% share",
        })

    if failed_count > 0:
        actions.append({
            "severity": "amber",
            "title": f"{failed_count} failed attempts excluded",
            "desc": "Cancelled or insufficient-balance receipts excluded from KPI totals; inspect in Audit.",
            "badge": f"{failed_count} tx",
        })
    return actions[:4]


def _split_cp_display(cp: str) -> str:
    """Extract clean human/entity display name from masked M-Pesa Counterparty strings."""
    if " - " in cp:
        parts = cp.split(" - ", 1)
        if parts[0].strip().replace("*", "").isdigit():
            return parts[1].strip()
    return cp


def _initials(name: str) -> str:
    tokens = [t for t in name.replace("-", " ").split() if t and t[0].isalnum()]
    if len(tokens) >= 2:
        return (tokens[0][0] + tokens[1][0]).upper()
    if tokens:
        return tokens[0][:2].upper()
    return "MP"


def build_recent_activity(filtered: pd.DataFrame, limit: int = 7) -> list[dict]:
    """Build clean recent transaction feed items for Overview."""
    recent = filtered.sort_values("Completion Time", ascending=False).head(limit)
    items: list[dict] = []
    for _, row in recent.iterrows():
        is_in = float(row["Paid In"]) > 0
        amt = float(row["Paid In"]) if is_in else float(row["Withdrawn"])
        name = _split_cp_display(str(row["Counterparty"]))
        meta = f"{row['Transaction Type']} · {row['Completion Time'].strftime('%d %b, %H:%M')}"
        items.append({
            "name": name,
            "meta": meta,
            "initials": _initials(name),
            "is_inflow": is_in,
            "amount": amt,
        })
    return items


def build_channel_mix(filtered: pd.DataFrame) -> list[dict]:
    """Compute inflow share by payment channel for clean HTML stacked visualization."""
    inflows = filtered[filtered["Paid In"] > 0]
    if inflows.empty:
        return []
    grouped = (
        inflows.groupby("Transaction Type", as_index=False)
        .agg(amount=("Paid In", "sum"), count=("Receipt No.", "count"))
        .sort_values("amount", ascending=False)
    )
    total = float(grouped["amount"].sum())
    colors = ["#059669", "#0F172A", "#4F46E5", "#64748B", "#94A3B8"]
    out = []
    for idx, row in enumerate(grouped.itertuples(index=False)):
        out.append({
            "channel": str(row.Transaction_Type) if hasattr(row, "Transaction_Type") else str(row[0]),
            "amount": float(row.amount),
            "count": int(row.count),
            "pct": (float(row.amount) / total * 100.0) if total > 0 else 0.0,
            "color": colors[idx % len(colors)],
        })
    return out


def chart_cash_flow_velocity(
    filtered: pd.DataFrame,
    cadence: str = "Weekly",
    view_mode: str = "Net Curve",
) -> go.Figure:
    """Editorial cash flow chart supporting Net Curve (area) or Cash In / Out (bars)."""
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

    fig = go.Figure()
    if view_mode in {"Net Curve", "Net Balance Curve"}:
        fig.add_trace(
            go.Scatter(
                x=grouped["Completion Time"],
                y=grouped["Cumulative Net"],
                name="Cumulative Net Cash",
                mode="lines+markers" if len(grouped) <= 20 else "lines",
                line={"color": PALETTE["emerald"], "width": 2.6, "shape": "spline", "smoothing": 0.45},
                marker={"size": 6, "color": PALETTE["emerald"], "line": {"color": "#FFFFFF", "width": 1.5}},
                fill="tozeroy",
                fillcolor="rgba(5, 150, 105, 0.09)",
                hovertemplate="<b>%{x|%d %b %Y}</b><br>Cumulative Net: <b>KES %{y:,.0f}</b><extra></extra>",
            )
        )
    else:
        fig.add_trace(
            go.Bar(
                x=grouped["Completion Time"],
                y=grouped["Paid In"],
                name="Gross Inflows",
                marker={"color": PALETTE["emerald"], "cornerradius": 4},
                hovertemplate="Inflows: <b>KES %{y:,.0f}</b><extra></extra>",
            )
        )
        fig.add_trace(
            go.Bar(
                x=grouped["Completion Time"],
                y=grouped["Withdrawn"],
                name="Outflows",
                marker={"color": "#CBD5E1", "cornerradius": 4},
                hovertemplate="Outflows: <b>KES %{y:,.0f}</b><extra></extra>",
            )
        )

    layout = _base_plotly_layout(height=320, margin={"l": 6, "r": 10, "t": 18, "b": 8})
    layout.update({
        "barmode": "group",
        "hovermode": "x unified",
        "legend": {
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1,
            "font": {"color": PALETTE["slate_mid"], "size": 12},
        },
        "yaxis": {
            "showgrid": True,
            "gridcolor": "#F1F5F9",
            "griddash": "dot",
            "tickprefix": "KES ",
            "tickformat": ",.0f",
            "tickfont": {"color": PALETTE["muted"], "size": 11.5},
        },
    })
    fig.update_layout(**layout)
    return fig


def chart_peak_hours_heatmap(filtered: pd.DataFrame) -> go.Figure:
    """Porcelain-to-emerald calendar heatmap for Day-of-Week x Hour-of-Day revenue."""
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
    hours = sorted(pivot.columns.tolist())
    x_labels = [f"{h:02d}:00" for h in hours]

    fig = go.Figure(
        go.Heatmap(
            z=pivot.values,
            x=x_labels,
            y=[d[:3] for d in pivot.index],
            xgap=3,
            ygap=3,
            colorscale=[
                [0.0, "#F1F5F9"],
                [0.2, "#D1FAE5"],
                [0.55, "#34D399"],
                [1.0, "#047857"],
            ],
            hovertemplate="%{y} at %{x}<br>Revenue: <b>KES %{z:,.0f}</b><extra></extra>",
            colorbar={
                "title": {"text": "KES", "font": {"color": PALETTE["muted"], "size": 11}},
                "tickfont": {"color": PALETTE["muted"], "size": 11},
                "thickness": 10,
                "outlinewidth": 0,
            },
        )
    )
    layout = _base_plotly_layout(height=330, margin={"l": 8, "r": 8, "t": 10, "b": 8})
    layout["yaxis"]["showgrid"] = False
    layout["yaxis"]["autorange"] = "reversed"
    fig.update_layout(**layout)
    return fig


def chart_ticket_distribution(filtered: pd.DataFrame) -> go.Figure:
    """Clean slate/emerald ticket size distribution across SME order brackets."""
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

    peak_idx = int(grouped["Count"].idxmax()) if not grouped.empty else 0
    bar_colors = [PALETTE["emerald"] if i == peak_idx else "#94A3B8" for i in range(len(grouped))]

    fig = go.Figure(
        go.Bar(
            x=grouped["Bracket"],
            y=grouped["Count"],
            marker={"color": bar_colors, "cornerradius": 6},
            text=[f"{int(c)} tx<br>KES {r/1000:,.0f}k" for c, r in zip(grouped["Count"], grouped["Revenue"])],
            textposition="outside",
            textfont={"color": PALETTE["slate_mid"], "size": 11},
            cliponaxis=False,
            customdata=grouped["Revenue"],
            hovertemplate="%{x}<br>Transactions: %{y}<br>Revenue: <b>KES %{customdata:,.0f}</b><extra></extra>",
        )
    )
    max_c = grouped["Count"].max() if not grouped.empty else 1
    layout = _base_plotly_layout(height=300, margin={"l": 8, "r": 8, "t": 22, "b": 8})
    layout["yaxis"]["range"] = [0, max_c * 1.3]
    layout["yaxis"]["title"] = "Receipts"
    fig.update_layout(**layout)
    return fig


def chart_fee_breakdown(filtered: pd.DataFrame) -> go.Figure:
    """Safaricom transaction fees with hierarchical emphasis on highest fee driver."""
    fees_df = (
        filtered[filtered["Fee"] > 0]
        .groupby("Transaction Type", as_index=False)
        .agg(Total_Fee=("Fee", "sum"), Tx_Count=("Receipt No.", "count"))
        .sort_values("Total_Fee", ascending=True)
    )
    if fees_df.empty:
        return go.Figure()

    max_f = fees_df["Total_Fee"].max()
    colors = ["#D97706" if v == max_f else "#CBD5E1" for v in fees_df["Total_Fee"]]
    fig = go.Figure(
        go.Bar(
            x=fees_df["Total_Fee"],
            y=fees_df["Transaction Type"],
            orientation="h",
            marker={"color": colors, "cornerradius": 6},
            text=[f"KES {f:,.0f} ({int(c)} tx)" for f, c in zip(fees_df["Total_Fee"], fees_df["Tx_Count"])],
            textposition="outside",
            textfont={"color": PALETTE["slate_mid"], "size": 11.5},
            cliponaxis=False,
            hovertemplate="%{y}<br>Fees: <b>KES %{x:,.0f}</b><extra></extra>",
        )
    )
    layout = _base_plotly_layout(height=290, margin={"l": 8, "r": 32, "t": 10, "b": 8})
    layout["xaxis"] = {"showgrid": True, "gridcolor": "#F1F5F9", "griddash": "dot", "range": [0, max_f * 1.45], "tickprefix": "KES "}
    layout["yaxis"] = {"showgrid": False, "tickfont": {"color": PALETTE["slate_ink"], "size": 12}}
    fig.update_layout(**layout)
    return fig


def chart_expense_categories(filtered: pd.DataFrame) -> go.Figure:
    """Hierarchical horizontal bar breakdown highlighting primary expense driver."""
    outflows = filtered[filtered["Withdrawn"] > 0]
    if outflows.empty:
        return go.Figure()

    cat_df = (
        outflows.groupby("Category", as_index=False)["Withdrawn"]
        .sum()
        .sort_values("Withdrawn", ascending=True)
    )
    total_out = float(cat_df["Withdrawn"].sum())
    max_v = cat_df["Withdrawn"].max()
    colors = ["#0F172A" if v == max_v else "#94A3B8" for v in cat_df["Withdrawn"]]

    fig = go.Figure(
        go.Bar(
            x=cat_df["Withdrawn"],
            y=cat_df["Category"],
            orientation="h",
            marker={"color": colors, "cornerradius": 6},
            text=[
                f"KES {v:,.0f} ({v / total_out * 100:.0f}%)" if total_out > 0 else f"KES {v:,.0f}"
                for v in cat_df["Withdrawn"]
            ],
            textposition="outside",
            textfont={"color": PALETTE["slate_mid"], "size": 11.5},
            cliponaxis=False,
            hovertemplate="%{y}<br>Spent: <b>KES %{x:,.0f}</b><extra></extra>",
        )
    )
    layout = _base_plotly_layout(height=310, margin={"l": 8, "r": 42, "t": 10, "b": 8})
    layout["xaxis"] = {"showgrid": True, "gridcolor": "#F1F5F9", "griddash": "dot", "range": [0, max_v * 1.42], "tickprefix": "KES "}
    layout["yaxis"] = {"showgrid": False, "tickfont": {"color": PALETTE["slate_ink"], "size": 12}}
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
    """Build repeat customers leaderboard with clean Customer / M-Pesa ID separation."""
    inflows = filtered[filtered["Paid In"] > 0].copy()
    if inflows.empty:
        return pd.DataFrame(), {"repeat_rev": 0.0, "onetime_rev": 0.0, "repeat_pct": 0.0, "repeat_count": 0, "total_customers": 0}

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

    # Separate phone prefix vs name cleanly for commercial CRM readability
    def _extract_id(val: str) -> str:
        if " - " in val and val.split(" - ", 1)[0].strip().replace("*", "").isdigit():
            return val.split(" - ", 1)[0].strip()
        return "-"

    crm["Customer"] = crm["Counterparty"].map(_split_cp_display)
    crm["Mpesa_ID"] = crm["Counterparty"].map(_extract_id)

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
    top_repeat = crm[crm["Visits"] > 1].head(15)[
        ["Customer", "Mpesa_ID", "Total_Spent", "Visits", "Avg_Spend", "Last_Seen", "Share_Pct"]
    ].copy()
    return top_repeat, stats_dict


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
            "Completion Time": row["Completion Time"].strftime("%d %b %H:%M"),
            "Counterparty": row["Counterparty"],
            "Amount (KES)": float(row["Withdrawn"]),
            "Reason": f"Identical KES {row['Withdrawn']:,.0f} payout within {row['mins_diff']:.1f} min",
        })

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
                    "Completion Time": row["Completion Time"].strftime("%d %b %H:%M"),
                    "Counterparty": row["Counterparty"],
                    "Amount (KES)": float(row["Withdrawn"]),
                    "Reason": f"Above 2.5-SD limit (KES {cutoff:,.0f}); verify invoice",
                })

    ah = outflows[
        (outflows["Transaction Type"] == "Withdrawal")
        & ((outflows["Hour"] >= 22) | (outflows["Hour"] < 5))
    ]
    for _, row in ah.iterrows():
        flags.append({
            "Flag Type": "After-Hours Withdrawal",
            "Severity": "High",
            "Receipt No.": row["Receipt No."],
            "Completion Time": row["Completion Time"].strftime("%d %b %H:%M"),
            "Counterparty": row["Counterparty"],
            "Amount (KES)": float(row["Withdrawn"]),
            "Reason": f"Withdrawal outside business hours ({int(row['Hour']):02d}:00)",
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
