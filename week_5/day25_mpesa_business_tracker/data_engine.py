"""Data ingestion, 90-day Kenyan SME M-Pesa demo generator, tariff engine, and categorizer."""

from io import BytesIO
from pathlib import Path
import re
import numpy as np
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
DEMO_CSV_PATH = BASE_DIR / "data" / "mpesa_business_statement.csv"

DEFAULT_CATEGORY_RULES: dict[str, tuple[str, ...]] = {
    "Inventory/Suppliers": (
        "bidco",
        "pembe",
        "unga",
        "brookside",
        "kcc",
        "distributor",
        "wholesale",
        "supplier",
        "githurai",
        "wakulima",
        "stock",
    ),
    "Utilities & KPLC": ("kplc", "kenya power", "nairobi water", "water", "prepaid", "electricity"),
    "Rent": ("rent", "arcade", "management", "landlord", "lease"),
    "Staff/Wages": ("wage", "salary", "payroll", "cashier", "rider", "staff", "allowance"),
    "Airtime/Data": ("airtime", "safaricom", "bundles", "fibre", "fiber", "internet", "zuku"),
    "Fuliza/Loans": ("fuliza", "m-shwari", "kcb m-pesa", "loan", "hustler"),
    "Personal Drawings": ("owner", "drawing", "personal", "agent withdrawal", "atm"),
    "Bank Sweep": ("bank", "equity", "kcb", "ncba", "coop", "absa", "sweep"),
}

CHANNEL_OPTIONS = [
    "Buy Goods (Till)",
    "Paybill",
    "Pochi la Biashara",
    "Direct Send Money",
    "Withdrawal",
    "Bank Sweep",
]


def estimate_mpesa_fee(amount: float, tx_type: str, is_inflow: bool) -> float:
    """Estimate realistic Safaricom M-Pesa tariff fee in KES for outgoing transactions."""
    if is_inflow or amount <= 0:
        return 0.0

    t = tx_type.lower()
    if "withdrawal" in t:
        if amount <= 100:
            return 11.0
        if amount <= 2500:
            return 29.0
        if amount <= 5000:
            return 69.0
        if amount <= 10000:
            return 115.0
        if amount <= 20000:
            return 185.0
        if amount <= 35000:
            return 197.0
        return 309.0

    # Paybill / Send Money / Bank Sweep tiered tariff
    if amount <= 100:
        return 0.0
    if amount <= 500:
        return 7.0
    if amount <= 1000:
        return 13.0
    if amount <= 1500:
        return 23.0
    if amount <= 2500:
        return 33.0
    if amount <= 3500:
        return 53.0
    if amount <= 5000:
        return 57.0
    if amount <= 7500:
        return 78.0
    if amount <= 10000:
        return 90.0
    if amount <= 15000:
        return 100.0
    if amount <= 20000:
        return 105.0
    return 108.0


def categorize_transaction(
    details: str,
    tx_type: str,
    is_inflow: bool,
    custom_rules: dict[str, tuple[str, ...]] | None = None,
) -> str:
    """Assign an SME accounting category based on keyword rules."""
    if is_inflow:
        return "Customer Revenue"

    rules = custom_rules or DEFAULT_CATEGORY_RULES
    haystack = f"{details} {tx_type}".lower()
    for category, keywords in rules.items():
        if any(kw in haystack for kw in keywords):
            return category
    return "Uncategorized"


def infer_channel(details: str, is_inflow: bool) -> str:
    """Classify an M-Pesa statement row into a business payment channel."""
    text = str(details).lower()
    if not is_inflow:
        if "withdraw" in text or "agent" in text:
            return "Withdrawal"
        if "bank" in text or "sweep" in text or "equity" in text or "kcb" in text:
            return "Bank Sweep"
        if "paybill" in text or "kplc" in text or "water" in text or "utility" in text:
            return "Paybill"
        return "Direct Send Money"

    if "pochi" in text:
        return "Pochi la Biashara"
    if "paybill" in text:
        return "Paybill"
    if "till" in text or "buy goods" in text:
        return "Buy Goods (Till)"
    return "Direct Send Money"


