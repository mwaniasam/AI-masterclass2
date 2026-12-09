"""Visual design system, Dark Fintech Slate CSS, and HTML KPI card helpers."""

import html

PALETTE = {
    "bg": "#0A0E17",
    "surface": "#121826",
    "surface_elevated": "#182032",
    "border": "rgba(255, 255, 255, 0.08)",
    "border_hover": "rgba(255, 255, 255, 0.16)",
    "emerald": "#00B359",
    "emerald_soft": "rgba(0, 179, 89, 0.14)",
    "sky": "#38BDF8",
    "sky_soft": "rgba(56, 189, 248, 0.14)",
    "rose": "#F43F5E",
    "rose_soft": "rgba(244, 63, 94, 0.14)",
    "amber": "#F59E0B",
    "amber_soft": "rgba(245, 158, 11, 0.14)",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
    "grid": "rgba(255, 255, 255, 0.06)",
}

FINTECH_CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

  html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  }

  .stApp {
    background-color: #0A0E17;
    color: #F8FAFC;
  }

  .block-container {
    padding-top: 1.25rem;
    padding-bottom: 2.5rem;
    max-width: 1320px;
  }

  #MainMenu { visibility: hidden; }
  footer { visibility: hidden; }
  header[data-testid="stHeader"] {
    background: rgba(10, 14, 23, 0.72);
    backdrop-filter: blur(8px);
  }

  /* Sidebar Dark Fintech Surface */
  section[data-testid="stSidebar"] {
    background-color: #0E1420;
    border-right: 1px solid rgba(255, 255, 255, 0.08);
  }
  section[data-testid="stSidebar"] .stMarkdown h2,
  section[data-testid="stSidebar"] .stMarkdown h3 {
    color: #F8FAFC;
    font-size: 13px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
  }

  /* Top Workspace Header */
  .topbar {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    padding-bottom: 14px;
    margin-bottom: 18px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    flex-wrap: wrap;
    gap: 12px;
  }
  .topbar-title {
    font-size: 24px;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: #F8FAFC;
    margin: 0 0 3px 0;
  }
  .topbar-sub {
    font-size: 13px;
    color: #94A3B8;
    margin: 0;
  }
  .live-dot {
    display: inline-block;
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #00B359;
    box-shadow: 0 0 8px rgba(0, 179, 89, 0.75);
    margin-right: 7px;
    vertical-align: middle;
  }
  .topbar-meta-pill {
    background: #121826;
    border: 1px solid rgba(255, 255, 255, 0.08);
    color: #94A3B8;
    font-size: 12px;
    font-weight: 500;
    padding: 6px 12px;
    border-radius: 8px;
    font-variant-numeric: tabular-nums;
  }
  .topbar-meta-pill strong {
    color: #F8FAFC;
  }

  /* Custom KPI Cards */
  .kpi-card {
    background: #121826;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    padding: 18px 20px;
    transition: transform 0.16s ease, border-color 0.16s ease, background-color 0.16s ease;
    height: 100%;
  }
  .kpi-card:hover {
    transform: translateY(-2px);
    border-color: rgba(255, 255, 255, 0.18);
    background: #151C2C;
  }
  .kpi-micro {
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #94A3B8;
    margin-bottom: 8px;
  }
  .kpi-num {
    font-size: 25px;
    font-weight: 700;
    color: #F8FAFC;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
    line-height: 1.2;
    margin-bottom: 10px;
  }
  .kpi-delta {
    display: inline-block;
    font-size: 11.5px;
    font-weight: 600;
    padding: 3px 9px;
    border-radius: 6px;
    font-variant-numeric: tabular-nums;
  }
  .delta-pos { background: rgba(0, 179, 89, 0.14); color: #34D399; }
  .delta-neg { background: rgba(244, 63, 94, 0.14); color: #FB7185; }
  .delta-sky { background: rgba(56, 189, 248, 0.14); color: #38BDF8; }
  .delta-amber { background: rgba(245, 158, 11, 0.14); color: #FBBF24; }
  .delta-muted { background: rgba(148, 163, 184, 0.12); color: #94A3B8; }

  /* Health Summary Strip */
  .health-banner {
    background: #121826;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 12px 16px;
    margin: 14px 0 18px 0;
    font-size: 13.5px;
    color: #CBD5E1;
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .health-tag {
    background: rgba(0, 179, 89, 0.14);
    color: #34D399;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    padding: 3px 8px;
    border-radius: 5px;
    white-space: nowrap;
  }

  /* Section & Chart Titles */
  .panel-title {
    font-size: 14.5px;
    font-weight: 600;
    color: #F8FAFC;
    margin-bottom: 2px;
  }
  .panel-sub {
    font-size: 12px;
    color: #94A3B8;
    margin-bottom: 10px;
  }

  /* Sleek Pill / Segmented Tabs */
  .stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    background: #121826;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 4px;
    margin-bottom: 14px;
  }
  .stTabs [data-baseweb="tab"] {
    border-radius: 7px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: 500;
    color: #94A3B8;
    background: transparent;
  }
  .stTabs [aria-selected="true"] {
    background: #1E293B !important;
    color: #F8FAFC !important;
    font-weight: 600 !important;
    box-shadow: inset 0 0 0 1px rgba(0, 179, 89, 0.35);
  }
  .stTabs [data-baseweb="tab-highlight"] {
    display: none;
  }

  /* Surface container borders */
  div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #121826;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 12px !important;
  }

  /* Anomaly / Optimization Callout Cards */
  .flag-card {
    background: #121826;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 14px 16px;
    margin-bottom: 10px;
  }
  .flag-title {
    font-size: 13px;
    font-weight: 600;
    color: #F8FAFC;
    margin-bottom: 4px;
  }
  .flag-desc {
    font-size: 12.5px;
    color: #94A3B8;
    margin: 0;
  }
</style>
"""


def kpi_card_html(label: str, value: str, delta_text: str, delta_class: str = "delta-muted") -> str:
    """Build escaped HTML for a Dark Fintech Slate KPI card."""
    return f"""
    <div class="kpi-card">
      <div class="kpi-micro">{html.escape(label)}</div>
      <div class="kpi-num">{html.escape(value)}</div>
      <span class="kpi-delta {delta_class}">{html.escape(delta_text)}</span>
    </div>
    """


def health_banner_html(tag: str, message: str) -> str:
    """Build escaped HTML for the 1-sentence financial health banner."""
    return f"""
    <div class="health-banner">
      <span class="health-tag">{html.escape(tag)}</span>
      <span>{html.escape(message)}</span>
    </div>
    """


def panel_header(title: str, subtitle: str) -> str:
    """Render consistent title and muted subtitle inside surface containers."""
    return (
        f'<div class="panel-title">{html.escape(title)}</div>'
        f'<div class="panel-sub">{html.escape(subtitle)}</div>'
    )
