"""Visual design system: Light Editorial Fintech palette, SaaS CSS shell, and HTML/SVG components."""

import html
from typing import Iterable

PALETTE = {
    "bg": "#F8FAFC",
    "surface": "#FFFFFF",
    "surface_subtle": "#F1F5F9",
    "border": "#E2E8F0",
    "border_hover": "#CBD5E1",
    "emerald": "#059669",
    "emerald_light": "#10B981",
    "emerald_soft": "#ECFDF5",
    "indigo": "#4F46E5",
    "indigo_soft": "#EEF2FF",
    "slate_ink": "#0F172A",
    "slate_mid": "#334155",
    "muted": "#64748B",
    "faint": "#94A3B8",
    "rose": "#E11D48",
    "rose_soft": "#FFF1F2",
    "amber": "#D97706",
    "amber_soft": "#FFFBEB",
    "grid": "#E2E8F0",
}

FINTECH_CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700&display=swap');

  html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: #0F172A;
    -webkit-font-smoothing: antialiased;
  }

  .stApp {
    background-color: #F8FAFC;
    color: #0F172A;
    overflow-x: hidden;
  }

  .block-container {
    padding-top: 1.4rem;
    padding-bottom: 3rem;
    padding-left: 2rem;
    padding-right: 2rem;
    max-width: 1360px;
  }

  /* Hide default Streamlit prototype chrome while preserving mobile nav toggle */
  #MainMenu, footer, .stAppDeployButton, [data-testid="stDeployButton"] {
    display: none !important;
  }
  header[data-testid="stHeader"] {
    background: transparent;
    height: 2.5rem;
  }

  /* Left Navigation Rail */
  section[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #E2E8F0;
  }
  @media (min-width: 769px) {
    section[data-testid="stSidebar"] {
      min-width: 244px !important;
      max-width: 264px !important;
    }
  }
  section[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.1rem;
    padding-left: 1rem;
    padding-right: 1rem;
  }

  /* Transform sidebar radio into crisp SaaS navigation links */
  section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 4px;
  }
  section[data-testid="stSidebar"] div[role="radiogroup"] > label {
    display: flex;
    align-items: center;
    padding: 9px 12px;
    border-radius: 8px;
    margin: 0;
    cursor: pointer;
    border: 1px solid transparent;
    transition: background-color 0.14s ease, color 0.14s ease, border-color 0.14s ease;
    font-size: 13.5px;
    font-weight: 500;
    color: #475569;
  }
  section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    background-color: #F8FAFC;
    color: #0F172A;
  }
  section[data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"],
  section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
    background-color: #ECFDF5;
    border-color: #D1FAE5;
    color: #065F46;
    font-weight: 600;
  }
  /* Hide raw radio circle indicators across all Streamlit DOM versions */
  section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child,
  section[data-testid="stSidebar"] [data-baseweb="radio"] > div:first-child {
    display: none !important;
    width: 0 !important;
    margin: 0 !important;
  }
  section[data-testid="stSidebar"] div[role="radiogroup"] input[type="radio"] {
    position: absolute !important;
    opacity: 0 !important;
    width: 0 !important;
    height: 0 !important;
  }

  .nav-section-label {
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #94A3B8;
    margin: 14px 4px 6px 4px;
  }

  /* Brand Identity Card in Sidebar */
  .brand-card {
    display: flex;
    align-items: center;
    gap: 11px;
    padding: 10px 12px;
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    margin-bottom: 10px;
  }
  .brand-avatar {
    width: 34px;
    height: 34px;
    border-radius: 8px;
    background: linear-gradient(135deg, #059669 0%, #047857 100%);
    color: #FFFFFF;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 13px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    letter-spacing: 0.02em;
  }
  .brand-name {
    font-size: 13.5px;
    font-weight: 700;
    color: #0F172A;
    line-height: 1.2;
  }
  .brand-meta {
    font-size: 11.5px;
    color: #64748B;
    display: flex;
    align-items: center;
    gap: 5px;
    margin-top: 2px;
  }
  .status-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #10B981;
    display: inline-block;
  }

  /* Workspace Header */
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    padding-bottom: 14px;
    margin-bottom: 14px;
    border-bottom: 1px solid #E2E8F0;
    flex-wrap: wrap;
    gap: 12px;
  }
  .page-breadcrumb {
    font-size: 11.5px;
    font-weight: 600;
    color: #64748B;
    letter-spacing: 0.02em;
    margin-bottom: 3px;
  }
  .page-title {
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    font-size: 24px;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: #0F172A;
    margin: 0;
    line-height: 1.15;
  }
  .header-right-pills {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .header-pill {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    color: #475569;
    font-size: 12px;
    font-weight: 500;
    padding: 6px 12px;
    border-radius: 999px;
    font-variant-numeric: tabular-nums;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
  }
  .header-pill strong {
    color: #0F172A;
    font-weight: 600;
  }

  /* Refined Horizontal Controls (Segmented & Popover triggers) */
  div[data-testid="stSegmentedControl"] {
    background: #FFFFFF;
  }
  div[data-testid="stPopover"] > button {
    background: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    color: #334155 !important;
    border-radius: 8px !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    padding: 0.42rem 0.85rem !important;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03) !important;
  }
  div[data-testid="stPopover"] > button:hover {
    border-color: #CBD5E1 !important;
    background: #F8FAFC !important;
  }

  /* Elevated White Bento Cards */
  div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0 !important;
    border-radius: 12px !important;
    padding: 18px 20px !important;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04), 0 1px 2px -1px rgba(15, 23, 42, 0.03);
  }

  /* Custom KPI Card */
  .kpi-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 14px 16px 13px 16px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04), 0 1px 2px -1px rgba(15, 23, 42, 0.03);
    transition: border-color 0.15s ease, box-shadow 0.15s ease, transform 0.15s ease;
    height: 100%;
    overflow: hidden;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .kpi-card:hover {
    border-color: #CBD5E1;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.06);
    transform: translateY(-1px);
  }
  .kpi-top-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
  }
  .kpi-label {
    font-size: 12px;
    font-weight: 600;
    color: #64748B;
    letter-spacing: 0.01em;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .kpi-body-row {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 6px;
  }
  .kpi-value {
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    font-size: clamp(1.1rem, 1.55vw, 1.32rem);
    font-weight: 700;
    letter-spacing: -0.025em;
    color: #0F172A;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
    line-height: 1.15;
  }
  .kpi-spark {
    flex-shrink: 0;
    display: flex;
    align-items: center;
  }
  .kpi-delta {
    display: inline-flex;
    align-items: center;
    font-size: 11px;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 999px;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
    max-width: 100%;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .delta-pos {
    background: #ECFDF5;
    color: #047857;
    border: 1px solid #D1FAE5;
  }
  .delta-neg {
    background: #FFF1F2;
    color: #BE123C;
    border: 1px solid #FFE4E6;
  }
  .delta-muted {
    background: #F1F5F9;
    color: #475569;
    border: 1px solid #E2E8F0;
  }

  /* Panel Header */
  .panel-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 10px;
    gap: 12px;
  }
  .panel-title {
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    font-size: 15px;
    font-weight: 700;
    color: #0F172A;
    margin: 0 0 2px 0;
    letter-spacing: -0.01em;
  }
  .panel-sub {
    font-size: 12.5px;
    color: #64748B;
    margin: 0;
  }

  /* Health Summary Strip */
  .health-strip {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 3.5px solid #059669;
    border-radius: 10px;
    padding: 11px 16px;
    display: flex;
    align-items: center;
    gap: 12px;
    margin: 14px 0 16px 0;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
  }
  .health-tag {
    background: #ECFDF5;
    color: #065F46;
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 4px 9px;
    border-radius: 6px;
    white-space: nowrap;
  }
  .health-text {
    font-size: 13px;
    color: #334155;
    line-height: 1.45;
  }

  /* Treasury Scorecard Rows */
  .metric-list {
    display: flex;
    flex-direction: column;
    gap: 11px;
    margin-top: 6px;
  }
  .metric-row {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    padding-bottom: 10px;
    border-bottom: 1px solid #F1F5F9;
  }
  .metric-row:last-child {
    border-bottom: none;
    padding-bottom: 0;
  }
  .metric-row-label {
    font-size: 12.5px;
    color: #64748B;
    font-weight: 500;
  }
  .metric-row-val {
    font-size: 14px;
    font-weight: 700;
    color: #0F172A;
    font-variant-numeric: tabular-nums;
  }
  .ratio-bar-track {
    width: 100%;
    height: 8px;
    background: #F1F5F9;
    border-radius: 999px;
    overflow: hidden;
    display: flex;
    margin: 10px 0 6px 0;
  }
  .ratio-bar-in {
    background: #059669;
    height: 100%;
  }
  .ratio-bar-out {
    background: #CBD5E1;
    height: 100%;
  }
  .ratio-caption {
    display: flex;
    justify-content: space-between;
    font-size: 11.5px;
    color: #64748B;
    font-variant-numeric: tabular-nums;
  }

  /* Action Queue Cards */
  .action-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .action-item {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    padding: 11px 13px;
    border-radius: 9px;
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
  }
  .action-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    margin-top: 5px;
    flex-shrink: 0;
  }
  .dot-high { background: #E11D48; }
  .dot-amber { background: #D97706; }
  .dot-emerald { background: #059669; }
  .action-title {
    font-size: 13px;
    font-weight: 600;
    color: #0F172A;
    margin-bottom: 2px;
  }
  .action-desc {
    font-size: 12px;
    color: #64748B;
    line-height: 1.4;
  }
  .action-badge {
    font-size: 11px;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 6px;
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
  }
  .badge-high { background: #FFF1F2; color: #BE123C; }
  .badge-amber { background: #FFFBEB; color: #B45309; }
  .badge-emerald { background: #ECFDF5; color: #047857; }

  /* Recent Activity Feed */
  .feed-list {
    display: flex;
    flex-direction: column;
  }
  .feed-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 9px 2px;
    border-bottom: 1px solid #F1F5F9;
    gap: 10px;
  }
  .feed-row:last-child {
    border-bottom: none;
    padding-bottom: 2px;
  }
  .feed-left {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
  }
  .feed-avatar {
    width: 30px;
    height: 30px;
    border-radius: 8px;
    font-size: 11px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }
  .av-in { background: #ECFDF5; color: #047857; }
  .av-out { background: #F1F5F9; color: #334155; }
  .feed-name {
    font-size: 13px;
    font-weight: 600;
    color: #0F172A;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .feed-meta {
    font-size: 11.5px;
    color: #64748B;
  }
  .feed-amt-in {
    font-size: 13px;
    font-weight: 700;
    color: #059669;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }
  .feed-amt-out {
    font-size: 13px;
    font-weight: 600;
    color: #0F172A;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }

  /* Channel Mix Horizontal Stacked Widget */
  .mix-bar {
    display: flex;
    height: 12px;
    border-radius: 999px;
    overflow: hidden;
    background: #F1F5F9;
    gap: 2px;
    margin: 10px 0 14px 0;
  }
  .mix-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 0;
    border-bottom: 1px solid #F1F5F9;
    font-size: 12.5px;
  }
  .mix-row:last-child {
    border-bottom: none;
  }
  .mix-dot {
    width: 9px;
    height: 9px;
    border-radius: 3px;
    display: inline-block;
    margin-right: 8px;
  }

  /* Clean tables */
  div[data-testid="stDataFrame"] {
    font-variant-numeric: tabular-nums;
  }

  /* Buttons */
  .stDownloadButton > button {
    border-radius: 8px;
    font-weight: 600;
    font-size: 13px;
    border: 1px solid #E2E8F0;
    background-color: #FFFFFF;
    color: #0F172A;
    white-space: nowrap;
  }
  .stDownloadButton > button:hover {
    border-color: #059669;
    color: #059669;
  }

  /* Compact laptop & preview widths */
  @media (max-width: 1180px) {
    .block-container {
      padding-left: 1.25rem;
      padding-right: 1.25rem;
    }
    .kpi-value {
      font-size: 19px;
    }
    div[data-testid="stPopover"] > button {
      font-size: 12px !important;
      padding: 0.4rem 0.65rem !important;
    }
  }

  /* Mobile phone layout (<= 768px) */
  @media (max-width: 768px) {
    .block-container {
      padding-top: 2.6rem !important;
      padding-left: 0.9rem !important;
      padding-right: 0.9rem !important;
      padding-bottom: 2rem !important;
    }
    .page-header {
      padding-bottom: 10px;
      margin-bottom: 12px;
      gap: 8px;
    }
    .page-title {
      font-size: 20px;
    }
    .header-pill {
      font-size: 11px;
      padding: 4px 9px;
    }
    .kpi-card {
      padding: 13px 14px;
      margin-bottom: 6px;
    }
    .kpi-value {
      font-size: 21px;
    }
    .health-strip {
      flex-direction: column;
      align-items: flex-start;
      gap: 6px;
      padding: 10px 13px;
      margin: 10px 0 12px 0;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] {
      padding: 14px 14px !important;
    }
    .action-item {
      flex-direction: column;
      gap: 8px;
    }
    .mix-row {
      flex-wrap: wrap;
      gap: 4px;
    }
  }
</style>
"""


def merchant_brand_html(name: str, till_meta: str, initials: str = "SF") -> str:
    """Render sidebar merchant workspace header card."""
    return (
        f'<div class="brand-card">'
        f'  <div class="brand-avatar">{html.escape(initials)}</div>'
        f'  <div>'
        f'    <div class="brand-name">{html.escape(name)}</div>'
        f'    <div class="brand-meta"><span class="status-dot"></span>{html.escape(till_meta)}</div>'
        f'  </div>'
        f'</div>'
    )


def svg_sparkline(values: Iterable[float], color: str = "#059669", width: int = 52, height: int = 20) -> str:
    """Generate an inline crisp SVG micro-sparkline with gradient area fill."""
    vals = [float(v) for v in values]
    if len(vals) < 2:
        vals = [0.0, 0.0]
    vmin, vmax = min(vals), max(vals)
    span = vmax - vmin if vmax != vmin else 1.0
    pad_y = 2.5
    usable_h = height - 2 * pad_y
    n = len(vals)

    points = []
    for idx, val in enumerate(vals):
        x = (idx / (n - 1)) * width
        y = height - pad_y - ((val - vmin) / span) * usable_h
        points.append((round(x, 1), round(y, 1)))

    line_pts = " ".join(f"{x},{y}" for x, y in points)
    area_pts = f"0,{height} " + line_pts + f" {width},{height}"
    grad_id = f"sg_{abs(hash((color, round(sum(vals), 2)))) % 100000}"

    return (
        f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none" xmlns="http://www.w3.org/2000/svg">'
        f'  <defs>'
        f'    <linearGradient id="{grad_id}" x1="0" y1="0" x2="0" y2="1">'
        f'      <stop offset="0%" stop-color="{color}" stop-opacity="0.22"/>'
        f'      <stop offset="100%" stop-color="{color}" stop-opacity="0.0"/>'
        f'    </linearGradient>'
        f'  </defs>'
        f'  <polygon points="{area_pts}" fill="url(#{grad_id})"/>'
        f'  <polyline points="{line_pts}" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        f'</svg>'
    )


def kpi_card_html(
    label: str,
    value: str,
    delta_text: str,
    delta_class: str = "delta-pos",
    sparkline_html: str = "",
) -> str:
    """Render an elevated Light Editorial KPI card with optional inline SVG sparkline."""
    spark_block = f'<div class="kpi-spark">{sparkline_html}</div>' if sparkline_html else ""
    return (
        f'<div class="kpi-card">'
        f'  <div class="kpi-top-row"><span class="kpi-label">{html.escape(label)}</span>{spark_block}</div>'
        f'  <div class="kpi-body-row">'
        f'    <div class="kpi-value">{html.escape(value)}</div>'
        f'    <span class="kpi-delta {html.escape(delta_class)}">{html.escape(delta_text)}</span>'
        f'  </div>'
        f'</div>'
    )


def health_banner_html(insight_text: str) -> str:
    """Render a calm, executive 1-line cash health strip."""
    return (
        '<div class="health-strip">'
        '  <span class="health-tag">Treasury Summary</span>'
        f'  <span class="health-text">{html.escape(insight_text)}</span>'
        '</div>'
    )


def panel_header(title: str, subtitle: str = "") -> str:
    """Render a consistent panel title + muted subtitle."""
    sub_html = f'<p class="panel-sub">{html.escape(subtitle)}</p>' if subtitle else ""
    return f'<div class="panel-head"><div><div class="panel-title">{html.escape(title)}</div>{sub_html}</div></div>'


def treasury_card_html(metrics: dict) -> str:
    """Render the Treasury & Working Capital scorecard HTML block."""
    in_pct = max(0.0, min(100.0, float(metrics.get("inflow_share_pct", 50.0))))
    out_pct = round(100.0 - in_pct, 1)
    return (
        '<div class="metric-list">'
        '  <div class="metric-row">'
        '    <span class="metric-row-label">Closing Float Balance</span>'
        f'    <span class="metric-row-val">KES {metrics["closing_balance"]:,.0f}</span>'
        '  </div>'
        '  <div class="metric-row">'
        '    <span class="metric-row-label">Net Cash Margin</span>'
        f'    <span class="metric-row-val">{metrics["net_margin_pct"]:.1f}%</span>'
        '  </div>'
        '  <div class="metric-row">'
        '    <span class="metric-row-label">Daily Inflow Velocity</span>'
        f'    <span class="metric-row-val">KES {metrics["daily_inflow"]:,.0f} / day</span>'
        '  </div>'
        '  <div class="metric-row">'
        '    <span class="metric-row-label">Daily Cash Burn (incl. Fees)</span>'
        f'    <span class="metric-row-val">KES {metrics["daily_burn"]:,.0f} / day</span>'
        '  </div>'
        '  <div class="metric-row">'
        '    <span class="metric-row-label">Est. Working Capital Limit</span>'
        f'    <span class="metric-row-val">KES {metrics["credit_capacity"]:,.0f}</span>'
        '  </div>'
        '</div>'
        '<div class="ratio-bar-track">'
        f'  <div class="ratio-bar-in" style="width:{in_pct:.1f}%;"></div>'
        f'  <div class="ratio-bar-out" style="width:{out_pct:.1f}%;"></div>'
        '</div>'
        '<div class="ratio-caption">'
        f'  <span>Inflows {in_pct:.1f}%</span>'
        f'  <span>Outflows + Fees {out_pct:.1f}%</span>'
        '</div>'
    )


def action_queue_html(items: list[dict]) -> str:
    """Render Ramp-style prioritized financial action queue items."""
    if not items:
        return '<p class="panel-sub">No open treasury actions for this window.</p>'
    rows = []
    for item in items:
        sev = item.get("severity", "emerald")
        dot_cls = {"high": "dot-high", "amber": "dot-amber"}.get(sev, "dot-emerald")
        badge_cls = {"high": "badge-high", "amber": "badge-amber"}.get(sev, "badge-emerald")
        rows.append(
            '<div class="action-item">'
            '  <div style="display:flex; gap:10px; align-items:flex-start;">'
            f'    <span class="action-dot {dot_cls}"></span>'
            '    <div>'
            f'      <div class="action-title">{html.escape(item["title"])}</div>'
            f'      <div class="action-desc">{html.escape(item["desc"])}</div>'
            '    </div>'
            '  </div>'
            f'  <span class="action-badge {badge_cls}">{html.escape(item["badge"])}</span>'
            '</div>'
        )
    return '<div class="action-list">' + "".join(rows) + "</div>"


def recent_activity_html(rows: list[dict]) -> str:
    """Render a Mercury-style recent transaction activity feed."""
    if not rows:
        return '<p class="panel-sub">No recent transactions match current filters.</p>'
    blocks = []
    for r in rows:
        is_in = bool(r["is_inflow"])
        av_cls = "av-in" if is_in else "av-out"
        amt_cls = "feed-amt-in" if is_in else "feed-amt-out"
        sign = "+" if is_in else "-"
        blocks.append(
            '<div class="feed-row">'
            '  <div class="feed-left">'
            f'    <div class="feed-avatar {av_cls}">{html.escape(r["initials"])}</div>'
            '    <div style="min-width:0;">'
            f'      <div class="feed-name">{html.escape(r["name"])}</div>'
            f'      <div class="feed-meta">{html.escape(r["meta"])}</div>'
            '    </div>'
            '  </div>'
            f'  <div class="{amt_cls}">{sign}KES {r["amount"]:,.0f}</div>'
            '</div>'
        )
    return '<div class="feed-list">' + "".join(blocks) + "</div>"


def channel_mix_html(channels: list[dict]) -> str:
    """Render Stripe-style horizontal stacked bar + channel breakdown list."""
    if not channels:
        return '<p class="panel-sub">No inflow channel activity in this filter range.</p>'
    segments = []
    rows = []
    for ch in channels:
        segments.append(
            f'<div style="width:{ch["pct"]:.2f}%; background:{ch["color"]}; height:100%;"></div>'
        )
        rows.append(
            '<div class="mix-row">'
            '  <div>'
            f'    <span class="mix-dot" style="background:{ch["color"]};"></span>'
            f'    <strong style="color:#0F172A;">{html.escape(ch["channel"])}</strong>'
            f'    <span style="color:#64748B; margin-left:6px;">{ch["count"]} tx</span>'
            '  </div>'
            '  <div style="font-variant-numeric:tabular-nums;">'
            f'    <strong style="color:#0F172A;">KES {ch["amount"]:,.0f}</strong>'
            f'    <span style="color:#64748B; margin-left:8px;">{ch["pct"]:.1f}%</span>'
            '  </div>'
            '</div>'
        )
    return (
        '<div class="mix-bar">' + "".join(segments) + "</div>"
        + "<div>" + "".join(rows) + "</div>"
    )
