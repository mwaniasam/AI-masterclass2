"""Generate a realistic messy two-month inkOS Excel export in data/raw/."""

from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_XLSX = RAW_DIR / "inkos_orders_raw.xlsx"

# Deterministic seed so raw operational dump is 100% reproducible
RNG = random.Random(42)


CUSTOMERS = [
    # Lapsed August regulars (ordered in Aug, 0 orders in Sep)
    ("254712***101", "Brian Mwangi", "BSc CS", "Gate A", "Rep_Kariuki", "lapsed_high"),
    ("254723***204", "Faith Wanjiku", "BCom", "Juja Square", "Direct", "lapsed_high"),
    ("254734***309", "Kevin Ochieng", "BSc Civil Eng", "Gate C", "Rep_Achieng", "lapsed_high"),
    ("254701***412", "Mercy Chebet", "BSc IT", "Hostels", "Direct", "lapsed_mid"),
    ("254798***515", "Dennis Mutua", "BSc Mech Eng", "Gate C", "Rep_Achieng", "lapsed_mid"),
    ("254714***618", "Sharon Akinyi", "BA Econ", "Gate A", "Direct", "lapsed_mid"),
    ("254726***721", "Victor Kiprop", "BSc Actuarial", "JKUAT Main", "Rep_Kariuki", "lapsed_mid"),
    ("254738***824", "Grace Njeri", "BSc Biotech", "Hostels", "Direct", "lapsed_low"),
    ("254719***927", "Samuel Kimani", "BSc Elec Eng", "Gate C", "Rep_Achieng", "lapsed_low"),
    ("254745***130", "Esther Moraa", "BCom", "Juja Square", "Direct", "lapsed_low"),
    ("254756***233", "Collins Otieno", "BSc CS", "Gate A", "Rep_Omondi", "lapsed_low"),
    # Declining customers (Sep spend < 50% of Aug spend)
    ("254711***336", "Amina Hassan", "BSc Nursing", "JKUAT Main", "Rep_Kariuki", "declining"),
    ("254722***439", "Patrick Njoroge", "BSc Agric", "Juja Square", "Direct", "declining"),
    ("254733***542", "Lydia Muthoni", "BSc IT", "Hostels", "Rep_Omondi", "declining"),
    ("254744***645", "George Kamau", "BSc Civil Eng", "Gate C", "Rep_Achieng", "declining"),
    # Active steady repeat customers
    ("254702***748", "Cynthia Wambui", "BSc CS", "Gate A", "Rep_Kariuki", "active"),
    ("254703***851", "Ian Kipchoge", "BSc Mech Eng", "JKUAT Main", "Rep_Kariuki", "active"),
    ("254704***954", "Beatrice Auma", "BCom", "Juja Square", "Direct", "active"),
    ("254705***157", "Eric Maina", "BSc IT", "Gate A", "Rep_Kariuki", "active"),
    ("254706***260", "Naomi Cherono", "BSc Biotech", "Hostels", "Direct", "active"),
    ("254707***363", "Peter Wafula", "BSc Elec Eng", "JKUAT Main", "Rep_Omondi", "active"),
    ("254708***466", "Diana Nyambura", "BA Econ", "Juja Square", "Direct", "active"),
    # Top-3 anchor / burst accounts driving September volume
    ("254790***901", "JKUAT Eng Class Rep", "BSc Civil Eng", "JKUAT Main", "Rep_Kariuki", "top3_sep"),
    ("254791***902", "Juja SME Hub Ltd", "External SME", "Juja Square", "Rep_Kariuki", "top3_sep"),
    ("254792***903", "JKUAT Grad Society", "Postgrad", "JKUAT Main", "Direct", "top3_sep"),
]

