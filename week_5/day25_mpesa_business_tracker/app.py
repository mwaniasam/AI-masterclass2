"""M-Pesa Business Tracker - Dark Fintech Executive Dashboard.

Modular Streamlit application with five analytical workspaces:
1. Executive Overview
2. Sales & Peak-Hours Intelligence
3. M-Pesa Fee Leakage & Expense Control
4. Customer & Supplier CRM
5. Anomaly Radar, Ledger & Reconciliation Export
"""

import html
from pathlib import Path
import sys
import pandas as pd
import streamlit as st

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from analytics import (
    analyze_fee_optimization,
    build_customer_crm,
    build_health_insight,
    build_supplier_crm,
    chart_cash_flow_velocity,
    chart_channel_donut,
    chart_expense_categories,
    chart_fee_breakdown,
    chart_peak_hours_heatmap,
    chart_ticket_distribution,
    compute_kpis_with_deltas,
    detect_anomalies,
    export_excel_workbook,
)
from data_engine import (
    DEFAULT_CATEGORY_RULES,
    generate_demo_mpesa_data,
    parse_uploaded_statement,
)
from styles import FINTECH_CSS, health_banner_html, kpi_card_html, panel_header


def _delta_badge(delta_tuple: tuple[str, bool | None], suffix: str, positive_is_good: bool = True) -> tuple[str, str]:
    """Convert a (pct_str, is_up) tuple into display text and CSS badge class."""
    pct_str, is_up = delta_tuple
    if is_up is None:
        return (pct_str, "delta-muted")
    good = is_up if positive_is_good else (not is_up)
    css_cls = "delta-pos" if good else "delta-neg"
    return (f"{pct_str} {suffix}", css_cls)


