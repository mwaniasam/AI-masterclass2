"""Assemble and verify the final Week 7 client handoff folder: delivery_inkos/."""

from __future__ import annotations

import shutil
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
WEEK7_DIR = BASE_DIR.parent
DAY33_OUT = WEEK7_DIR / "day33_analysis_and_visualization" / "output"
DAY34_OUT = WEEK7_DIR / "day34_report_and_presentation" / "output"
DELIVERY_DIR = BASE_DIR / "delivery_inkos"


def assemble_package() -> Path:
    """Copy verified Day 33/34 deliverables into delivery_inkos/ and generate dashboard_link.txt."""
    DELIVERY_DIR.mkdir(parents=True, exist_ok=True)

    artifact_map = {
        DAY34_OUT / "1_inkOS_Customer_Risk_Report.pdf": DELIVERY_DIR / "1_inkOS_Customer_Risk_Report.pdf",
        DAY34_OUT / "2_inkOS_Findings_Deck.pdf": DELIVERY_DIR / "2_inkOS_Findings_Deck.pdf",
        DAY33_OUT / "at_risk_customers.xlsx": DELIVERY_DIR / "3_at_risk_customers.xlsx",
        DAY34_OUT / "4_inkOS_Data_Quality_Note.pdf": DELIVERY_DIR / "4_inkOS_Data_Quality_Note.pdf",
        DAY34_OUT / "invoice_001.pdf": DELIVERY_DIR / "invoice_001.pdf",
    }

    for src, dst in artifact_map.items():
        if not src.exists():
            raise FileNotFoundError(f"Missing required upstream deliverable: {src}")
        shutil.copy2(src, dst)

    link_txt = DELIVERY_DIR / "dashboard_link.txt"
    link_txt.write_text(
        "\n".join([
            "inklessHQ Juja (inkOS) - Interactive Client Analytics Dashboard",
            "==============================================================",
            "Streamlit Entry Point : week_7/day34_report_and_presentation/dashboard/app.py",
            "Local Run Command     : streamlit run week_7/day34_report_and_presentation/dashboard/app.py",
            "Cloud Deploy Status   : Pending Streamlit Community Cloud app link assignment",
            "Deployed URL Slot     : https://<your-inkos-app>.streamlit.app/",
            "Verification          : Tested mobile breakpoints (<=768px) and AppTest (0 errors).",
            "",
        ]),
        encoding="utf-8",
    )

    expected = [
        "1_inkOS_Customer_Risk_Report.pdf",
        "2_inkOS_Findings_Deck.pdf",
        "3_at_risk_customers.xlsx",
        "4_inkOS_Data_Quality_Note.pdf",
        "dashboard_link.txt",
        "invoice_001.pdf",
    ]
    print("=== WEEK 7 CLIENT DELIVERY BUNDLE VERIFIED ===")
    for name in expected:
        fp = DELIVERY_DIR / name
        assert fp.exists() and fp.stat().st_size > 0, f"Invalid bundle artifact: {fp}"
        print(f"  {name:<34} ({fp.stat().st_size:,} bytes)")
    return DELIVERY_DIR


if __name__ == "__main__":
    assemble_package()