def extract_counterparty(details: str) -> str:
    """Extract readable customer or supplier name from M-Pesa Details string."""
    raw = str(details).strip()
    # Handle structured demo strings like 'Buy Goods Till from 254712***841 - Amina Hassan'
    for marker in (" from ", " to ", " - "):
        if marker in raw:
            tail = raw.split(marker, 1)[1].strip()
            # Clean trailing parenthetical channel tags if present
            tail = re.sub(r"\s*\([^)]*\)\s*$", "", tail).strip()
            if tail:
                return tail[:48]
    cleaned = re.sub(r"\s*\([^)]*\)\s*$", "", raw).strip()
    return cleaned[:48] if cleaned else "Unknown Counterparty"


def _make_receipt(idx: int, rng: np.random.Generator) -> str:
    """Generate realistic 10-character Safaricom M-Pesa receipt codes like SJK48X9P2Q."""
    alphabet = list("23456789ABCDEFGHJKLMNPQRSTUVWXYZ")
    prefix = "SJL" if idx % 3 == 0 else ("SJK" if idx % 2 == 0 else "SLM")
    suffix = "".join(rng.choice(alphabet, size=7))
    return f"{prefix}{suffix}"


@st.cache_data
def generate_demo_mpesa_data(days: int = 90, seed: int = 2026) -> pd.DataFrame:
    """Generate 90 days of realistic Kenyan SME M-Pesa transactions with tariff fees."""
    rng = np.random.default_rng(seed)
    end_date = pd.Timestamp("2026-11-30")
    start_date = end_date - pd.Timedelta(days=days - 1)
    date_range = pd.date_range(start_date, end_date, freq="D")

    repeat_customers = [
        ("254712***841 - Amina Hassan", 1.15),
        ("254722***309 - Brian Otieno", 1.25),
        ("254701***514 - Mercy Wanjiku", 1.05),
        ("254733***192 - Daniel Kiprop", 1.35),
        ("254720***678 - Faith Muthoni", 0.95),
        ("254718***443 - Peter Njoroge", 1.40),
        ("254724***915 - Esther Akinyi", 1.10),
        ("254790***206 - Samuel Kamau", 1.20),
        ("254711***774 - Grace Chebet", 0.90),
        ("254728***530 - Kevin Mwangi", 1.30),
    ]
    walkin_counter = 1000

    suppliers = [
        ("Bidco Distributors Paybill 512400", "Paybill", "Inventory/Suppliers", (9500, 32000)),
        ("Pembe Flour Mills Wholesale", "Paybill", "Inventory/Suppliers", (7200, 24000)),
        ("Githurai Fresh Produce Supplier", "Direct Send Money", "Inventory/Suppliers", (3800, 12500)),
        ("Kamau Wholesale Stock", "Paybill", "Inventory/Suppliers", (5500, 18500)),
    ]

    events: list[tuple[pd.Timestamp, str, str, bool, float, str, float]] = []

    for day_idx, d in enumerate(date_range):
        # Healthy SME growth trend across 90 days + Friday/Saturday retail peak
        growth = 1.0 + 0.0055 * day_idx
        is_weekend_peak = d.dayofweek in (4, 5)
        n_inflows = int(rng.integers(5, 9) if is_weekend_peak else rng.integers(3, 6))

        # Peak trading hours weighted around 10am-1pm and 4pm-7pm
        hour_weights = np.array([
            0.02, 0.05, 0.09, 0.11, 0.11, 0.08, 0.06, 0.07, 0.11, 0.13, 0.10, 0.05, 0.02
        ])  # 07:00 to 19:00
        hour_weights = hour_weights / hour_weights.sum()

        for _ in range(n_inflows):
            hr = int(rng.choice(range(7, 20), p=hour_weights))
            minute = int(rng.integers(0, 60))
            sec = int(rng.integers(0, 60))
            ts = d + pd.Timedelta(hours=hr, minutes=minute, seconds=sec)

            # Channel mix: 48% Buy Goods Till, 24% Paybill, 16% Pochi la Biashara, 12% Direct Send Money
            ch_roll = rng.random()
            if ch_roll < 0.48:
                channel = "Buy Goods (Till)"
                lo, hi = 280, 3800
            elif ch_roll < 0.72:
                channel = "Paybill"
                lo, hi = 1800, 14500
            elif ch_roll < 0.88:
                channel = "Pochi la Biashara"
                lo, hi = 220, 2400
            else:
                channel = "Direct Send Money"
                lo, hi = 500, 5200

            if rng.random() < 0.50:
                cust, mult = repeat_customers[int(rng.integers(0, len(repeat_customers)))]
            else:
                walkin_counter += 1
                cust, mult = f"2547{int(rng.integers(10, 99))}***{walkin_counter % 1000:03d} - Walk-in #{walkin_counter}", 1.0

            amt = round(float(rng.uniform(lo, hi) * growth * mult / 10.0) * 10.0, 2)
            details = f"{channel} received from {cust}"
            events.append((ts, channel, details, True, amt, "Completed", 0.0))

        # Outflows: supplier restocks + recurring utilities/rent/staff/airtime + occasional small withdrawals
        if day_idx % 2 == 0:
            sup_name, sup_ch, _, (s_lo, s_hi) = suppliers[int(rng.integers(0, len(suppliers)))]
            ts_out = d + pd.Timedelta(hours=int(rng.integers(9, 17)), minutes=int(rng.integers(0, 60)))
            amt = round(float(rng.uniform(s_lo, s_hi) / 50.0) * 50.0, 2)
            fee = estimate_mpesa_fee(amt, sup_ch, False)
            events.append((ts_out, sup_ch, f"{sup_ch} to {sup_name}", False, amt, "Completed", fee))

        # Frequent small owner/petty-cash withdrawals (creates real Fee Optimization Flags!)
        if rng.random() < 0.42:
            ts_w = d + pd.Timedelta(hours=int(rng.integers(10, 18)), minutes=int(rng.integers(0, 60)))
            amt = round(float(rng.choice([800, 1200, 1500, 2000, 2200])), 2)
            fee = estimate_mpesa_fee(amt, "Withdrawal", False)
            events.append((ts_w, "Withdrawal", "Agent Withdrawal - Petty Cash / Owner Float", False, amt, "Completed", fee))

        # Monthly rent on the 3rd
        if d.day == 3:
            ts_r = d + pd.Timedelta(hours=10, minutes=15)
            amt = 48000.0
            fee = estimate_mpesa_fee(amt, "Paybill", False)
            events.append((ts_r, "Paybill", "Paybill Rent to Kasarani Arcade Management", False, amt, "Completed", fee))

        # Staff wages every 15th and 30th
        if d.day in (15, 28):
            for staff_name, wage in [("Grace Wanjiru - Cashier", 14500.0), ("Kevin Omondi - Rider", 11000.0)]:
                ts_s = d + pd.Timedelta(hours=17, minutes=int(rng.integers(5, 45)))
                fee = estimate_mpesa_fee(wage, "Direct Send Money", False)
                events.append((ts_s, "Direct Send Money", f"Staff Salary to {staff_name}", False, wage, "Completed", fee))

        # Weekly KPLC / Water / Fibre / Fuliza
        if d.dayofweek == 0:
            ts_u = d + pd.Timedelta(hours=11, minutes=20)
            amt = round(float(rng.uniform(2200, 4800) / 10.0) * 10.0, 2)
            fee = estimate_mpesa_fee(amt, "Paybill", False)
            events.append((ts_u, "Paybill", "Paybill 888880 to KPLC Prepaid Token", False, amt, "Completed", fee))

        if d.dayofweek == 2:
            ts_a = d + pd.Timedelta(hours=8, minutes=40)
            amt = 1500.0
            events.append((ts_a, "Paybill", "Safaricom Business Fibre & Airtime Bundle", False, amt, "Completed", 0.0))

        if d.day in (10, 22):
            ts_f = d + pd.Timedelta(hours=14, minutes=10)
            amt = round(float(rng.uniform(3500, 7500) / 10.0) * 10.0, 2)
            events.append((ts_f, "Paybill", "Fuliza M-Pesa Auto Repayment", False, amt, "Completed", 0.0))

    # Inject deliberate realistic anomalies for Tab 5 Anomaly Radar
    # 1. Duplicate outgoing payment within 5 minutes
    dup_ts1 = start_date + pd.Timedelta(days=44, hours=13, minutes=12)
    dup_ts2 = dup_ts1 + pd.Timedelta(minutes=4)
    for ts_dup in (dup_ts1, dup_ts2):
        events.append((ts_dup, "Paybill", "Paybill to Pembe Flour Mills Wholesale", False, 14500.0, "Completed", 100.0))

    # 2. Unusually large bulk bank sweep / equipment outflow (> 2.5 std)
    big_ts1 = start_date + pd.Timedelta(days=61, hours=15, minutes=30)
    events.append((big_ts1, "Bank Sweep", "Business Bank Sweep to KCB Merchant Account", False, 115000.0, "Completed", 108.0))
    big_ts2 = start_date + pd.Timedelta(days=78, hours=16, minutes=10)
    events.append((big_ts2, "Paybill", "Paybill Bulk Stock Order to Bidco Distributors", False, 98500.0, "Completed", 108.0))

    # 3. After-hours withdrawals (23:18 and 02:41)
    ah_ts1 = start_date + pd.Timedelta(days=33, hours=23, minutes=18)
    events.append((ah_ts1, "Withdrawal", "Agent Withdrawal - Late Night Till Cashout", False, 18000.0, "Completed", 185.0))
    ah_ts2 = start_date + pd.Timedelta(days=71, hours=2, minutes=41)
    events.append((ah_ts2, "Withdrawal", "Agent Withdrawal - Early Morning ATM Cashout", False, 12000.0, "Completed", 185.0))

    # Sort strictly chronologically and compute exact running balance + fees
    events.sort(key=lambda item: item[0])
    balance = 145000.0
    rows = []

    for idx, (ts, channel, details, is_inflow, amt, status, fee) in enumerate(events):
        # 2.5% random failed attempts on non-injected inflows
        if is_inflow and rng.random() < 0.025:
            status = "Failed"

        paid_in = amt if is_inflow else 0.0
        withdrawn = amt if not is_inflow else 0.0

        if status == "Completed":
            if is_inflow:
                balance = round(balance + paid_in, 2)
            else:
                if balance - withdrawn - fee < 8000:
                    continue
                balance = round(balance - withdrawn - fee, 2)

        category = categorize_transaction(details, channel, is_inflow)
        counterparty = extract_counterparty(details)
        rows.append({
            "Receipt No.": _make_receipt(idx, rng),
            "Completion Time": ts.strftime("%Y-%m-%d %H:%M:%S"),
            "Details": details,
            "Transaction Status": status,
            "Paid In": paid_in,
            "Withdrawn": withdrawn,
            "Fee": fee,
            "Balance": balance,
            "Transaction Type": channel,
            "Category": category,
            "Counterparty": counterparty,
        })

    df = pd.DataFrame(rows)
    df["Completion Time"] = pd.to_datetime(df["Completion Time"])
    df["Date"] = df["Completion Time"].dt.date
    df["Hour"] = df["Completion Time"].dt.hour
    df["Weekday"] = df["Completion Time"].dt.day_name()
    df["Net Cash Flow"] = df["Paid In"] - df["Withdrawn"] - df["Fee"]
    return df