def main() -> None:
    """Render the M-Pesa Business Tracker application."""
    st.set_page_config(
        page_title="M-Pesa Business Tracker",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(FINTECH_CSS, unsafe_allow_html=True)

    # Sidebar: strictly global controls
    with st.sidebar:
        st.header("Data & Controls")
        demo_mode = st.toggle("Demo Mode (90-Day Kenyan SME)", value=True)
        uploaded = st.file_uploader(
            "Upload M-Pesa Statement",
            type=["csv", "xlsx", "xls"],
            help="Supports Safaricom M-Pesa CSV or Excel exports (Receipt No., Completion Time, Details, Paid In, Withdrawn, Balance).",
        )
        if uploaded is not None and demo_mode:
            st.caption("File uploaded — turn off Demo Mode to analyze your statement.")

        demo_df = generate_demo_mpesa_data()
        st.download_button(
            label="Download Sample CSV",
            data=demo_df.to_csv(index=False).encode("utf-8"),
            file_name="mpesa_sample_90d.csv",
            mime="text/csv",
            width="stretch",
        )

    # Load active dataset
    try:
        if not demo_mode and uploaded is not None:
            raw_df = parse_uploaded_statement(uploaded.getvalue(), uploaded.name)
            source_label = f"Uploaded: {uploaded.name}"
        elif not demo_mode and uploaded is None:
            st.info("Upload an M-Pesa CSV/Excel statement in the sidebar, or enable Demo Mode.")
            st.stop()
        else:
            raw_df = demo_df.copy()
            source_label = "Savannah Fresh Mart · Till 847291 (Demo)"
    except Exception as exc:
        st.error(f"Could not parse uploaded M-Pesa statement: {exc}")
        st.stop()

    completed_df = raw_df[raw_df["Transaction Status"].str.lower() == "completed"].copy()
    failed_df = raw_df[raw_df["Transaction Status"].str.lower() != "completed"].copy()

    if completed_df.empty:
        st.warning("No completed transactions found in the active statement.")
        st.stop()

    min_date = completed_df["Date"].min()
    max_date = completed_df["Date"].max()

    with st.sidebar:
        st.divider()
        st.subheader("Filters")
        date_range = st.date_input(
            "Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
        )
        if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
            start_date, end_date = date_range[0], date_range[1]
        else:
            start_date = end_date = date_range if not isinstance(date_range, (tuple, list)) else date_range[0]

        all_types = sorted(completed_df["Transaction Type"].unique().tolist())
        selected_types = st.multiselect(
            "Transaction Type",
            options=all_types,
            default=all_types,
        )

        all_categories = sorted(completed_df["Category"].unique().tolist())
        selected_categories = st.multiselect(
            "Category",
            options=all_categories,
            default=all_categories,
        )

    if start_date > end_date:
        st.error("Start date must be on or before end date.")
        st.stop()

    filtered = completed_df[
        (completed_df["Date"] >= start_date)
        & (completed_df["Date"] <= end_date)
        & (completed_df["Transaction Type"].isin(selected_types))
        & (completed_df["Category"].isin(selected_categories))
    ].copy()

    # Top Workspace Header
    st.markdown(
        f"""
        <div class="topbar">
          <div>
            <h1 class="topbar-title">M-Pesa Business Tracker</h1>
            <p class="topbar-sub">
              <span class="live-dot"></span>{html.escape(source_label)} &nbsp;&middot;&nbsp;
              {start_date.strftime("%d %b %Y")} – {end_date.strftime("%d %b %Y")}
            </p>
          </div>
          <div class="topbar-meta-pill">
            <strong>{len(filtered)}</strong> active tx &nbsp;&middot;&nbsp;
            <strong>{len(failed_df)}</strong> failed excluded
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if filtered.empty:
        st.warning("No completed transactions match the current sidebar filters. Broaden your date range, channel, or category selection.")
        st.stop()

    kpis = compute_kpis_with_deltas(completed_df, filtered, start_date, end_date)
    anomalies_df = detect_anomalies(filtered)

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Executive Overview",
        "Sales & Peak-Hours",
        "Fee Leakage & Expenses",
        "Customer & Supplier CRM",
        "Anomaly Radar & Export",
    ])

    # =========================================================================
    # TAB 1: EXECUTIVE OVERVIEW
    # =========================================================================
    with tab1:
        net_txt, net_cls = _delta_badge(kpis["net_delta"], kpis["delta_suffix"], positive_is_good=True)
        in_txt, in_cls = _delta_badge(kpis["in_delta"], kpis["delta_suffix"], positive_is_good=True)
        out_txt, out_cls = _delta_badge(kpis["out_delta"], kpis["delta_suffix"], positive_is_good=False)
        fee_txt, fee_cls = _delta_badge(kpis["fee_delta"], kpis["delta_suffix"], positive_is_good=False)

        net_prefix = "+" if kpis["net_cash"] >= 0 else ""
        c1, c2, c3, c4 = st.columns(4)
        c1.markdown(
            kpi_card_html("Net Cash Flow", f"{net_prefix}KES {kpis['net_cash']:,.0f}", net_txt, net_cls),
            unsafe_allow_html=True,
        )
        c2.markdown(
            kpi_card_html("Gross Inflows", f"KES {kpis['gross_in']:,.0f}", in_txt, in_cls),
            unsafe_allow_html=True,
        )
        c3.markdown(
            kpi_card_html("Total Outflows", f"KES {kpis['total_out']:,.0f}", out_txt, out_cls),
            unsafe_allow_html=True,
        )
        c4.markdown(
            kpi_card_html("M-Pesa Fees Paid", f"KES {kpis['total_fees']:,.0f}", fee_txt, fee_cls),
            unsafe_allow_html=True,
        )

        st.markdown(
            health_banner_html("Cash Health", build_health_insight(filtered, kpis)),
            unsafe_allow_html=True,
        )

        with st.container(border=True):
            h_col, cad_col = st.columns([3.0, 1.0])
            with h_col:
                st.markdown(
                    panel_header(
                        "Cash Flow Velocity & Cumulative Net Balance",
                        "Inflows vs. outflows overlaid with cumulative net cash trajectory",
                    ),
                    unsafe_allow_html=True,
                )
            with cad_col:
                cadence = st.segmented_control(
                    "Cadence",
                    options=["Weekly", "Daily"],
                    default="Weekly",
                    label_visibility="collapsed",
                ) or "Weekly"
            st.plotly_chart(chart_cash_flow_velocity(filtered, cadence=cadence), width="stretch")

    # =========================================================================
    # TAB 2: SALES & PEAK-HOURS INTELLIGENCE
    # =========================================================================
    with tab2:
        inflows = filtered[filtered["Paid In"] > 0]
        if inflows.empty:
            st.info("No inflow receipts in the current filter selection.")
        else:
            aov = float(inflows["Paid In"].mean())
            median_ticket = float(inflows["Paid In"].median())
            peak_day = inflows.groupby("Weekday")["Paid In"].sum().idxmax()
            peak_hour = int(inflows.groupby("Hour")["Paid In"].sum().idxmax())

            s1, s2, s3 = st.columns(3)
            s1.markdown(
                kpi_card_html("Average Order Value (AOV)", f"KES {aov:,.0f}", f"Median KES {median_ticket:,.0f}", "delta-sky"),
                unsafe_allow_html=True,
            )
            s2.markdown(
                kpi_card_html("Total Inflow Receipts", f"{len(inflows):,}", f"Peak day: {peak_day}", "delta-pos"),
                unsafe_allow_html=True,
            )
            s3.markdown(
                kpi_card_html("Peak Revenue Hour", f"{peak_hour:02d}:00 – {peak_hour+1:02d}:00", "Highest Till/Paybill volume", "delta-sky"),
                unsafe_allow_html=True,
            )

            st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

            with st.container(border=True):
                st.markdown(
                    panel_header(
                        "Day-of-Week x Hour-of-Day Revenue Heatmap",
                        "Spot peak customer payment windows to align shop staffing and stock replenishment",
                    ),
                    unsafe_allow_html=True,
                )
                st.plotly_chart(chart_peak_hours_heatmap(filtered), width="stretch")

            col_t, col_d = st.columns([1.25, 1.0])
            with col_t:
                with st.container(border=True):
                    st.markdown(
                        panel_header(
                            "Ticket Size Distribution",
                            "Transaction count and revenue across order value brackets",
                        ),
                        unsafe_allow_html=True,
                    )
                    st.plotly_chart(chart_ticket_distribution(filtered), width="stretch")

            with col_d:
                with st.container(border=True):
                    st.markdown(
                        panel_header(
                            "Payment Channel Split",
                            "Buy Goods (Till), Paybill, Pochi la Biashara, and Direct Send Money inflows",
                        ),
                        unsafe_allow_html=True,
                    )
                    st.plotly_chart(chart_channel_donut(filtered), width="stretch")

    # =========================================================================
    # TAB 3: M-PESA FEE LEAKAGE & EXPENSE CONTROL
    # =========================================================================
    with tab3:
        fee_pct_rev = (kpis["total_fees"] / kpis["gross_in"] * 100.0) if kpis["gross_in"] > 0 else 0.0
        opt = analyze_fee_optimization(filtered)

        f1, f2, f3 = st.columns(3)
        f1.markdown(
            kpi_card_html("Total Safaricom Fees", f"KES {kpis['total_fees']:,.0f}", f"{fee_pct_rev:.2f}% of gross revenue", "delta-amber"),
            unsafe_allow_html=True,
        )
        f2.markdown(
            kpi_card_html(
                "Small Withdrawals (<= KES 2.5k)",
                f"{opt['small_wd_count']} withdrawals",
                f"KES {opt['small_wd_fees']:,.0f} in fees on KES {opt['small_wd_total']:,.0f}",
                "delta-neg" if opt["small_wd_count"] > 5 else "delta-muted",
            ),
            unsafe_allow_html=True,
        )
        f3.markdown(
            kpi_card_html(
                "Est. Batching Savings",
                f"KES {opt['potential_savings']:,.0f}",
                "By batching petty cash into weekly sweeps",
                "delta-pos",
            ),
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

        fc_left, fc_right = st.columns(2)
        with fc_left:
            with st.container(border=True):
                st.markdown(
                    panel_header(
                        "Fee Breakdown by Transaction Type",
                        "Where Safaricom tariff charges accumulate across outgoing channels",
                    ),
                    unsafe_allow_html=True,
                )
                fee_fig = chart_fee_breakdown(filtered)
                if fee_fig.data:
                    st.plotly_chart(fee_fig, width="stretch")
                else:
                    st.info("No M-Pesa fee charges recorded in the current selection.")

        with fc_right:
            with st.container(border=True):
                st.markdown(
                    panel_header(
                        "Expense Breakdown by Category",
                        "Auto-categorized outgoing cash across suppliers, utilities, rent, wages, and drawings",
                    ),
                    unsafe_allow_html=True,
                )
                exp_fig = chart_expense_categories(filtered)
                if exp_fig.data:
                    st.plotly_chart(exp_fig, width="stretch")
                else:
                    st.info("No outgoing expenses in the current selection.")

        with st.container(border=True):
            st.markdown(
                panel_header(
                    "Fee Optimization & Keyword Rulebook",
                    "Actionable fee leakage flags plus active keyword rules used for auto-categorization",
                ),
                unsafe_allow_html=True,
            )
            if opt["small_wd_count"] > 0:
                st.markdown(
                    f"""
                    <div class="flag-card">
                      <div class="flag-title">Batch Small Agent Withdrawals ({opt['small_wd_count']} transactions flagged)</div>
                      <p class="flag-desc">
                        You executed {opt['small_wd_count']} withdrawals of KES 2,500 or less, paying KES {opt['small_wd_fees']:,.0f} in fees.
                        Consolidating into weekly lump-sum withdrawals could save an estimated KES {opt['potential_savings']:,.0f} over this period.
                      </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            rules_df = pd.DataFrame([
                {"Category": cat, "Matching Keywords": ", ".join(kws)}
                for cat, kws in DEFAULT_CATEGORY_RULES.items()
            ])
            st.dataframe(rules_df, width="stretch", hide_index=True)

    # =========================================================================
    # TAB 4: CUSTOMER & SUPPLIER CRM
    # =========================================================================
    with tab4:
        cust_crm, cust_stats = build_customer_crm(filtered)
        sup_crm = build_supplier_crm(filtered)

        r1, r2, r3 = st.columns(3)
        r1.markdown(
            kpi_card_html(
                "Repeat Customer Revenue",
                f"KES {cust_stats['repeat_rev']:,.0f}",
                f"{cust_stats['repeat_pct']:.1f}% of total inflows",
                "delta-pos",
            ),
            unsafe_allow_html=True,
        )
        r2.markdown(
            kpi_card_html(
                "One-Time Customer Revenue",
                f"KES {cust_stats['onetime_rev']:,.0f}",
                f"{100.0 - cust_stats['repeat_pct']:.1f}% of total inflows",
                "delta-muted",
            ),
            unsafe_allow_html=True,
        )
        r3.markdown(
            kpi_card_html(
                "Active Repeat Buyers",
                f"{cust_stats['repeat_count']:,}",
                f"Out of {cust_stats.get('total_customers', 0):,} unique payers",
                "delta-sky",
            ),
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(
                panel_header(
                    "Top Repeat Customers Leaderboard",
                    "Highest-value returning customers ranked by total KES spent",
                ),
                unsafe_allow_html=True,
            )
            if cust_crm.empty:
                st.info("No repeat customers found in the current selection.")
            else:
                disp_cust = cust_crm.copy()
                disp_cust["Last_Seen"] = disp_cust["Last_Seen"].dt.strftime("%Y-%m-%d")
                st.dataframe(
                    disp_cust,
                    width="stretch",
                    hide_index=True,
                    column_config={
                        "Counterparty": st.column_config.TextColumn("Customer", width="medium"),
                        "Total_Spent": st.column_config.NumberColumn("Total Spent", format="KES %,.0f"),
                        "Visits": st.column_config.NumberColumn("Visits", format="%d"),
                        "Avg_Spend": st.column_config.NumberColumn("Avg Spend", format="KES %,.0f"),
                        "Last_Seen": "Last Seen",
                        "Share_Pct": st.column_config.ProgressColumn("Rev Share", min_value=0, max_value=100, format="%.1f%%"),
                    },
                )

        with st.container(border=True):
            st.markdown(
                panel_header(
                    "Top Suppliers & Outgoing Payees",
                    "Where outgoing business cash flows most frequently",
                ),
                unsafe_allow_html=True,
            )
            if sup_crm.empty:
                st.info("No outgoing supplier payouts in the current selection.")
            else:
                disp_sup = sup_crm.head(15).copy()
                disp_sup["Last_Paid"] = disp_sup["Last_Paid"].dt.strftime("%Y-%m-%d")
                st.dataframe(
                    disp_sup,
                    width="stretch",
                    hide_index=True,
                    column_config={
                        "Counterparty": st.column_config.TextColumn("Payee / Supplier", width="medium"),
                        "Total_Paid": st.column_config.NumberColumn("Total Paid", format="KES %,.0f"),
                        "Payout_Count": st.column_config.NumberColumn("Payouts", format="%d"),
                        "Avg_Payout": st.column_config.NumberColumn("Avg Payout", format="KES %,.0f"),
                        "Fees_Paid": st.column_config.NumberColumn("Fees", format="KES %,.0f"),
                        "Last_Paid": "Last Paid",
                        "Share_Pct": st.column_config.ProgressColumn("Outflow Share", min_value=0, max_value=100, format="%.1f%%"),
                    },
                )

    # =========================================================================
    # TAB 5: ANOMALY RADAR, LEDGER & RECONCILIATION EXPORT
    # =========================================================================
    with tab5:
        with st.container(border=True):
            st.markdown(
                panel_header(
                    f"Anomaly & Leakage Radar ({len(anomalies_df)} flags detected)",
                    "Flags duplicate payouts within 10 minutes, outflows above 2.5 SD, and after-hours cash withdrawals",
                ),
                unsafe_allow_html=True,
            )
            if anomalies_df.empty:
                st.success("Zero suspicious payouts or anomalies detected in the selected window.")
            else:
                st.dataframe(
                    anomalies_df,
                    width="stretch",
                    hide_index=True,
                    column_config={
                        "Amount (KES)": st.column_config.NumberColumn("Amount", format="KES %,.0f"),
                        "Reason": st.column_config.TextColumn("Reason", width="large"),
                    },
                )

        with st.container(border=True):
            st.markdown(
                panel_header(
                    "Interactive Transaction Ledger",
                    "Search receipts, counterparties, or details and export accountant-ready statements",
                ),
                unsafe_allow_html=True,
            )
            s_col, f_col = st.columns([2.5, 1.0])
            with s_col:
                search_q = st.text_input(
                    "Search ledger",
                    placeholder="Filter by receipt code (e.g. SJK...), supplier, customer, or keyword...",
                    label_visibility="collapsed",
                )
            with f_col:
                show_failed = st.toggle("Include Failed Attempts", value=False)

            ledger_src = (
                raw_df[
                    (raw_df["Date"] >= start_date)
                    & (raw_df["Date"] <= end_date)
                    & (raw_df["Transaction Type"].isin(selected_types))
                    & (raw_df["Category"].isin(selected_categories))
                ].copy()
                if show_failed
                else filtered.copy()
            )

            if search_q.strip():
                q_mask = (
                    ledger_src["Receipt No."].astype(str).str.contains(search_q, case=False, na=False)
                    | ledger_src["Counterparty"].astype(str).str.contains(search_q, case=False, na=False)
                    | ledger_src["Details"].astype(str).str.contains(search_q, case=False, na=False)
                    | ledger_src["Category"].astype(str).str.contains(search_q, case=False, na=False)
                )
                ledger_src = ledger_src[q_mask].copy()

            ledger_disp = ledger_src.sort_values("Completion Time", ascending=False)[
                [
                    "Receipt No.",
                    "Completion Time",
                    "Transaction Type",
                    "Category",
                    "Counterparty",
                    "Transaction Status",
                    "Paid In",
                    "Withdrawn",
                    "Fee",
                    "Balance",
                ]
            ].copy()
            ledger_disp["Completion Time"] = ledger_disp["Completion Time"].dt.strftime("%Y-%m-%d %H:%M")

            st.dataframe(
                ledger_disp,
                width="stretch",
                hide_index=True,
                column_config={
                    "Transaction Status": "Status",
                    "Paid In": st.column_config.NumberColumn("Paid In", format="KES %,.2f"),
                    "Withdrawn": st.column_config.NumberColumn("Withdrawn", format="KES %,.2f"),
                    "Fee": st.column_config.NumberColumn("Fee", format="KES %,.2f"),
                    "Balance": st.column_config.NumberColumn("Balance", format="KES %,.2f"),
                },
            )

            dl1, dl2, _ = st.columns([1.2, 1.4, 2.0])
            with dl1:
                st.download_button(
                    label="Export Cleaned CSV",
                    data=ledger_disp.to_csv(index=False).encode("utf-8"),
                    file_name=f"mpesa_cleaned_{start_date}_{end_date}.csv",
                    mime="text/csv",
                    type="primary",
                    width="stretch",
                )
            with dl2:
                xlsx_bytes = export_excel_workbook(filtered, anomalies_df, kpis)
                st.download_button(
                    label="Export Accountant Excel (.xlsx)",
                    data=xlsx_bytes,
                    file_name=f"mpesa_bookkeeping_pack_{start_date}_{end_date}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    width="stretch",
                )


if __name__ == "__main__":
    main()
