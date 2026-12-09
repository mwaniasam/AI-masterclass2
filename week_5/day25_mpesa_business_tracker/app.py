"""M-Pesa Business Tracker - Executive Treasury & Cash Flow Workbench.

Modular Streamlit SaaS application with left-rail workspace navigation,
compact horizontal filter popovers, inline SVG sparklines, and five views:
1. Executive Overview
2. Sales & Peak Hours
3. Fee Leakage & Expenses
4. Customers & Payees
5. Audit & Reconciliation
"""

from datetime import timedelta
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
    build_action_queue,
    build_channel_mix,
    build_customer_crm,
    build_health_insight,
    build_recent_activity,
    build_supplier_crm,
    chart_cash_flow_velocity,
    chart_expense_categories,
    chart_fee_breakdown,
    chart_peak_hours_heatmap,
    chart_ticket_distribution,
    compute_kpis_with_deltas,
    compute_sparklines,
    compute_treasury_metrics,
    detect_anomalies,
    export_excel_workbook,
)
from data_engine import (
    DEFAULT_CATEGORY_RULES,
    generate_demo_mpesa_data,
    parse_uploaded_statement,
)
from styles import (
    FINTECH_CSS,
    PALETTE,
    action_queue_html,
    channel_mix_html,
    health_banner_html,
    kpi_card_html,
    merchant_brand_html,
    panel_header,
    recent_activity_html,
    svg_sparkline,
    treasury_card_html,
)

NAV_PAGES = [
    "Executive Overview",
    "Sales & Peak Hours",
    "Fee Leakage & Expenses",
    "Customers & Payees",
    "Audit & Reconciliation",
]


def _delta_badge(delta_tuple: tuple[str, bool | None], suffix: str, positive_is_good: bool = True) -> tuple[str, str]:
    """Convert a (pct_str, is_up) tuple into display text and CSS badge class."""
    pct_str, is_up = delta_tuple
    if is_up is None:
        return (pct_str, "delta-muted")
    good = is_up if positive_is_good else (not is_up)
    css_cls = "delta-pos" if good else "delta-neg"
    return (f"{pct_str} {suffix}", css_cls)


