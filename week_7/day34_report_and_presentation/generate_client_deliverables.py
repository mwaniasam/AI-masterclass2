"""Generate Day 34 client deliverables for inklessHQ Juja (inkOS):
1. output/1_inkOS_Customer_Risk_Report.pdf (exact 4 pages)
2. output/2_inkOS_Findings_Deck.pdf (exact 5 widescreen 16:9 slides)
3. output/2_inkOS_Findings_Deck.pptx (editable 5-slide PowerPoint deck)
4. output/4_inkOS_Data_Quality_Note.pdf (1-page formal data quality handoff)
5. output/invoice_001.pdf (KES 40,000 project invoice)
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image as RLImage
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.pdfgen import canvas as rl_canvas

BASE_DIR = Path(__file__).resolve().parent
DAY32_DIR = BASE_DIR.parent / "day32_data_acquisition_and_cleaning"
DAY33_DIR = BASE_DIR.parent / "day33_analysis_and_visualization"
OUTPUT_DIR = BASE_DIR / "output"
DATA_DIR = BASE_DIR / "data"

ORDERS_CSV = DATA_DIR / "orders_clean.csv"
CHART1 = DAY33_DIR / "charts" / "finding1_lapsed_churn_risk.png"
CHART2 = DAY33_DIR / "charts" / "finding2_service_margin_mix.png"
CHART3 = DAY33_DIR / "charts" / "finding3_funnel_leak_and_rep_roi.png"

REPORT_PDF = OUTPUT_DIR / "1_inkOS_Customer_Risk_Report.pdf"
DECK_PDF = OUTPUT_DIR / "2_inkOS_Findings_Deck.pdf"
DECK_PPTX = OUTPUT_DIR / "2_inkOS_Findings_Deck.pptx"
DQ_PDF = OUTPUT_DIR / "4_inkOS_Data_Quality_Note.pdf"
INVOICE_PDF = OUTPUT_DIR / "invoice_001.pdf"

NAVY = colors.HexColor("#0F172A")
SLATE = colors.HexColor("#334155")
MUTED = colors.HexColor("#64748B")
TEAL = colors.HexColor("#0EA5E9")
EMERALD = colors.HexColor("#10B981")
AMBER = colors.HexColor("#F59E0B")
ROSE = colors.HexColor("#EF4444")
LIGHT_BG = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")


def compute_metrics() -> dict:
    """Sync Day 32 clean CSV locally and compute exact verified KPIs."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    src = DAY32_DIR / "data" / "clean" / "orders_clean.csv"
    if src.exists():
        shutil.copy2(src, ORDERS_CSV)
    if not ORDERS_CSV.exists():
        raise FileNotFoundError(f"Clean CSV missing at {ORDERS_CSV}")

    df = pd.read_csv(ORDERS_CSV)
    realized = df[df["is_realized"]].copy()
    returns = df[df["is_return"]].copy()
    leaks = df[df["is_funnel_leak"]].copy()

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
        total_orders=("order_id", "count"),
        last_date=("order_date", "max"),
    )
    cust = prof.merge(aug, on="customer_phone", how="left").merge(sep, on="customer_phone", how="left")
    for c in ("aug_orders", "aug_rev", "sep_orders", "sep_rev"):
        cust[c] = cust[c].fillna(0)

    def _seg(r: pd.Series) -> str:
        if r["aug_orders"] > 0 and r["sep_orders"] == 0:
            return "Lapsed"
        if r["aug_orders"] > 0 and r["sep_rev"] < 0.5 * r["aug_rev"]:
            return "Declining"
        if r["aug_orders"] > 0:
            return "Active"
        return "New (Sep Only)"

    cust["segment"] = cust.apply(_seg, axis=1)

    aug_total = float(realized.loc[realized["order_month"] == "2026-08", "revenue_kes"].sum())
    sep_total = float(realized.loc[realized["order_month"] == "2026-09", "revenue_kes"].sum())
    top3_sep = float(
        realized[realized["order_month"] == "2026-09"]
        .groupby("customer_phone")["revenue_kes"]
        .sum()
        .nlargest(3)
        .sum()
    )
    top3_phones = set(
        realized[realized["order_month"] == "2026-09"]
        .groupby("customer_phone")["revenue_kes"]
        .sum()
        .nlargest(3)
        .index
    )
    aug_rest = aug_total - float(
        realized[(realized["order_month"] == "2026-08") & (realized["customer_phone"].isin(top3_phones))]["revenue_kes"].sum()
    )
    sep_rest = sep_total - top3_sep

    lapsed_df = cust[cust["segment"] == "Lapsed"]
    decl_df = cust[cust["segment"] == "Declining"]
    lapsed_rev = float(lapsed_df["aug_rev"].sum())
    decl_drop = float((decl_df["aug_rev"] - decl_df["sep_rev"]).sum())

    top_at_risk = (
        cust[cust["segment"].isin(["Lapsed", "Declining"])]
        .sort_values(["aug_rev", "aug_orders"], ascending=[False, False])
        .head(8)
    )

    hm_svcs = realized[realized["service_line"].isin(["CV Design", "KRA Nil Returns", "eCitizen Passport"])]
    hm_profit_share = (hm_svcs["gross_margin_kes"].sum() / realized["gross_margin_kes"].sum()) * 100.0
    hm_order_share = (len(hm_svcs) / len(realized)) * 100.0

    gate_c = df[(~df["is_return"]) & (df["zone"] == "Gate C")]
    gate_c_leak_rev = float(gate_c.loc[gate_c["is_funnel_leak"], "revenue_kes"].sum())
    gate_c_leak_pct = (gate_c["is_funnel_leak"].sum() / len(gate_c)) * 100.0

    return {
        "clean_rows": len(df),
        "realized_orders": len(realized),
        "realized_rev": float(realized["revenue_kes"].sum()),
        "realized_profit": float(realized["gross_margin_kes"].sum()),
        "margin_pct": (realized["gross_margin_kes"].sum() / realized["revenue_kes"].sum()) * 100.0,
        "return_rows": len(returns),
        "return_rev": float(returns["revenue_kes"].sum()),
        "leak_rows": len(leaks),
        "leak_rev": float(leaks["revenue_kes"].sum()),
        "aug_total": aug_total,
        "sep_total": sep_total,
        "rev_pct": ((sep_total - aug_total) / aug_total) * 100.0,
        "top3_sep": top3_sep,
        "top3_share": (top3_sep / sep_total) * 100.0,
        "aug_rest": aug_rest,
        "sep_rest": sep_rest,
        "rest_pct": ((sep_rest - aug_rest) / aug_rest) * 100.0,
        "total_cust": len(cust),
        "repeat_cust": int((cust["total_orders"] >= 2).sum()),
        "repeat_pct": (int((cust["total_orders"] >= 2).sum()) / len(cust)) * 100.0,
        "lapsed_n": len(lapsed_df),
        "decl_n": len(decl_df),
        "at_risk_n": len(lapsed_df) + len(decl_df),
        "lapsed_rev": lapsed_rev,
        "decl_drop": decl_drop,
        "total_risk_rev": lapsed_rev + decl_drop,
        "hm_profit_share": hm_profit_share,
        "hm_order_share": hm_order_share,
        "hm_profit_kes": float(hm_svcs["gross_margin_kes"].sum()),
        "gate_c_leak_rev": gate_c_leak_rev,
        "gate_c_leak_pct": gate_c_leak_pct,
        "top_at_risk": top_at_risk,
    }


