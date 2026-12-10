"""Interactive mobile-responsive client analytics dashboard for inklessHQ Juja (inkOS)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="inklessHQ Juja (inkOS) - Client Analytics",
    layout="wide",
    initial_sidebar_state="collapsed",
)

DASH_DIR = Path(__file__).resolve().parent
LOCAL_DATA = DASH_DIR.parent / "data" / "orders_clean.csv"
DAY32_DATA = (
    DASH_DIR.parents[1]
    / "day32_data_acquisition_and_cleaning"
    / "data"
    / "clean"
    / "orders_clean.csv"
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    font-variant-numeric: tabular-nums;
}
#MainMenu, footer { visibility: hidden; }
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2.5rem;
    max-width: 1180px;
}
.hero-band {
    background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
    color: #F8FAFC;
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 1.1rem;
    border: 1px solid #334155;
}
.hero-tag {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #38BDF8;
    margin-bottom: 0.25rem;
}
.hero-title {
    font-size: clamp(1.2rem, 2.6vw, 1.65rem);
    font-weight: 700;
    margin: 0 0 0.35rem 0;
    line-height: 1.25;
}
.hero-sub {
    font-size: 0.88rem;
    color: #CBD5E1;
    margin: 0;
}
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.85rem;
    margin-bottom: 1.1rem;
}
.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-top: 3px solid #0EA5E9;
    border-radius: 10px;
    padding: 0.9rem 1rem;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
}
.kpi-card.risk { border-top-color: #EF4444; }
.kpi-card.profit { border-top-color: #10B981; }
.kpi-card.warn { border-top-color: #F59E0B; }
.kpi-label {
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #64748B;
    margin-bottom: 0.25rem;
}
.kpi-val {
    font-size: clamp(1.15rem, 2vw, 1.45rem);
    font-weight: 700;
    color: #0F172A;
    line-height: 1.2;
}
.kpi-sub {
    font-size: 0.78rem;
    color: #475569;
    margin-top: 0.25rem;
}
@media (max-width: 768px) {
    .kpi-grid { grid-template-columns: 1fr; }
    .block-container { padding-left: 0.9rem; padding-right: 0.9rem; }
}
</style>
"""


@st.cache_data
def load_data() -> pd.DataFrame:
    path = LOCAL_DATA if LOCAL_DATA.exists() else DAY32_DATA
    df = pd.read_csv(path)
    df["created_at"] = pd.to_datetime(df["created_at"])
    return df


def classify_customers(realized: pd.DataFrame) -> pd.DataFrame:
    if realized.empty:
        return pd.DataFrame(columns=["customer_phone", "customer_name", "zone", "rep_referral", "risk_segment", "aug_orders", "aug_rev", "sep_orders", "sep_rev", "rev_change", "last_order_date"])

    aug = realized[realized["order_month"] == "2026-08"].groupby("customer_phone", as_index=False).agg(
        aug_orders=("order_id", "count"), aug_rev=("revenue_kes", "sum")
    )
    sep = realized[realized["order_month"] == "2026-09"].groupby("customer_phone", as_index=False).agg(
        sep_orders=("order_id", "count"), sep_rev=("revenue_kes", "sum")
    )
    prof = realized.sort_values("created_at").groupby("customer_phone", as_index=False).agg(
        customer_name=("customer_name", "last"),
        course=("course", "last"),
        zone=("zone", "last"),
        rep_referral=("rep_referral", "last"),
        last_order_date=("order_date", "max"),
    )
    cust = prof.merge(aug, on="customer_phone", how="left").merge(sep, on="customer_phone", how="left")
    for col in ("aug_orders", "aug_rev", "sep_orders", "sep_rev"):
        cust[col] = cust[col].fillna(0)
    cust["aug_orders"] = cust["aug_orders"].astype(int)
    cust["sep_orders"] = cust["sep_orders"].astype(int)

    def _seg(row: pd.Series) -> str:
        if row["aug_orders"] > 0 and row["sep_orders"] == 0:
            return "Lapsed"
        if row["aug_orders"] > 0 and row["sep_rev"] < 0.5 * row["aug_rev"]:
            return "Declining"
        if row["aug_orders"] > 0:
            return "Active"
        return "New (Sep Only)"

    cust["risk_segment"] = cust.apply(_seg, axis=1)
    cust["rev_change"] = (cust["sep_rev"] - cust["aug_rev"]).round(2)
    return cust