# One-time August & September customers (keep repeat rate under 40%)
ONE_TIME_POOL = [
    ("254780***011", "Alex Karanja", "BSc CS", "Gate A", "Direct"),
    ("254781***012", "Joy Atieno", "BCom", "Hostels", "Rep_Omondi"),
    ("254782***013", "Mark Rotich", "BSc IT", "Gate C", "Rep_Achieng"),
    ("254783***014", "Lucy Wangari", "BA Econ", "Juja Square", "Direct"),
    ("254784***015", "Steve Oduor", "BSc Mech Eng", "JKUAT Main", "Rep_Achieng"),
    ("254785***016", "Ruth Chepkoech", "BSc Nursing", "Hostels", "Direct"),
    ("254786***017", "Paul Gitonga", "BSc Agric", "Gate A", "Rep_Omondi"),
    ("254787***018", "Janet Mwikali", "BSc Biotech", "Juja Square", "Direct"),
    ("254788***019", "Noah Bett", "BSc Elec Eng", "Gate C", "Rep_Achieng"),
    ("254789***020", "Hellen Nyakio", "BCom", "Gate A", "Direct"),
    ("254770***021", "Caleb Kipkemboi", "BSc CS", "JKUAT Main", "Rep_Kariuki"),
    ("254771***022", "Miriam Nekesa", "BSc IT", "Hostels", "Direct"),
    ("254772***023", "Trevor Mwenda", "BSc Civil Eng", "Gate C", "Rep_Achieng"),
    ("254773***024", "Sylvia Wairimu", "BA Econ", "Juja Square", "Direct"),
    ("254774***025", "Oscar Barasa", "BSc Mech Eng", "JKUAT Main", "Rep_Omondi"),
    ("254775***026", "Doris Kendi", "BSc Nursing", "Hostels", "Direct"),
    ("254776***027", "Felix Langat", "BSc Actuarial", "Gate A", "Rep_Kariuki"),
    ("254777***028", "Teresia Ndunge", "BCom", "Juja Square", "Direct"),
    ("254778***029", "Martin Korir", "BSc Elec Eng", "Gate C", "Rep_Achieng"),
    ("254779***030", "Salome Adhiambo", "BSc Biotech", "Hostels", "Direct"),
    ("254760***031", "Kelvin Wachira", "BSc CS", "Gate A", "Rep_Kariuki"),
    ("254761***032", "Brenda Chelangat", "BSc IT", "JKUAT Main", "Direct"),
    ("254762***033", "Allan Ndegwa", "BSc Civil Eng", "Gate C", "Rep_Achieng"),
    ("254763***034", "Monica Wanjiru", "BCom", "Juja Square", "Direct"),
    ("254764***035", "Elias Kiptoo", "BSc Mech Eng", "Hostels", "Rep_Omondi"),
    ("254765***036", "Fridah Karimi", "BA Econ", "Gate A", "Direct"),
    ("254766***037", "Gideon Omondi", "BSc Elec Eng", "JKUAT Main", "Rep_Omondi"),
    ("254767***038", "Irene Chepngetich", "BSc Nursing", "Hostels", "Direct"),
    ("254768***039", "Daniel Macharia", "BSc Actuarial", "Gate C", "Rep_Achieng"),
    ("254769***040", "Purity Mutuku", "BCom", "Juja Square", "Direct"),
    ("254750***041", "Edwin Kibet", "BSc CS", "Gate A", "Direct"),
    ("254751***042", "Winnie Akoth", "BSc IT", "Hostels", "Rep_Omondi"),
    ("254752***043", "Simon Ndungu", "BSc Civil Eng", "Gate C", "Rep_Achieng"),
    ("254753***044", "Agnes Nyaguthii", "BA Econ", "JKUAT Main", "Direct"),
    ("254754***045", "Kenedy Ruto", "BSc Mech Eng", "Gate A", "Direct"),
    ("254755***046", "Phoebe Jepchumba", "BSc Biotech", "Juja Square", "Direct"),
    ("254757***047", "Ronald Githinji", "BCom", "Hostels", "Rep_Omondi"),
    ("254758***048", "Millicent Moraa", "BSc Nursing", "JKUAT Main", "Direct"),
]