def _page_footer(c: rl_canvas.Canvas, doc) -> None:
    c.saveState()
    c.setFont("Helvetica", 8)
    c.setFillColor(MUTED)
    c.drawString(18 * mm, 11 * mm, "inklessHQ Juja (inkOS)  |  Customer Risk & Margin Report (Aug-Sep 2026)")
    c.drawRightString(A4[0] - 18 * mm, 11 * mm, f"Page {doc.page} of 4")
    c.restoreState()


def build_four_page_report(m: dict) -> None:
    """Create exact 4-page report matching Day 34 structure."""
    doc = SimpleDocTemplate(
        str(REPORT_PDF),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=18 * mm,
    )
    styles = getSampleStyleSheet()
    s_tag = ParagraphStyle("Tag", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.5, textColor=TEAL, spaceAfter=3)
    s_title = ParagraphStyle("Title", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=18, leading=22, textColor=NAVY, spaceAfter=6)
    s_sub = ParagraphStyle("Sub", parent=styles["Normal"], fontName="Helvetica", fontSize=9.5, leading=13, textColor=MUTED, spaceAfter=10)
    s_h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=12.5, leading=16, textColor=NAVY, spaceBefore=8, spaceAfter=5)
    s_body = ParagraphStyle("Body", parent=styles["Normal"], fontName="Helvetica", fontSize=9.5, leading=13.8, textColor=SLATE, spaceAfter=6)
    s_exec = ParagraphStyle("Exec", parent=styles["Normal"], fontName="Helvetica", fontSize=10, leading=14.5, textColor=NAVY)
    s_cell = ParagraphStyle("Cell", parent=styles["Normal"], fontName="Helvetica", fontSize=8.3, leading=11, textColor=SLATE)
    s_cell_b = ParagraphStyle("CellB", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.3, leading=11, textColor=NAVY)
    s_th = ParagraphStyle("TH", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.3, leading=11, textColor=colors.white)
    s_th_c = ParagraphStyle("THC", parent=s_th, alignment=1)

    story = []

    # ---------------- PAGE 1: CONTEXT + EXEC SUMMARY ----------------
    story.append(Paragraph("CLIENT ANALYTICS REPORT  |  WEEK 7 DELIVERY", s_tag))
    story.append(Paragraph("inklessHQ Juja (inkOS): Customer Retention, Margin Mix & Funnel Risk", s_title))
    story.append(Paragraph("Prepared by Samuel Mwania  |  Scope: Aug 1 - Sep 30, 2026 (n = 157 clean unique orders, 53 realized accounts)", s_sub))

    exec_text = (
        f"<b>Executive Summary:</b> Thirty-two of your 53 August-September accounts ({m['at_risk_n']}/53) are slipping away: "
        f"{m['lapsed_n']} regular August accounts placed zero orders in September and {m['decl_n']} cut spend by over half, "
        f"putting <b>KES {m['total_risk_rev']:,.0f}</b> in monthly revenue at immediate risk. Headline realized revenue rose "
        f"<b>+{m['rev_pct']:.1f}%</b> (KES {m['aug_total']:,.0f} to KES {m['sep_total']:,.0f}) only because three September "
        f"anchor accounts grew to <b>{m['top3_share']:.1f}%</b> of total September sales, masking a <b>{abs(m['rest_pct']):.1f}%</b> "
        f"contraction across all other customers. Messaging the {m['lapsed_n']} lapsed accounts this week and closing the "
        f"<b>KES {m['leak_rev']:,.0f}</b> quoted funnel leak in Gate C are the fastest levers to stabilize cash flow."
    )
    exec_box = Table([[Paragraph(exec_text, s_exec)]], colWidths=[174 * mm])
    exec_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("BOX", (0, 0), (-1, -1), 0.75, TEAL),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))
    story.append(exec_box)
    story.append(Spacer(1, 5 * mm))

    story.append(Paragraph("1. Business Question & Engagement Context", s_h2))
    story.append(Paragraph(
        "Management asked why repeat walk-in traffic felt softer in September despite busy semester print bursts, which digital "
        "or eCitizen services generate the strongest true gross margin after materials and electricity, and where quoted WhatsApp "
        "jobs stall before M-Pesa payment.",
        s_body,
    ))

    kpi_data = [
        [Paragraph("<b>Realized Orders</b>", s_th_c), Paragraph("<b>Net After Returns</b>", s_th_c), Paragraph("<b>Direct Gross Profit</b>", s_th_c), Paragraph("<b>At-Risk Revenue</b>", s_th_c)],
        [f"{m['realized_orders']} orders\n(KES {m['realized_rev']:,.0f})", f"KES {m['realized_rev'] + m['return_rev']:,.0f}\n({m['return_rows']} returns)", f"KES {m['realized_profit']:,.0f}\n({m['margin_pct']:.1f}% margin)", f"KES {m['total_risk_rev']:,.0f}\n({m['lapsed_n']} lapsed, {m['decl_n']} decl.)"],
    ]
    kpi_tbl = Table(kpi_data, colWidths=[43.5 * mm] * 4)
    kpi_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, 1), colors.white),
        ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 1), (-1, 1), 9.5),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(kpi_tbl)
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("Data Quality & Scope Note (5-Line Summary)", s_h2))
    dq_lines = [
        "1. Source export (167 raw rows, Aug-Sep 2026) was cleaned reproducibly: 5 blank spacer rows and 5 counter duplicates dropped -> 157 unique orders.",
        "2. 98 mixed timestamps, 32 'KES' text prices, and 29 raw service spellings were standardized; 7 missing costs were backfilled via config.yaml rules.",
        "3. 4 negative reprint returns (KES -2,430) and 10 uncollected quoted/cancelled jobs (KES 3,500) are preserved with flags, excluded from realized revenue.",
        "4. Student customer_phone identifiers are masked (2547XX***XXX); variable costs exclude fixed shop rent and base staff pay.",
        "5. Seasonality caveat: based on August and September 2026 only; full academic-year calendar cycles cannot be ruled out without prior-year logs.",
    ]
    for line in dq_lines:
        story.append(Paragraph(line, s_cell))

    story.append(PageBreak())

    # ---------------- PAGE 2: FINDINGS + RANKED RECOMMENDATIONS ----------------
    story.append(Paragraph("2. Three Core Analytical Findings (Based on Aug-Sep 2026)", s_h2))
    findings_tbl_data = [
        [Paragraph("<b>#</b>", s_th), Paragraph("<b>Headline</b>", s_th), Paragraph("<b>Evidence</b>", s_th), Paragraph("<b>So What</b>", s_th)],
        [
            Paragraph("<b>1</b>", s_cell_b),
            Paragraph(f"Headline growth (+{m['rev_pct']:.1f}%) masks a {abs(m['rest_pct']):.1f}% broad-base drop and KES {m['total_risk_rev']:,.0f} churn risk", s_cell),
            Paragraph(f"Sep rose KES {m['aug_total']:,.0f} -> KES {m['sep_total']:,.0f}, yet top-3 accounts held {m['top3_share']:.1f}% (KES {m['top3_sep']:,.0f}). Non-top-3 dropped KES {m['aug_rest']:,.0f} -> KES {m['sep_rest']:,.0f}; {m['lapsed_n']} lapsed + {m['decl_n']} declined.", s_cell),
            Paragraph(f"Work the prioritized 32-account Excel list via WhatsApp this week before concentration worsens.", s_cell),
        ],
        [
            Paragraph("<b>2</b>", s_cell_b),
            Paragraph(f"Digital & eCitizen services generate {m['hm_profit_share']:.1f}% of gross profit from {m['hm_order_share']:.1f}% of orders", s_cell),
            Paragraph(f"CV Design (93.8%), KRA Nil Returns (95.0%), and eCitizen (93.0%) yielded KES {m['hm_profit_kes']:,.0f} of KES {m['realized_profit']:,.0f} gross profit; Mono Print took 19.6% of orders for 5.8% of profit.", s_cell),
            Paragraph("Prompt reps and counter staff to cross-sell CV/KRA bundles at print pickup instead of cutting Mono prices.", s_cell),
        ],
        [
            Paragraph("<b>3</b>", s_cell_b),
            Paragraph(f"KES {m['leak_rev']:,.0f} sits stuck in quoted/cancelled jobs, led by Gate C ({m['gate_c_leak_pct']:.1f}% drop-off)", s_cell),
            Paragraph(f"10 unpaid quotes/cancels stalled: Gate C lost KES {m['gate_c_leak_rev']:,.0f} ({m['gate_c_leak_pct']:.1f}% drop rate) and Rep_Achieng converted 77.3% vs Rep_Kariuki's 95.7%.", s_cell),
            Paragraph("Trigger a 2-hour WhatsApp payment reminder on quoted Gate C PDFs and audit runner turnaround.", s_cell),
        ],
    ]
    ft = Table(findings_tbl_data, colWidths=[9 * mm, 48 * mm, 67 * mm, 50 * mm])
    ft.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(ft)
    story.append(Spacer(1, 6 * mm))

    story.append(Paragraph("3. Ranked Action Plan (Owner, Deadline & Financial Stake)", s_h2))
    rec_data = [
        [Paragraph("<b>Rank</b>", s_th), Paragraph("<b>Action</b>", s_th), Paragraph("<b>Owner</b>", s_th), Paragraph("<b>Target Date</b>", s_th), Paragraph("<b>Value at Stake</b>", s_th)],
        [
            Paragraph("<b>1</b>", s_cell_b),
            Paragraph(f"Message & call top {m['lapsed_n']} lapsed + {m['decl_n']} declining accounts from at_risk_customers.xlsx, log stop reasons", s_cell),
            Paragraph("Shop Ops Lead + Rep_Kariuki", s_cell),
            Paragraph("Within 7 days", s_cell),
            Paragraph(f"KES {m['total_risk_rev']:,.0f} / mo", s_cell_b),
        ],
        [
            Paragraph("<b>2</b>", s_cell_b),
            Paragraph("Enable automated 2-hour WhatsApp quote nudge in inkOS + fix Gate C handoff queue bottleneck", s_cell),
            Paragraph("Gate C Coordinator (Rep_Achieng)", s_cell),
            Paragraph("Within 14 days", s_cell),
            Paragraph(f"KES {m['leak_rev']:,.0f} stuck funnel", s_cell_b),
        ],
        [
            Paragraph("<b>3</b>", s_cell_b),
            Paragraph("Launch Duplex + CV/KRA bundle prompt for JKUAT engineering/finalist class reps before thesis season", s_cell),
            Paragraph("inklessHQ Founder", s_cell),
            Paragraph("Q4 2026", s_cell),
            Paragraph("Reduce top-3 share below 50%", s_cell_b),
        ],
    ]
    rt = Table(rec_data, colWidths=[13 * mm, 74 * mm, 33 * mm, 24 * mm, 30 * mm])
    rt.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TEAL),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(rt)

    story.append(PageBreak())

    # ---------------- PAGE 3: CHARTS 1 & 2 ----------------
    story.append(Paragraph("4. Visual Evidence: Cohort Concentration & Service Margin Mix", s_h2))
    story.append(Paragraph("Chart 1 (Finding 1): Broad-base contraction masked by top-3 September anchor accounts.", s_cell_b))
    story.append(Spacer(1, 2 * mm))
    story.append(RLImage(str(CHART1), width=172 * mm, height=71.5 * mm))
    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph("Chart 2 (Finding 2): Digital & eCitizen services generate over half of gross profit.", s_cell_b))
    story.append(Spacer(1, 2 * mm))
    story.append(RLImage(str(CHART2), width=172 * mm, height=71.5 * mm))

    story.append(PageBreak())

    # ---------------- PAGE 4: CHART 3 + TOP CALL LIST + LIMITS ----------------
    story.append(Paragraph("5. Funnel Diagnostics & Priority Win-Back Call List", s_h2))
    story.append(Paragraph("Chart 3 (Finding 3): Quoted/cancelled drop-off concentrates in Gate C and Rep_Achieng.", s_cell_b))
    story.append(Spacer(1, 2 * mm))
    story.append(RLImage(str(CHART3), width=172 * mm, height=68.8 * mm))
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("Top-8 Priority Accounts From output/at_risk_customers.xlsx (Sorted by Aug Spend)", s_h2))
    risk_rows = [[
        Paragraph("<b>Phone</b>", s_th),
        Paragraph("<b>Customer</b>", s_th),
        Paragraph("<b>Zone</b>", s_th),
        Paragraph("<b>Rep</b>", s_th),
        Paragraph("<b>Segment</b>", s_th),
        Paragraph("<b>Aug KES</b>", s_th),
        Paragraph("<b>Sep KES</b>", s_th),
    ]]
    for _, r in m["top_at_risk"].iterrows():
        risk_rows.append([
            Paragraph(str(r["customer_phone"]), s_cell),
            Paragraph(str(r["customer_name"]), s_cell),
            Paragraph(str(r["zone"]), s_cell),
            Paragraph(str(r["rep_referral"]), s_cell),
            Paragraph(str(r["segment"]), s_cell_b),
            Paragraph(f"{r['aug_rev']:,.0f}", s_cell),
            Paragraph(f"{r['sep_rev']:,.0f}", s_cell),
        ])
    ct = Table(risk_rows, colWidths=[28 * mm, 35 * mm, 24 * mm, 26 * mm, 21 * mm, 20 * mm, 20 * mm])
    ct.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(ct)
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        "<b>Seasonality & Scope Caveat:</b> Conclusions reflect August-September 2026 only. Repeating this check monthly "
        "in Q4 will separate true customer churn from JKUAT semester break dips.",
        s_cell,
    ))

    doc.build(story, onFirstPage=_page_footer, onLaterPages=_page_footer)