def main() -> None:
    """Render the M-Pesa Business Tracker SaaS workspace."""
    st.set_page_config(
        page_title="M-Pesa Business Tracker",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(FINTECH_CSS, unsafe_allow_html=True)

    demo_df = generate_demo_mpesa_data()

    # =========================================================================
    # LEFT NAVIGATION RAIL (Brand, Workspace Pages, Statement Source)
    # =========================================================================
    with st.sidebar:
        st.markdown(
            merchant_brand_html("Savannah Fresh Mart", "Till 847291 · Active", "SF"),
            unsafe_allow_html=True,
        )
        st.markdown('<div class="nav-section-label">Workspace</div>', unsafe_allow_html=True)
        active_page = st.radio(
            "Workspace Navigation",
            NAV_PAGES,
            label_visibility="collapsed",
        )

        st.markdown('<div class="nav-section-label">Statement Source</div>', unsafe_allow_html=True)
        demo_mode = st.toggle("Demo Mode (90-Day SME)", value=True)
        with st.expander("Upload Statement", expanded=not demo_mode):
            uploaded = st.file_uploader(
                "CSV or Excel Export",
                type=["csv", "xlsx", "xls"],
                help="Supports Safaricom M-Pesa CSV/Excel exports (Receipt No., Completion Time, Details, Paid In, Withdrawn, Balance).",
                label_visibility="collapsed",
            )
            st.download_button(
                label="Download Sample CSV",
                data=demo_df.to_csv(index=False).encode("utf-8"),
                file_name="mpesa_sample_90d.csv",
                mime="text/csv",
                width="stretch",
            )
            if uploaded is not None and demo_mode:
                st.caption("File ready. Turn off Demo Mode above to switch to your statement.")

    # =========================================================================
    # LOAD ACTIVE DATASET
    # =========================================================================
    try:
        if not demo_mode and uploaded is not None:
            raw_df = parse_uploaded_statement(uploaded.getvalue(), uploaded.name)
            source_label = f"Uploaded: {uploaded.name}"
        elif not demo_mode and uploaded is None:
            st.markdown(
                '<div class="page-header"><div><div class="page-breadcrumb">M-Pesa Business Tracker</div>'
                '<h1 class="page-title">Connect Your M-Pesa Statement</h1></div></div>',
                unsafe_allow_html=True,
            )
            st.info("Upload an M-Pesa CSV/Excel statement in the left sidebar, or enable Demo Mode to explore the 90-day Kenyan SME dataset.")
            st.stop()
        else:
            raw_df = demo_df.copy()
            source_label = "Savannah Fresh Mart · Till 847291"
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
    all_types = sorted(completed_df["Transaction Type"].unique().tolist())
    all_categories = sorted(completed_df["Category"].unique().tolist())

    # =========================================================================
    # TOP WORKSPACE HEADER & COMPACT HORIZONTAL FILTER RIBBON
    # =========================================================================
    preset_col, chan_col, cat_col, export_col = st.columns([3.4, 1.35, 1.35, 1.15])

    with preset_col:
        period_choice = st.segmented_control(
            "Period",
            ["All 90d", "Last 30d", "Last 14d", "Custom"],
            default="All 90d",
            label_visibility="collapsed",
        )
        if period_choice == "Last 30d":
            start_date = max(min_date, max_date - timedelta(days=29))
            end_date = max_date
        elif period_choice == "Last 14d":
            start_date = max(min_date, max_date - timedelta(days=13))
            end_date = max_date
        elif period_choice == "Custom":
            picked = st.date_input(
                "Custom Date Range",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                label_visibility="collapsed",
            )
            if isinstance(picked, (tuple, list)) and len(picked) == 2:
                start_date, end_date = picked[0], picked[1]
            else:
                start_date = end_date = picked if not isinstance(picked, (tuple, list)) else picked[0]
        else:
            start_date, end_date = min_date, max_date

    with chan_col:
        sel_types_state = st.session_state.get("filter_types", all_types)
        chan_label = "Channels (All)" if len(sel_types_state) == len(all_types) else f"Channels ({len(sel_types_state)}/{len(all_types)})"
        with st.popover(chan_label, width="stretch"):
            selected_types = st.multiselect(
                "Transaction Type",
                options=all_types,
                default=all_types,
                key="filter_types",
            )

    with cat_col:
        sel_cats_state = st.session_state.get("filter_categories", all_categories)
        cat_label = "Categories (All)" if len(sel_cats_state) == len(all_categories) else f"Categories ({len(sel_cats_state)}/{len(all_categories)})"
        with st.popover(cat_label, width="stretch"):
            selected_categories = st.multiselect(
                "Category",
                options=all_categories,
                default=all_categories,
                key="filter_categories",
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

    # Pre-compute shared analytics across views
    kpis = compute_kpis_with_deltas(completed_df, filtered, start_date, end_date) if not filtered.empty else None
    anomalies_df = detect_anomalies(filtered) if not filtered.empty else pd.DataFrame()
    opt = analyze_fee_optimization(filtered) if not filtered.empty else {"small_wd_count": 0, "small_wd_total": 0.0, "small_wd_fees": 0.0, "potential_savings": 0.0}

    with export_col:
        if kpis is not None:
            xlsx_bytes = export_excel_workbook(filtered, anomalies_df, kpis)
            st.download_button(
                label="Export Excel",
                data=xlsx_bytes,
                file_name=f"mpesa_reconciliation_{start_date}_{end_date}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                width="stretch",
            )

    # Render Clean Page Title Header
    st.markdown(
        f"""
        <div class="page-header">
          <div>
            <div class="page-breadcrumb">M-Pesa Business Tracker &nbsp;/&nbsp; {html.escape(active_page)}</div>
            <h1 class="page-title">{html.escape(active_page)}</h1>
          </div>
          <div class="header-right-pills">
            <span class="header-pill">{html.escape(source_label)}</span>
            <span class="header-pill">{start_date.strftime("%d %b %Y")} – {end_date.strftime("%d %b %Y")}</span>
            <span class="header-pill"><strong>{len(filtered)}</strong> completed &middot; <strong>{len(failed_df)}</strong> failed</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if filtered.empty or kpis is None:
        st.warning("No completed transactions match the current filter selection. Broaden your Period, Channels, or Categories.")
        st.stop()

    # =========================================================================
    # VIEW 1: EXECUTIVE OVERVIEW
    # =========================================================================
    if active_page == "Executive Overview":
        sparks = compute_sparklines(filtered)
        treasury = compute_treasury_metrics(filtered, kpis, start_date, end_date)
        actions = build_action_queue(filtered, anomalies_df, opt, len(failed_df))
        feed = build_recent_activity(filtered, limit=7)

        net_txt, net_cls = _delta_badge(kpis["net_delta"], kpis["delta_suffix"], positive_is_good=True)
        in_txt, in_cls = _delta_badge(kpis["in_delta"], kpis["delta_suffix"], positive_is_good=True)
        out_txt, out_cls = _delta_badge(kpis["out_delta"], kpis["delta_suffix"], positive_is_good=False)
        fee_txt, fee_cls = _delta_badge(kpis["fee_delta"], kpis["delta_suffix"], positive_is_good=False)

        net_prefix = "+" if kpis["net_cash"] >= 0 else ""
        c1, c2, c3, c4 = st.columns(4)
        c1.markdown(
            kpi_card_html(
                "Net Cash Flow",
                f"{net_prefix}KES {kpis['net_cash']:,.0f}",
                net_txt,
                net_cls,
                svg_sparkline(sparks["net"], PALETTE["emerald"]),
            ),
            unsafe_allow_html=True,
        )
        c2.markdown(
            kpi_card_html(
                "Gross Inflows",
                f"KES {kpis['gross_in']:,.0f}",
                in_txt,
                in_cls,
                svg_sparkline(sparks["in"], PALETTE["slate_ink"]),
            ),
            unsafe_allow_html=True,
        )
        c3.markdown(
            kpi_card_html(
                "Operating Outflows",
                f"KES {kpis['total_out']:,.0f}",
                out_txt,
                out_cls,
                svg_sparkline(sparks["out"], PALETTE["muted"]),
            ),
            unsafe_allow_html=True,
        )
        c4.markdown(
            kpi_card_html(
                "Safaricom Fees",
                f"KES {kpis['total_fees']:,.0f}",
                fee_txt,
                fee_cls,
                svg_sparkline(sparks["fees"], PALETTE["amber"]),
            ),
            unsafe_allow_html=True,
        )

        st.markdown(health_banner_html(build_health_insight(filtered, kpis)), unsafe_allow_html=True)

        # Primary Row: Cash Flow Trajectory (left) + Treasury Snapshot (right)
        left_main, right_side = st.columns([2.05, 1.0])
        with left_main:
            with st.container(border=True):
                h_col, ctrl1, ctrl2 = st.columns([1.85, 1.3, 0.95])
                with h_col:
                    st.markdown(
                        panel_header("Cash Flow Trajectory", "Cumulative liquidity or period inflow vs. outflow pace"),
                        unsafe_allow_html=True,
                    )
                with ctrl1:
                    chart_mode = st.segmented_control(
                        "View",
                        ["Net Curve", "Cash In / Out"],
                        default="Net Curve",
                        label_visibility="collapsed",
                    ) or "Net Curve"
                with ctrl2:
                    cadence = st.segmented_control(
                        "Cadence",
                        ["Weekly", "Daily"],
                        default="Weekly",
                        label_visibility="collapsed",
                    ) or "Weekly"
                st.plotly_chart(
                    chart_cash_flow_velocity(filtered, cadence=cadence, view_mode=chart_mode),
                    width="stretch",
                    config={"displayModeBar": False},
                )

        with right_side:
            with st.container(border=True):
                st.markdown(
                    panel_header("Treasury & Working Capital", "Float liquidity, velocity, and throughput capacity"),
                    unsafe_allow_html=True,
                )
                st.markdown(treasury_card_html(treasury), unsafe_allow_html=True)

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

        # Secondary Row: Action Queue + Recent Activity Feed
        act_col, feed_col = st.columns([1.0, 1.05])
        with act_col:
            with st.container(border=True):
                st.markdown(
                    panel_header("Priority Action Queue", "Automated fee leakage, audit flags, and cost drivers"),
                    unsafe_allow_html=True,
                )
                st.markdown(action_queue_html(actions), unsafe_allow_html=True)

        with feed_col:
            with st.container(border=True):
                st.markdown(
                    panel_header("Recent Completed Activity", "Latest settled M-Pesa inflows and supplier payouts"),
                    unsafe_allow_html=True,
                )
                st.markdown(recent_activity_html(feed), unsafe_allow_html=True)

    # =========================================================================
    # VIEW 2: SALES & PEAK HOURS
    # =========================================================================
    elif active_page == "Sales & Peak Hours":
        inflows_only = filtered[filtered["Paid In"] > 0]
        aov = float(inflows_only["Paid In"].mean()) if not inflows_only.empty else 0.0
        median_order = float(inflows_only["Paid In"].median()) if not inflows_only.empty else 0.0
        peak_hr = int(inflows_only.groupby("Hour")["Paid In"].sum().idxmax()) if not inflows_only.empty else 0
        peak_day = str(inflows_only.groupby("Weekday")["Paid In"].sum().idxmax()) if not inflows_only.empty else "-"

        s1, s2, s3 = st.columns(3)
        s1.markdown(
            kpi_card_html("Average Order Value", f"KES {aov:,.0f}", f"Median KES {median_order:,.0f}", "delta-muted"),
            unsafe_allow_html=True,
        )
        s2.markdown(
            kpi_card_html("Customer Receipts", f"{len(inflows_only):,}", f"Peak day: {peak_day}", "delta-pos"),
            unsafe_allow_html=True,
        )
        s3.markdown(
            kpi_card_html("Peak Revenue Window", f"{peak_hr:02d}:00 – {(peak_hr + 1) % 24:02d}:00", "Highest Till/Paybill volume", "delta-muted"),
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(
                panel_header(
                    "Day-of-Week x Hour-of-Day Revenue Matrix",
                    "Identify peak shop hours to align cashier coverage and morning stock deliveries",
                ),
                unsafe_allow_html=True,
            )
            if inflows_only.empty:
                st.info("No incoming customer payments in the active selection.")
            else:
                st.plotly_chart(chart_peak_hours_heatmap(filtered), width="stretch", config={"displayModeBar": False})

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

        col_mix, col_tkt = st.columns([1.0, 1.15])
        with col_mix:
            with st.container(border=True):
                st.markdown(
                    panel_header(
                        "Payment Channel Mix",
                        "Share of revenue across Till, Paybill, Pochi la Biashara, and Direct Send",
                    ),
                    unsafe_allow_html=True,
                )
                mix_items = build_channel_mix(filtered)
                st.markdown(channel_mix_html(mix_items), unsafe_allow_html=True)

        with col_tkt:
            with st.container(border=True):
                st.markdown(
                    panel_header(
                        "Ticket Size Brackets",
                        "Order volume and total KES value across SME basket sizes",
                    ),
                    unsafe_allow_html=True,
                )
                if inflows_only.empty:
                    st.info("No incoming payments to bucket.")
                else:
                    st.plotly_chart(chart_ticket_distribution(filtered), width="stretch", config={"displayModeBar": False})

    # =========================================================================
    # VIEW 3: FEE LEAKAGE & EXPENSES
    # =========================================================================
    elif active_page == "Fee Leakage & Expenses":
        fee_pct = (kpis["total_fees"] / kpis["gross_in"] * 100.0) if kpis["gross_in"] > 0 else 0.0

        f1, f2, f3 = st.columns(3)
        f1.markdown(
            kpi_card_html("Total Safaricom Fees", f"KES {kpis['total_fees']:,.0f}", f"{fee_pct:.2f}% of gross inflows", "delta-muted"),
            unsafe_allow_html=True,
        )
        f2.markdown(
            kpi_card_html(
                "Small Withdrawals (<= 2.5K)",
                f"{opt['small_wd_count']} tx",
                f"KES {opt['small_wd_fees']:,.0f} in avoidable tariffs",
                "delta-neg" if opt["small_wd_count"] > 0 else "delta-pos",
            ),
            unsafe_allow_html=True,
        )
        f3.markdown(
            kpi_card_html(
                "Est. Batching Savings",
                f"KES {opt['potential_savings']:,.0f}",
                "Weekly KES 18k sweep consolidation",
                "delta-pos",
            ),
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

        fc1, fc2 = st.columns([1.1, 1.0])
        with fc1:
            with st.container(border=True):
                st.markdown(
                    panel_header(
                        "Expense Breakdown by Category",
                        "Auto-categorized outgoing cash (primary cost driver highlighted)",
                    ),
                    unsafe_allow_html=True,
                )
                if filtered[filtered["Withdrawn"] > 0].empty:
                    st.info("No outgoing transactions in the current filter selection.")
                else:
                    st.plotly_chart(chart_expense_categories(filtered), width="stretch", config={"displayModeBar": False})

        with fc2:
            with st.container(border=True):
                st.markdown(
                    panel_header(
                        "Safaricom Tariff Leakage by Channel",
                        "Where transaction fees accumulate across outgoing M-Pesa rails",
                    ),
                    unsafe_allow_html=True,
                )
                if filtered[filtered["Fee"] > 0].empty:
                    st.info("No Safaricom transaction fees recorded in the current selection.")
                else:
                    st.plotly_chart(chart_fee_breakdown(filtered), width="stretch", config={"displayModeBar": False})

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(
                panel_header(
                    "Fee Optimization & Auto-Categorization Rules",
                    "Actionable tariff batching recommendation and keyword mapping rules",
                ),
                unsafe_allow_html=True,
            )
            if opt["small_wd_count"] > 0:
                st.markdown(
                    action_queue_html([{
                        "severity": "amber",
                        "title": f"Batch {opt['small_wd_count']} small agent withdrawals into weekly sweeps",
                        "desc": (
                            f"Frequent withdrawals of KES 2,500 or less moved KES {opt['small_wd_total']:,.0f} "
                            f"while incurring KES {opt['small_wd_fees']:,.0f} in fees. Consolidating into ~KES 18,000 sweeps "
                            f"saves roughly KES {opt['potential_savings']:,.0f} per quarter."
                        ),
                        "badge": f"Save KES {opt['potential_savings']:,.0f}",
                    }]),
                    unsafe_allow_html=True,
                )
                st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
            else:
                st.success("Withdrawal batching looks efficient: zero small-ticket agent cashouts detected.")

            rules_df = pd.DataFrame([
                {"Category": cat, "Matched Keywords": ", ".join(kws)}
                for cat, kws in DEFAULT_CATEGORY_RULES.items()
            ])
            st.dataframe(rules_df, width="stretch", hide_index=True)

    # =========================================================================
    # VIEW 4: CUSTOMERS & PAYEES
    # =========================================================================
    elif active_page == "Customers & Payees":
        cust_crm, crm_stats = build_customer_crm(filtered)
        sup_crm = build_supplier_crm(filtered)

        r1, r2, r3 = st.columns(3)
        r1.markdown(
            kpi_card_html(
                "Repeat Customer Revenue",
                f"KES {crm_stats['repeat_rev']:,.0f}",
                f"{crm_stats['repeat_pct']:.1f}% of gross inflows",
                "delta-pos",
            ),
            unsafe_allow_html=True,
        )
        r2.markdown(
            kpi_card_html(
                "One-Time Customer Revenue",
                f"KES {crm_stats['onetime_rev']:,.0f}",
                f"{100 - crm_stats['repeat_pct']:.1f}% of gross inflows",
                "delta-muted",
            ),
            unsafe_allow_html=True,
        )
        r3.markdown(
            kpi_card_html(
                "Active Repeat Buyers",
                f"{crm_stats['repeat_count']}",
                f"Out of {crm_stats['total_customers']} unique payers",
                "delta-pos",
            ),
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(
                panel_header(
                    "Top Repeat Customers Leaderboard",
                    "Highest-value returning buyers ranked by total spend and revenue share",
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
                        "Customer": st.column_config.TextColumn("Customer Name", width="medium"),
                        "Mpesa_ID": st.column_config.TextColumn("M-Pesa ID", width="small"),
                        "Total_Spent": st.column_config.NumberColumn("Total Spent", format="KES %,.0f"),
                        "Visits": st.column_config.NumberColumn("Visits", format="%d"),
                        "Avg_Spend": st.column_config.NumberColumn("Avg Spend", format="KES %,.0f"),
                        "Last_Seen": "Last Seen",
                        "Share_Pct": st.column_config.ProgressColumn("Rev Share", min_value=0, max_value=100, format="%.1f%%"),
                    },
                )

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(
                panel_header(
                    "Top Suppliers & Outgoing Payees",
                    "Ranked outgoing disbursements, Safaricom fee burden, and outflow concentration",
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
                        "Category": st.column_config.TextColumn("Category", width="small"),
                        "Total_Paid": st.column_config.NumberColumn("Total Paid", format="KES %,.0f"),
                        "Payout_Count": st.column_config.NumberColumn("Payouts", format="%d"),
                        "Avg_Payout": st.column_config.NumberColumn("Avg Payout", format="KES %,.0f"),
                        "Fees_Paid": st.column_config.NumberColumn("Fees", format="KES %,.0f"),
                        "Last_Paid": "Last Paid",
                        "Share_Pct": st.column_config.ProgressColumn("Outflow Share", min_value=0, max_value=100, format="%.1f%%"),
                    },
                )

    # =========================================================================
    # VIEW 5: AUDIT & RECONCILIATION
    # =========================================================================
    else:
        with st.container(border=True):
            head_col, sev_col = st.columns([2.5, 1.0])
            with head_col:
                st.markdown(
                    panel_header(
                        f"Anomaly & Leakage Radar ({len(anomalies_df)} flags detected)",
                        "Flags duplicate payouts within 10 minutes, outflows above 2.5 SD, and after-hours cash withdrawals",
                    ),
                    unsafe_allow_html=True,
                )
            with sev_col:
                sev_filter = st.segmented_control(
                    "Severity",
                    ["All", "High", "Medium"],
                    default="All",
                    label_visibility="collapsed",
                ) or "All"

            if anomalies_df.empty:
                st.success("Zero suspicious payouts or anomalies detected in the selected window.")
            else:
                show_anom = anomalies_df if sev_filter == "All" else anomalies_df[anomalies_df["Severity"] == sev_filter]
                if show_anom.empty:
                    st.info(f"No {sev_filter.lower()}-severity anomalies in the current window.")
                else:
                    st.dataframe(
                        show_anom,
                        width="stretch",
                        hide_index=True,
                        column_config={
                            "Amount (KES)": st.column_config.NumberColumn("Amount", format="KES %,.0f"),
                            "Reason": st.column_config.TextColumn("Reason", width="large"),
                        },
                    )

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(
                panel_header(
                    "Interactive Transaction Ledger",
                    "Search receipts, counterparties, or details across settled and failed records",
                ),
                unsafe_allow_html=True,
            )
            s_col, f_col = st.columns([2.6, 1.0])
            with s_col:
                search_q = st.text_input(
                    "Search Ledger",
                    placeholder="Filter by receipt code (e.g. SJK...), supplier, customer, or keyword...",
                    label_visibility="collapsed",
                ).strip().lower()
            with f_col:
                include_failed = st.toggle("Include Failed Attempts", value=False)

            ledger_base = raw_df if include_failed else filtered
            if not include_failed:
                ledger_base = filtered.copy()
            else:
                ledger_base = raw_df[
                    (raw_df["Date"] >= start_date)
                    & (raw_df["Date"] <= end_date)
                    & (raw_df["Transaction Type"].isin(selected_types))
                ].copy()

            if search_q:
                mask = (
                    ledger_base["Receipt No."].astype(str).str.lower().str.contains(search_q, na=False)
                    | ledger_base["Counterparty"].astype(str).str.lower().str.contains(search_q, na=False)
                    | ledger_base["Details"].astype(str).str.lower().str.contains(search_q, na=False)
                    | ledger_base["Category"].astype(str).str.lower().str.contains(search_q, na=False)
                )
                ledger_base = ledger_base[mask]

            ledger_display = (
                ledger_base.sort_values("Completion Time", ascending=False)
                .head(200)[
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
                ]
                .copy()
            )
            ledger_display["Completion Time"] = ledger_display["Completion Time"].dt.strftime("%d %b %H:%M")

            st.dataframe(
                ledger_display,
                width="stretch",
                hide_index=True,
                column_config={
                    "Transaction Status": st.column_config.TextColumn("Status", width="small"),
                    "Paid In": st.column_config.NumberColumn("Paid In", format="KES %,.0f"),
                    "Withdrawn": st.column_config.NumberColumn("Withdrawn", format="KES %,.0f"),
                    "Fee": st.column_config.NumberColumn("Fee", format="KES %,.0f"),
                    "Balance": st.column_config.NumberColumn("Balance", format="KES %,.0f"),
                },
            )

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(
                panel_header(
                    "Accountant & Tax Export Pack",
                    "Includes Summary P&L, Category Summary, Categorized Transactions, and Anomaly Flags",
                ),
                unsafe_allow_html=True,
            )
            ex1, ex2 = st.columns(2)
            with ex1:
                st.download_button(
                    label="Download Cleaned Ledger (CSV)",
                    data=filtered.to_csv(index=False).encode("utf-8"),
                    file_name=f"mpesa_cleaned_{start_date}_{end_date}.csv",
                    mime="text/csv",
                    width="stretch",
                )
            with ex2:
                excel_bytes = export_excel_workbook(filtered, anomalies_df, kpis)
                st.download_button(
                    label="Download 4-Sheet Accountant Workbook (XLSX)",
                    data=excel_bytes,
                    file_name=f"mpesa_reconciliation_{start_date}_{end_date}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    width="stretch",
                )


if __name__ == "__main__":
    main()