SERVICE_CATALOG = {
    "Mono Print": {
        "variants": ["Mono Print", "mono print", "MONO_PRINT", "Mono Print "],
        "unit_price": 50.0,
        "unit_cost": 22.6,
        "pages_range": (8, 25),
    },
    "Mono Duplex": {
        "variants": ["Mono Duplex", "mono duplex", "Mono_Duplex"],
        "unit_price": 90.0,
        "unit_cost": 32.2,
        "pages_range": (20, 60),
    },
    "Colour Print": {
        "variants": ["Colour Print", "colour print", "Color Print", "COLOUR_PRINT"],
        "unit_price": 100.0,
        "unit_cost": 38.0,
        "pages_range": (6, 20),
    },
    "Spiral Binding": {
        "variants": ["Spiral Binding", "spiral binding", "Binding", "SPIRAL_BINDING"],
        "unit_price": 80.0,
        "unit_cost": 12.0,
        "pages_range": (15, 50),
    },
    "A4 Lamination": {
        "variants": ["A4 Lamination", "lamination", "A4_LAMINATION"],
        "unit_price": 80.0,
        "unit_cost": 14.0,
        "pages_range": (1, 4),
    },
    "CV Design": {
        "variants": ["CV Design", "cv design", "CV_Design", "CV Writing"],
        "unit_price": 400.0,
        "unit_cost": 25.0,
        "pages_range": (1, 2),
    },
    "KRA Nil Returns": {
        "variants": ["KRA Nil Returns", "kra nil returns", "KRA_Returns", "kra returns"],
        "unit_price": 300.0,
        "unit_cost": 15.0,
        "pages_range": (1, 1),
    },
    "eCitizen Passport": {
        "variants": ["eCitizen Passport", "ecitizen passport", "eCitizen", "ECITIZEN_APP"],
        "unit_price": 500.0,
        "unit_cost": 35.0,
        "pages_range": (2, 4),
    },
}

COURSE_VARIANTS = {
    "BSc CS": ["BSc CS", "bsc cs", "BSc Computer Science", ""],
    "BCom": ["BCom", "bcom", "B.Com", "BCOM"],
    "BSc Civil Eng": ["BSc Civil Eng", "Civil Eng", "bsc civil eng"],
    "BSc IT": ["BSc IT", "bsc it", "B.Sc IT"],
    "BSc Mech Eng": ["BSc Mech Eng", "Mech Eng", "bsc mech eng"],
    "BA Econ": ["BA Econ", "ba econ", "Economics"],
    "BSc Actuarial": ["BSc Actuarial", "Actuarial", "bsc actuarial"],
    "BSc Biotech": ["BSc Biotech", "Biotech", ""],
    "BSc Elec Eng": ["BSc Elec Eng", "Elec Eng", "bsc elec eng"],
    "BSc Nursing": ["BSc Nursing", "Nursing", "bsc nursing"],
    "BSc Agric": ["BSc Agric", "Agric", "bsc agric"],
    "External SME": ["External SME", "SME", "external sme"],
    "Postgrad": ["Postgrad", "MSc/PhD", "postgrad"],
}


def _random_ts(month: int) -> datetime:
    day = RNG.randint(1, 31 if month == 8 else 30)
    hour = RNG.choices(
        [8, 9, 10, 11, 12, 14, 15, 16, 17, 19, 20, 21],
        weights=[5, 8, 12, 14, 10, 12, 12, 10, 8, 4, 3, 2],
    )[0]
    minute = RNG.randint(0, 59)
    return datetime(2026, month, day, hour, minute)


def _messy_ts(dt: datetime, idx: int) -> str:
    fmt = idx % 5
    if fmt == 0:
        return dt.strftime("%Y-%m-%d %H:%M")
    if fmt == 1:
        return dt.strftime("%d/%m/%Y %H:%M")
    if fmt == 2:
        return f"  {dt.strftime('%Y-%m-%dT%H:%M:%S')} "
    if fmt == 3:
        return dt.strftime("%Y-%m-%d %H:%M")
    return dt.strftime("%d-%b-%Y %H:%M")


def _messy_revenue(val: float, idx: int) -> object:
    if idx % 9 == 0:
        return f"KES {val:,.2f}"
    if idx % 13 == 0:
        return f"kes {int(round(val))}"
    if idx % 17 == 0:
        return f" {val:.0f} "
    return round(val, 2)


def _messy_status(canonical: str, idx: int) -> str:
    variants = {
        "paid": ["paid", "PAID", "Paid ", "paid"],
        "delivered": ["delivered", "Delivered", "DELIVERED"],
        "quoted": ["quoted", "QUOTED", "Quoted "],
        "cancelled": ["cancelled", "CANCELLED", "Cancelled"],
    }
    opts = variants[canonical]
    return opts[idx % len(opts)]


def _messy_payment(status: str, idx: int) -> str:
    if status in ("quoted", "cancelled"):
        return ""
    opts = ["M-Pesa", "mpesa", "M-PESA", "Mpesa Till", "Cash", "cash", "Cash "]
    return opts[idx % len(opts)]