def build_five_slide_pdf(m: dict) -> None:
    """Create exact 5-slide widescreen presentation PDF matching Day 34 Step 3."""
    w, h = landscape(A4)
    c = rl_canvas.Canvas(str(DECK_PDF), pagesize=(w, h))

    def _slide_chrome(num: int, tag: str, title: str) -> None:
        c.setFillColor(colors.white)
        c.rect(0, 0, w, h, fill=1, stroke=0)
        c.setFillColor(NAVY)
        c.rect(0, h - 22 * mm, w, 22 * mm, fill=1, stroke=0)
        c.setFillColor(TEAL)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(16 * mm, h - 8.5 * mm, tag)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(16 * mm, h - 16.5 * mm, title)
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 8.5)
        c.drawString(16 * mm, 8 * mm, "inklessHQ Juja (inkOS)  |  Aug-Sep 2026 Review")
        c.drawRightString(w - 16 * mm, 8 * mm, f"Slide {num} / 5")

    # Slide 1: Hook
    c.setFillColor(NAVY)
    c.rect(0, 0, w, h, fill=1, stroke=0)
    c.setFillColor(TEAL)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(24 * mm, h - 42 * mm, "INKLESSHQ JUJA (inkOS)  |  CUSTOMER & MARGIN BRIEFING")
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 29)
    c.drawString(24 * mm, h - 66 * mm, f"{m['at_risk_n']} of 53 customers are slipping away:")
    c.drawString(24 * mm, h - 81 * mm, f"KES {m['total_risk_rev']:,.0f}/month in revenue at risk")
    c.setFillColor(colors.HexColor("#CBD5E1"))
    c.setFont("Helvetica", 14)
    c.drawString(
        24 * mm,
        h - 105 * mm,
        f"Headline Sep revenue grew +{m['rev_pct']:.1f}%, only because 3 anchor accounts covered a {abs(m['rest_pct']):.1f}% broad-base drop.",
    )
    c.setFillColor(EMERALD)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(24 * mm, 24 * mm, "Prepared by Samuel Mwania  |  Based on 157 cleaned orders (Aug 1 - Sep 30, 2026)  |  Slide 1 / 5")
    c.showPage()

    # Slide 2: KPIs
    _slide_chrome(2, "SLIDE 2  |  CORE PERFORMANCE SCORECARD", f"Headline Revenue Grew +{m['rev_pct']:.1f}%, Yet Concentration Jumped to {m['top3_share']:.1f}%")
    cards = [
        ("Aug -> Sep Revenue", f"KES {m['aug_total']:,.0f} -> {m['sep_total']:,.0f}", f"+{m['rev_pct']:.1f}% headline total", TEAL),
        ("Top-3 Sep Share", f"{m['top3_share']:.1f}%", f"KES {m['top3_sep']:,.0f} from just 3 accounts", AMBER),
        ("Lapsed + Declining Risk", f"KES {m['total_risk_rev']:,.0f}", f"{m['lapsed_n']} lapsed + {m['decl_n']} declining", ROSE),
        ("Direct Gross Margin", f"{m['margin_pct']:.1f}%", f"KES {m['realized_profit']:,.0f} profit ({m['realized_orders']} orders)", EMERALD),
    ]
    cw, ch = 122 * mm, 56 * mm
    positions = [(18 * mm, h - 90 * mm), (154 * mm, h - 90 * mm), (18 * mm, h - 156 * mm), (154 * mm, h - 156 * mm)]
    for (lbl, val, sub, col), (x, y) in zip(cards, positions):
        c.setFillColor(LIGHT_BG)
        c.setStrokeColor(BORDER)
        c.roundRect(x, y, cw, ch, 4 * mm, fill=1, stroke=1)
        c.setFillColor(col)
        c.rect(x, y, 3.5 * mm, ch, fill=1, stroke=0)
        c.setFillColor(MUTED)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(x + 9 * mm, y + ch - 14 * mm, lbl.upper())
        c.setFillColor(NAVY)
        c.setFont("Helvetica-Bold", 24)
        c.drawString(x + 9 * mm, y + ch - 31 * mm, val)
        c.setFillColor(SLATE)
        c.setFont("Helvetica", 11.5)
        c.drawString(x + 9 * mm, y + ch - 45 * mm, sub)
    c.showPage()

    # Slide 3: Main Chart
    _slide_chrome(3, "SLIDE 3  |  THE HIDDEN CHURN RISK", "Broad-Base Customers Shrank 55.3% While Top-3 Accounts Masked the Drop")
    c.drawImage(str(CHART1), 18 * mm, 20 * mm, width=260 * mm, height=150 * mm, preserveAspectRatio=True, anchor="c")
    c.showPage()

    # Slide 4: Supporting Charts
    _slide_chrome(4, "SLIDE 4  |  PROFIT ENGINES & FUNNEL LEAKS", f"Digital Services Yield {m['hm_profit_share']:.1f}% of Profit While Gate C Drives Quote Drop-Off")
    c.drawImage(str(CHART2), 12 * mm, 42 * mm, width=134 * mm, height=112 * mm, preserveAspectRatio=True, anchor="c")
    c.drawImage(str(CHART3), 151 * mm, 42 * mm, width=134 * mm, height=112 * mm, preserveAspectRatio=True, anchor="c")
    c.setFillColor(SLATE)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(16 * mm, 24 * mm, f"Profit focus: CV Design (93.8%) + KRA (95.0%) = KES {m['hm_profit_kes']:,.0f}")
    c.drawString(154 * mm, 24 * mm, f"Leak focus: KES {m['gate_c_leak_rev']:,.0f} uncollected in Gate C ({m['gate_c_leak_pct']:.1f}% drop)")
    c.showPage()

    # Slide 5: Ranked Actions
    _slide_chrome(5, "SLIDE 5  |  THREE RANKED ACTIONS", "Recover Lapsed Accounts First, Plug Gate C Quotes Second")
    actions = [
        ("1", "Call/WhatsApp all 32 Lapsed & Declining accounts", "Shop Ops Lead + Rep_Kariuki", "Within 7 days", f"KES {m['total_risk_rev']:,.0f} / mo", ROSE),
        ("2", "Add 2-hr quote reminder + fix Gate C courier delay", "Rep_Achieng", "Within 14 days", f"KES {m['leak_rev']:,.0f} stuck quotes", AMBER),
        ("3", "Bundle Duplex + CV/KRA offers with 10 mid-tier accounts", "inklessHQ Founder", "Q4 2026", "Top-3 share < 50%", EMERALD),
    ]
    y_top = h - 42 * mm
    for idx, (rk, act, own, dt, val, col) in enumerate(actions):
        y = y_top - idx * 44 * mm
        c.setFillColor(LIGHT_BG)
        c.setStrokeColor(BORDER)
        c.roundRect(18 * mm, y - 34 * mm, w - 36 * mm, 36 * mm, 3 * mm, fill=1, stroke=1)
        c.setFillColor(col)
        c.circle(32 * mm, y - 16 * mm, 7 * mm, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 13)
        c.drawCentredString(32 * mm, y - 20 * mm, rk)
        c.setFillColor(NAVY)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(46 * mm, y - 13 * mm, act)
        c.setFillColor(SLATE)
        c.setFont("Helvetica", 11)
        c.drawString(46 * mm, y - 26 * mm, f"Owner: {own}   |   Target: {dt}   |   Impact: {val}")
    c.showPage()
    c.save()