def _resolve_column(columns: list[str], candidates: tuple[str, ...]) -> str | None:
    """Find first matching column name case-insensitively."""
    lower_map = {c.strip().lower(): c for c in columns}
    for cand in candidates:
        if cand.lower() in lower_map:
            return lower_map[cand.lower()]
    return None


@st.cache_data
def parse_uploaded_statement(
    raw_bytes: bytes,
    filename: str,
    custom_rules: dict[str, tuple[str, ...]] | None = None,
) -> pd.DataFrame:
    """Parse an uploaded CSV or Excel M-Pesa statement with resilient column mapping."""
    lower_name = filename.lower()
    if lower_name.endswith((".xlsx", ".xls")):
        raw = pd.read_excel(BytesIO(raw_bytes))
    else:
        raw = pd.read_csv(BytesIO(raw_bytes))

    cols = list(raw.columns)
    col_receipt = _resolve_column(cols, ("Receipt No.", "Receipt No", "Receipt", "Transaction ID", "Reference"))
    col_time = _resolve_column(cols, ("Completion Time", "Initiation Time", "Date", "Timestamp", "Time"))
    col_details = _resolve_column(cols, ("Details", "Description", "Narrative", "Particulars"))
    col_status = _resolve_column(cols, ("Transaction Status", "Status"))
    col_in = _resolve_column(cols, ("Paid In", "Credit", "Amount In", "Inflow"))
    col_out = _resolve_column(cols, ("Withdrawn", "Debit", "Paid Out", "Amount Out", "Outflow"))
    col_bal = _resolve_column(cols, ("Balance", "Running Balance"))
    col_fee = _resolve_column(cols, ("Fee", "Charges", "Transaction Fee", "M-Pesa Fee"))
    col_type = _resolve_column(cols, ("Transaction Type", "Channel", "Type"))

    missing = []
    if not col_time:
        missing.append("Completion Time")
    if not col_details:
        missing.append("Details")
    if not col_in and not col_out:
        missing.append("Paid In / Withdrawn")
    if missing:
        raise ValueError(f"Missing required statement columns: {', '.join(missing)}")

    df = pd.DataFrame()
    df["Receipt No."] = raw[col_receipt].astype(str) if col_receipt else [f"TX{1000+i}" for i in range(len(raw))]
    df["Completion Time"] = pd.to_datetime(raw[col_time], errors="coerce")
    df["Details"] = raw[col_details].fillna("").astype(str)
    df["Transaction Status"] = raw[col_status].fillna("Completed").astype(str) if col_status else "Completed"

    def _to_num(series: pd.Series | None) -> pd.Series:
        if series is None:
            return pd.Series(0.0, index=raw.index)
        cleaned = series.astype(str).str.replace(r"[,KESkes\s]", "", regex=True).replace({"": "0", "nan": "0"})
        return pd.to_numeric(cleaned, errors="coerce").fillna(0.0).abs()

    df["Paid In"] = _to_num(raw[col_in]) if col_in else 0.0
    df["Withdrawn"] = _to_num(raw[col_out]) if col_out else 0.0
    df["Balance"] = _to_num(raw[col_bal]) if col_bal else 0.0

    df = df.dropna(subset=["Completion Time"]).copy()

    if col_type:
        df["Transaction Type"] = raw.loc[df.index, col_type].fillna("").astype(str)
    else:
        df["Transaction Type"] = [
            infer_channel(det, pi > 0) for det, pi in zip(df["Details"], df["Paid In"])
        ]

    if col_fee:
        df["Fee"] = _to_num(raw.loc[df.index, col_fee])
    else:
        df["Fee"] = [
            estimate_mpesa_fee(wd, ch, pi > 0)
            for wd, ch, pi in zip(df["Withdrawn"], df["Transaction Type"], df["Paid In"])
        ]

    df["Category"] = [
        categorize_transaction(det, ch, pi > 0, custom_rules=custom_rules)
        for det, ch, pi in zip(df["Details"], df["Transaction Type"], df["Paid In"])
    ]
    df["Counterparty"] = df["Details"].apply(extract_counterparty)
    df["Date"] = df["Completion Time"].dt.date
    df["Hour"] = df["Completion Time"].dt.hour
    df["Weekday"] = df["Completion Time"].dt.day_name()
    df["Net Cash Flow"] = df["Paid In"] - df["Withdrawn"] - df["Fee"]
    return df.sort_values("Completion Time", ascending=True).reset_index(drop=True)