def _build_order(
    order_id: int,
    cust: tuple,
    month: int,
    service: str,
    qty: int,
    status: str,
    idx: int,
    unit_override: float | None = None,
) -> dict:
    phone, name, course, zone, rep = cust[:5]
    spec = SERVICE_CATALOG[service]
    dt = _random_ts(month)
    unit_price = unit_override if unit_override is not None else spec["unit_price"]
    revenue = round(qty * unit_price, 2)
    cost = round(qty * spec["unit_cost"], 2)
    pages = qty * RNG.randint(*spec["pages_range"])

    course_opts = COURSE_VARIANTS.get(course, [course])
    messy_course = course_opts[idx % len(course_opts)]

    # Inject intentional missing costs (~8 rows) to be backfilled during cleaning
    raw_cost: object = "" if idx % 22 == 5 else cost

    return {
        "order_id": f"INK-{order_id}",
        "created_at": _messy_ts(dt, idx),
        "customer_phone": phone,
        "customer_name": name if idx % 19 != 0 else f" {name.lower()} ",
        "course": messy_course,
        "zone": zone,
        "rep_referral": rep,
        "service_line": spec["variants"][idx % len(spec["variants"])],
        "pages": pages,
        "quantity": qty,
        "revenue_kes": _messy_revenue(revenue, idx),
        "cost_kes": raw_cost,
        "status": _messy_status(status, idx),
        "payment_method": _messy_payment(status, idx),
    }