def build_pptx_deck(m: dict) -> None:
    """Create editable 5-slide widescreen PPTX deck matching the PDF deck."""
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    def add_header(slide, tag: str, title: str) -> None:
        bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(1.1))
        bar.fill.solid()
        bar.fill.fore_color.rgb = RGBColor(15, 23, 42)
        bar.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.15), Inches(12.0), Inches(0.9))
        tf = tb.text_frame
        p1 = tf.paragraphs[0]
        p1.text = tag
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = RGBColor(14, 165, 233)
        p2 = tf.add_paragraph()
        p2.text = title
        p2.font.size = Pt(22)
        p2.font.bold = True
        p2.font.color.rgb = RGBColor(255, 255, 255)

    # Slide 1
    s1 = prs.slides.add_slide(blank)
    bg = s1.background.fill
    bg.solid()
    bg.fore_color.rgb = RGBColor(15, 23, 42)
    tb1 = s1.shapes.add_textbox(Inches(0.9), Inches(1.8), Inches(11.5), Inches(3.8))
    tf1 = tb1.text_frame
    p = tf1.paragraphs[0]
    p.text = "INKLESSHQ JUJA (inkOS)  |  AUGUST-SEPTEMBER 2026"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = RGBColor(14, 165, 233)
    p2 = tf1.add_paragraph()
    p2.text = f"{m['at_risk_n']} of 53 customers are slipping away: KES {m['total_risk_rev']:,.0f}/mo at risk"
    p2.font.size = Pt(34)
    p2.font.bold = True
    p2.font.color.rgb = RGBColor(255, 255, 255)
    p3 = tf1.add_paragraph()
    p3.text = f"Headline Sep growth (+{m['rev_pct']:.1f}%) masked a {abs(m['rest_pct']):.1f}% broad-base drop."
    p3.font.size = Pt(18)
    p3.font.color.rgb = RGBColor(203, 213, 225)

    # Slide 2
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "SLIDE 2 | KPI SUMMARY", f"Top-3 Accounts Hold {m['top3_share']:.1f}% of September Revenue")
    tb2 = s2.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11.5), Inches(5.0))
    tf2 = tb2.text_frame
    lines = [
        f"Aug -> Sep Revenue: KES {m['aug_total']:,.0f} -> KES {m['sep_total']:,.0f} (+{m['rev_pct']:.1f}%)",
        f"Non-Top-3 Broad Base: KES {m['aug_rest']:,.0f} -> KES {m['sep_rest']:,.0f} ({m['rest_pct']:+.1f}%)",
        f"At-Risk Pool: {m['lapsed_n']} Lapsed (KES {m['lapsed_rev']:,.0f}) + {m['decl_n']} Declining (KES {m['decl_drop']:,.0f} drop)",
        f"Direct Gross Profit: KES {m['realized_profit']:,.0f} ({m['margin_pct']:.1f}% margin across {m['realized_orders']} orders)",
    ]
    for i, line in enumerate(lines):
        para = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
        para.text = f"- {line}"
        para.font.size = Pt(20)
        para.space_after = Pt(18)

    # Slide 3
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "SLIDE 3 | MAIN FINDING", "Broad-Base Contraction Masked by Top-3 Anchor Burst")
    s3.shapes.add_picture(str(CHART1), Inches(0.8), Inches(1.3), width=Inches(11.7))

    # Slide 4
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "SLIDE 4 | PROFIT MIX & FUNNEL LEAKS", f"Digital Services = {m['hm_profit_share']:.1f}% of Profit | Gate C = {m['gate_c_leak_pct']:.1f}% Drop")
    s4.shapes.add_picture(str(CHART2), Inches(0.4), Inches(1.5), width=Inches(6.2))
    s4.shapes.add_picture(str(CHART3), Inches(6.75), Inches(1.5), width=Inches(6.2))

    # Slide 5
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "SLIDE 5 | RANKED RECOMMENDATIONS", "Immediate Actions, Owners & Deadlines")
    tb5 = s5.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11.6), Inches(5.0))
    tf5 = tb5.text_frame
    acts = [
        f"1. Call/WhatsApp 32 Lapsed & Declining accounts (Shop Ops Lead, 7 days) — KES {m['total_risk_rev']:,.0f}/mo",
        f"2. Automate 2-hr quote follow-up & audit Gate C handoffs (Rep_Achieng, 14 days) — KES {m['leak_rev']:,.0f}",
        "3. Bundle Duplex + CV/KRA for mid-tier accounts (Founder, Q4 2026) — Drop top-3 share below 50%",
    ]
    for i, a in enumerate(acts):
        para = tf5.paragraphs[0] if i == 0 else tf5.add_paragraph()
        para.text = a
        para.font.size = Pt(20)
        para.space_after = Pt(24)

    prs.save(str(DECK_PPTX))