def main() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    df = load_data()

    st.markdown(
        """
        <div class="hero-band">
            <div class="hero-tag">inklessHQ Juja (inkOS)  |  Client Analytics Deliverable</div>
            <div class="hero-title">Customer Retention, Margin Mix &amp; Quote Funnel Explorer</div>
            <p class="hero-sub">Aug 1 - Sep 30, 2026 | Masked phone logs (2547XX***XXX) | Variable direct costs from config.yaml</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("Filters (Zone, Month, Rep, Service Category)", expanded=True):
        c1, c2, c3, c4 = st.columns(4)
        zones = sorted(df["zone"].unique().tolist())
        months = sorted(df["order_month"].unique().tolist())
        reps = sorted(df["rep_referral"].unique().tolist())
        cats = sorted(df["service_category"].unique().tolist())

        sel_zones = c1.multiselect("Campus Zone", zones, default=zones)
        sel_months = c2.multiselect("Order Month", months, default=months)
        sel_reps = c3.multiselect("Rep / Channel", reps, default=reps)
        sel_cats = c4.multiselect("Service Category", cats, default=cats)

    flt = df[
        df["zone"].isin(sel_zones)
        & df["order_month"].isin(sel_months)
        & df["rep_referral"].isin(sel_reps)
        & df["service_category"].isin(sel_cats)
    ].copy()

    if flt.empty:
        st.warning("No orders match the current filter combination. Select at least one option per filter.")
        return

    realized = flt[flt["is_realized"]].copy()
    returns = flt[flt["is_return"]].copy()
    leaks = flt[flt["is_funnel_leak"]].copy()
    cust = classify_customers(realized)

    rev_tot = float(realized["revenue_kes"].sum())
    profit_tot = float(realized["gross_margin_kes"].sum())
    margin_pct = (profit_tot / rev_tot * 100.0) if rev_tot > 0 else 0.0
    leak_tot = float(leaks["revenue_kes"].sum())
    lapsed_rev = float(cust.loc[cust["risk_segment"] == "Lapsed", "aug_rev"].sum()) if not cust.empty else 0.0
    decl_drop = float((cust.loc[cust["risk_segment"] == "Declining", "aug_rev"] - cust.loc[cust["risk_segment"] == "Declining", "sep_rev"]).sum()) if not cust.empty else 0.0
    risk_tot = lapsed_rev + decl_drop
    at_risk_cnt = int(cust["risk_segment"].isin(["Lapsed", "Declining"]).sum()) if not cust.empty else 0

    st.markdown(
        f"""
        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-label">Realized Revenue</div>
                <div class="kpi-val">KES {rev_tot:,.0f}</div>
                <div class="kpi-sub">{len(realized)} paid/delivered | Returns: KES {returns['revenue_kes'].sum():,.0f}</div>
            </div>
            <div class="kpi-card profit">
                <div class="kpi-label">Direct Gross Profit</div>
                <div class="kpi-val">KES {profit_tot:,.0f}</div>
                <div class="kpi-sub">{margin_pct:.1f}% margin after materials &amp; power</div>
            </div>
            <div class="kpi-card risk">
                <div class="kpi-label">Churn Risk (Aug-Sep)</div>
                <div class="kpi-val">KES {risk_tot:,.0f}</div>
                <div class="kpi-sub">{at_risk_cnt} Lapsed/Declining accounts</div>
            </div>
            <div class="kpi-card warn">
                <div class="kpi-label">Quoted Funnel Leak</div>
                <div class="kpi-val">KES {leak_tot:,.0f}</div>
                <div class="kpi-sub">{len(leaks)} uncollected quoted/cancelled jobs</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab1, tab2, tab3 = st.tabs([
        "1. Churn & Concentration",
        "2. Service Margin Mix",
        "3. Funnel Leaks & Follow-Up List",
    ])

    with tab1:
        col_a, col_b = st.columns(2)
        monthly = realized.groupby("order_month", as_index=False)["revenue_kes"].sum()
        fig_m = px.bar(
            monthly,
            x="order_month",
            y="revenue_kes",
            text_auto=",.0f",
            title="Monthly Realized Revenue (Filtered)",
            color_discrete_sequence=["#0EA5E9"],
        )
        fig_m.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", xaxis_title="", yaxis_title="Revenue (KES)")
        fig_m.update_traces(hovertemplate="%{x}: KES %{y:,.0f}<extra></extra>")
        col_a.plotly_chart(fig_m, width="stretch")

        if not cust.empty:
            seg_agg = cust.groupby("risk_segment", as_index=False)[["aug_rev", "sep_rev"]].sum()
            fig_c = go.Figure()
            fig_c.add_trace(go.Bar(name="Aug 2026", x=seg_agg["risk_segment"], y=seg_agg["aug_rev"], marker_color="#94A3B8"))
            fig_c.add_trace(go.Bar(name="Sep 2026", x=seg_agg["risk_segment"], y=seg_agg["sep_rev"], marker_color="#EF4444"))
            fig_c.update_layout(
                barmode="group",
                title="Cohort Trajectory (Aug vs Sep Spend)",
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                yaxis_title="Spend (KES)",
            )
            col_b.plotly_chart(fig_c, width="stretch")

        st.info("Seasonality Note: Based on August and September 2026 only. Confirm full academic-year seasonality by auditing prior-year term dates.")

    with tab2:
        if not realized.empty:
            svc = (
                realized.groupby("service_line", as_index=False)
                .agg(orders=("order_id", "count"), revenue_kes=("revenue_kes", "sum"), gross_margin_kes=("gross_margin_kes", "sum"))
                .sort_values("gross_margin_kes", ascending=True)
            )
            svc["margin_pct"] = (svc["gross_margin_kes"] / svc["revenue_kes"] * 100.0).round(1)
            fig_s = px.bar(
                svc,
                x="gross_margin_kes",
                y="service_line",
                orientation="h",
                color="margin_pct",
                color_continuous_scale="Tealgrn",
                title="Direct Gross Profit by Service Line (KES & Margin %)",
                text=svc.apply(lambda r: f"KES {r['gross_margin_kes']:,.0f} ({r['margin_pct']:.0f}%)", axis=1),
            )
            fig_s.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", xaxis_title="Gross Profit (KES)", yaxis_title="")
            st.plotly_chart(fig_s, width="stretch")

            st.dataframe(
                svc.sort_values("gross_margin_kes", ascending=False),
                width="stretch",
                hide_index=True,
                column_config={
                    "service_line": "Service Line",
                    "orders": st.column_config.NumberColumn("Orders", format="%d"),
                    "revenue_kes": st.column_config.NumberColumn("Revenue (KES)", format="KES %,.0f"),
                    "gross_margin_kes": st.column_config.NumberColumn("Gross Profit (KES)", format="KES %,.0f"),
                    "margin_pct": st.column_config.NumberColumn("Margin %", format="%.1f%%"),
                },
            )

    with tab3:
        c_left, c_right = st.columns(2)
        non_ret = flt[~flt["is_return"]]
        zone_leak = (
            non_ret.groupby("zone", as_index=False)
            .agg(leak_kes=("revenue_kes", lambda s: s[non_ret.loc[s.index, "is_funnel_leak"]].sum()), leak_orders=("is_funnel_leak", "sum"))
            .sort_values("leak_kes", ascending=False)
        )
        fig_z = px.bar(zone_leak, x="zone", y="leak_kes", text_auto=",.0f", title="Uncollected Quote/Cancel Value by Zone", color_discrete_sequence=["#F59E0B"])
        fig_z.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", xaxis_title="", yaxis_title="Uncollected KES")
        c_left.plotly_chart(fig_z, width="stretch")

        rep_conv = (
            non_ret.groupby("rep_referral", as_index=False)
            .agg(realized_orders=("is_realized", "sum"), total_orders=("order_id", "count"), realized_kes=("revenue_kes", lambda s: s[non_ret.loc[s.index, "is_realized"]].sum()))
        )
        rep_conv["conv_pct"] = (rep_conv["realized_orders"] / rep_conv["total_orders"] * 100.0).round(1)
        fig_r = px.bar(rep_conv, x="rep_referral", y="conv_pct", text="conv_pct", title="Quote-to-Paid Conversion Rate (%) by Rep", color_discrete_sequence=["#10B981"])
        fig_r.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", xaxis_title="", yaxis_title="Conversion %", yaxis_range=[0, 108])
        c_right.plotly_chart(fig_r, width="stretch")

        st.subheader("Prioritized At-Risk Win-Back List (Lapsed & Declining)")
        at_risk = cust[cust["risk_segment"].isin(["Lapsed", "Declining"])].sort_values("aug_rev", ascending=False)
        st.dataframe(
            at_risk[["customer_phone", "customer_name", "zone", "rep_referral", "risk_segment", "aug_orders", "aug_rev", "sep_rev", "last_order_date"]],
            width="stretch",
            hide_index=True,
            column_config={
                "customer_phone": "Masked Phone",
                "customer_name": "Customer",
                "zone": "Zone",
                "rep_referral": "Rep",
                "risk_segment": "Risk Segment",
                "aug_orders": "Aug Orders",
                "aug_rev": st.column_config.NumberColumn("Aug Spend", format="KES %,.0f"),
                "sep_rev": st.column_config.NumberColumn("Sep Spend", format="KES %,.0f"),
                "last_order_date": "Last Order",
            },
        )
        st.download_button(
            "Download At-Risk Call List (CSV)",
            data=at_risk.to_csv(index=False).encode("utf-8"),
            file_name="inkos_at_risk_customers.csv",
            mime="text/csv",
        )


if __name__ == "__main__":
    main()