def generate_raw_workbook() -> Path:
    """Create messy raw inkOS Excel workbook with Orders + Notes sheets."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []
    oid = 2001
    idx = 0

    def add_order(
        cust: tuple,
        month: int,
        service: str,
        qty: int,
        status: str,
        unit_override: float | None = None,
    ) -> None:
        nonlocal oid, idx
        rows.append(_build_order(oid, cust, month, service, qty, status, idx, unit_override))
        oid += 1
        idx += 1

    # 1. Repeat/segmented customers
    for cust in CUSTOMERS:
        seg = cust[5]
        if seg == "lapsed_high":
            # 3-4 meaningful orders in August, 0 in September
            for svc, q in [("Mono Print", 5), ("CV Design", 1), ("KRA Nil Returns", 1), ("Spiral Binding", 3)]:
                add_order(cust, 8, svc, q, "paid")
        elif seg == "lapsed_mid":
            for svc, q in [("Mono Duplex", 2), ("Colour Print", 2), ("A4 Lamination", 2)]:
                add_order(cust, 8, svc, q, "paid")
        elif seg == "lapsed_low":
            for svc, q in [("Mono Print", 3), ("Spiral Binding", 2)]:
                add_order(cust, 8, svc, q, "paid")
        elif seg == "declining":
            # Strong August, sharp >50% drop in September
            for svc, q in [("Mono Duplex", 4), ("CV Design", 1), ("Colour Print", 3), ("KRA Nil Returns", 1)]:
                add_order(cust, 8, svc, q, "paid")
            add_order(cust, 9, "Mono Print", 2, "paid")
        elif seg == "active":
            # Consistent across both months
            for svc, q in [("Mono Print", 4), ("Spiral Binding", 2), ("KRA Nil Returns", 1)]:
                add_order(cust, 8, svc, q, "paid")
            for svc, q in [("Mono Print", 4), ("Colour Print", 2), ("CV Design", 1)]:
                add_order(cust, 9, svc, q, "paid")
        elif seg == "top3_sep":
            # Small Aug footprint, massive Sep burst masking churned accounts
            add_order(cust, 8, "Mono Duplex", 3, "paid")
            for svc, q in [
                ("Mono Duplex", 24),
                ("Spiral Binding", 18),
                ("Colour Print", 14),
                ("CV Design", 4),
                ("eCitizen Passport", 3),
                ("KRA Nil Returns", 5),
            ]:
                add_order(cust, 9, svc, q, "paid")

    # 2. One-time walk-ins / WhatsApp leads (creates realistic <40% repeat rate & funnel leaks)
    for pos, cust in enumerate(ONE_TIME_POOL):
        month = 8 if pos < 23 else 9
        zone = cust[3]
        if pos % 4 == 0:
            svc = RNG.choice(["Mono Print", "Colour Print", "Mono Duplex"])
            st = "quoted" if (zone == "Gate C" or pos % 8 == 0) else "cancelled"
            add_order(cust, month, svc, RNG.randint(2, 6), st)
        else:
            svc = RNG.choice(["Mono Print", "Mono Duplex", "Colour Print", "Spiral Binding", "A4 Lamination", "KRA Nil Returns", "CV Design"])
            qty = 1 if svc in ("CV Design", "KRA Nil Returns") else RNG.randint(1, 5)
            st = "delivered" if pos % 7 == 0 else "paid"
            add_order(cust, month, svc, qty, st)

    # 3. Add 4 negative return/reversal entries (reprints/refunds) — keep & flag!
    reversal_targets = [rows[4], rows[18], rows[75], rows[112]]
    for k, target in enumerate(reversal_targets, start=1):
        rev_row = dict(target)
        rev_row["order_id"] = f"INK-{oid}"
        oid += 1
        rev_row["quantity"] = -abs(int(target["quantity"]))
        rev_row["revenue_kes"] = f"-KES {abs(float(str(target['revenue_kes']).replace('KES', '').replace('kes', '').replace(',', '').strip())):.2f}"
        rev_row["cost_kes"] = 0.0
        rev_row["status"] = "paid" if k % 2 == 1 else "PAID"
        rows.append(rev_row)

    # Shuffle slightly before injecting duplicates and blank spacer rows
    RNG.shuffle(rows)

    # 4. Inject 5 exact duplicate rows from double-exported batches
    dup_indices = [10, 35, 62, 95, 130]
    for di in dup_indices:
        rows.insert(di + 1, dict(rows[di]))

    # 5. Inject 6 blank spacer rows
    blank = {k: None for k in rows[0].keys()}
    for bi in [15, 48, 82, 118, 145, 175]:
        rows.insert(bi, dict(blank))

    # Build Excel workbook with 2 title banner rows above headers (requires skiprows=2)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Orders"

    ws["A1"] = "inklessHQ Juja (inkOS) - Operational Order Export (Aug-Sep 2026)"
    ws["A1"].font = Font(name="Calibri", size=13, bold=True, color="0F172A")
    ws["A2"] = "Generated from WhatsApp/Counter logs | Raw dump contains blanks, duplicates, mixed text currency, and returns"
    ws["A2"].font = Font(name="Calibri", size=10, italic=True, color="475569")

    headers = list(rows[0].keys())
    header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")

    for col_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=3, column=col_idx, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    for r_idx, row in enumerate(rows, start=4):
        for c_idx, h in enumerate(headers, start=1):
            ws.cell(row=r_idx, column=c_idx, value=row[h])

    # Auto-fit columns cleanly
    for col in ws.columns:
        col_letter = col[0].column_letter
        ws.column_dimensions[col_letter].width = 18

    # Notes sheet documenting source quirks
    notes_ws = wb.create_sheet(title="Notes")
    notes_lines = [
        ("Field", "Operational Note"),
        ("Header Row", "Row 3 contains column names; rows 1-2 are export banner titles (skiprows=2)."),
        ("Privacy", "Student customer_phone values are masked as 2547XX***XXX prior to export."),
        ("Duplicates", "Double-clicked counter sync created occasional identical order_id rows."),
        ("Returns", "Negative quantity/revenue lines represent reprint refunds or reversals; keep and flag."),
        ("Missing Costs", "Some counter-entered rows omit cost_kes; backfill using config.yaml unit costs."),
        ("Funnel Statuses", "quoted = WhatsApp PDF price sent, awaiting approval; cancelled = abandoned."),
    ]
    for r_i, (k, v) in enumerate(notes_lines, start=1):
        c1 = notes_ws.cell(row=r_i, column=1, value=k)
        c2 = notes_ws.cell(row=r_i, column=2, value=v)
        if r_i == 1:
            c1.font = Font(bold=True)
            c2.font = Font(bold=True)
    notes_ws.column_dimensions["A"].width = 20
    notes_ws.column_dimensions["B"].width = 78

    wb.save(RAW_XLSX)
    return RAW_XLSX


if __name__ == "__main__":
    out = generate_raw_workbook()
    print(f"Generated raw messy workbook: {out}")