def build_dq_note_pdf() -> None:
    """Create 1-page client PDF of Day 32 data quality audit."""
    doc = SimpleDocTemplate(str(DQ_PDF), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=18 * mm)
    styles = getSampleStyleSheet()
    s_t = ParagraphStyle("T", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=16, textColor=NAVY, spaceAfter=8)
    s_h = ParagraphStyle("H", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11.5, textColor=TEAL, spaceBefore=8, spaceAfter=4)
    s_b = ParagraphStyle("B", parent=styles["Normal"], fontName="Helvetica", fontSize=9.5, leading=14, textColor=SLATE, spaceAfter=5)
    story = [
        Paragraph("Data Quality & Audit Note: inklessHQ Juja (inkOS)", s_t),
        Paragraph("Aug 1 - Sep 30, 2026 Operational Export Reconciliation", s_b),
        Paragraph("1. Source Integrity & Privacy", s_h),
        Paragraph("Raw export (167 rows, Orders + Notes sheets) was treated as read-only. Student phone identifiers remain masked (2547XX***XXX).", s_b),
        Paragraph("2. Logged Pre-Analysis Fixes", s_h),
        Paragraph("- Removed 5 completely empty Excel spacer rows and 5 exact counter duplicate order_id rows -> 157 unique orders.", s_b),
        Paragraph("- Normalized 98 mixed timestamps, 32 'KES' formatted prices, 29 service spellings, and 12 status variants.", s_b),
        Paragraph("- Deterministically backfilled 7 missing cost_kes rows using inkOS config.yaml material & electricity cost rules.", s_b),
        Paragraph("3. Explicit Preservation Policy", s_h),
        Paragraph("- Retained 4 negative reprint refunds (is_return = True, KES -2,430.00) and 10 unpaid quoted/cancelled rows (is_funnel_leak = True, KES 3,500.00) rather than silently deleting them; excluded both sets from realized revenue KPIs (143 realized orders = KES 61,090.00 gross).", s_b),
        Paragraph("4. Known Limits", s_h),
        Paragraph("- Analysis covers two months (Aug-Sep 2026) and direct variable costs only; fixed rent and base staff salaries are excluded.", s_b),
    ]
    doc.build(story)


def build_invoice_pdf() -> None:
    """Create KES 40,000 formal invoice matching Day 31 scoped brief."""
    doc = SimpleDocTemplate(str(INVOICE_PDF), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=18 * mm)
    styles = getSampleStyleSheet()
    s_t = ParagraphStyle("T", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=18, textColor=NAVY, spaceAfter=4)
    s_b = ParagraphStyle("B", parent=styles["Normal"], fontName="Helvetica", fontSize=9.5, leading=14, textColor=SLATE)
    s_ih = ParagraphStyle("IH", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9.2, leading=12, textColor=colors.white)
    s_ih_r = ParagraphStyle("IHR", parent=s_ih, alignment=2)
    s_ic = ParagraphStyle("IC", parent=styles["Normal"], fontName="Helvetica", fontSize=9.0, leading=13, textColor=SLATE)
    s_ic_b = ParagraphStyle("ICB", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9.2, leading=13, textColor=NAVY)
    s_ic_r = ParagraphStyle("ICR", parent=s_ic, alignment=2)
    s_ic_rb = ParagraphStyle("ICRB", parent=s_ic_b, alignment=2)

    story = [
        Paragraph("INVOICE #001  |  inklessHQ Juja (inkOS)", s_t),
        Paragraph("Date: December 10, 2026  |  Prepared by: Samuel Mwania (Data Analyst)", s_b),
        Spacer(1, 8 * mm),
    ]
    rows = [
        [Paragraph("Deliverable Item", s_ih), Paragraph("Scope", s_ih), Paragraph("Amount (KES)", s_ih_r)],
        [
            Paragraph("1. Automated Data Audit & Cleaning Pipeline", s_ic),
            Paragraph("Audit + logged cleaning of Orders dump + Data Quality Note", s_ic),
            Paragraph("12,000", s_ic_r),
        ],
        [
            Paragraph("2. Customer Risk, Margin & Funnel Analysis", s_ic),
            Paragraph("3 findings, 3 charts, 32-row Excel call list, 4-page report, 5-slide deck", s_ic),
            Paragraph("16,000", s_ic_r),
        ],
        [
            Paragraph("3. Interactive Mobile-Ready Client Dashboard", s_ic),
            Paragraph("Streamlit live explorer with Zone, Month & Rep filters", s_ic),
            Paragraph("12,000", s_ic_r),
        ],
        [
            Paragraph("TOTAL DUE (Full Client Analytics Package)", s_ic_b),
            Paragraph("Per Day 31 Scoped Brief", s_ic_b),
            Paragraph("KES 40,000", s_ic_rb),
        ],
    ]
    t = Table(rows, colWidths=[64 * mm, 78 * mm, 28 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("BACKGROUND", (0, -1), (-1, -1), LIGHT_BG),
        ("BOX", (0, 0), (-1, -1), 0.7, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(t)
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph("Payment terms: 50% upon Day 31 scope kickoff, 50% upon Day 35 walkthrough and package handover.", s_b))
    doc.build(story)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    m = compute_metrics()
    build_four_page_report(m)
    build_five_slide_pdf(m)
    build_pptx_deck(m)
    build_dq_note_pdf()
    build_invoice_pdf()

    print("=== DAY 34 CLIENT DELIVERABLES GENERATED ===")
    for p in (REPORT_PDF, DECK_PDF, DECK_PPTX, DQ_PDF, INVOICE_PDF):
        print(f"  {p.name:<34} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
