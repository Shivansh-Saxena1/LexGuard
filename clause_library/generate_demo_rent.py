"""
LexGuard Demo Rent Agreement Generator
Creates a realistic Indian residential rent agreement with 6 deliberately planted flaws
commonly found in Tier 2/3 Indian city contracts.

Planted Flaws:
1. NO jurisdiction clause (missing - critical for Tier 2/3)
2. NO dispute resolution method (missing - forces civil court)
3. Security deposit of 12 months rent (HIGH_RISK - violates most state rent control acts)
4. 3-year lock-in period (HIGH_RISK - unreasonable for residential rent)
5. NO registration clause (HIGH_RISK_IF_MISSING - rent >11 months must be registered)
6. Landlord can evict with 7 days notice (HIGH_RISK - one-sided, unreasonable)
"""

import os
from fpdf import FPDF

# ---------------------------------------------------------------------------
# Contract text (plain-text version saved alongside PDF)
# ---------------------------------------------------------------------------

DEMO_RENT_AGREEMENT = """
RESIDENTIAL RENT AGREEMENT

This Residential Rent Agreement ("Agreement") is made and executed on this 10th day of January, 2026,

BETWEEN

Suresh Kumar Sharma, son of Shri Rameshwar Sharma, residing at 45, Gandhi Nagar, Jabalpur, Madhya Pradesh 482001 (hereinafter referred to as the "Landlord" / "First Party", which expression shall, unless repugnant to the context, mean and include his heirs, executors, administrators, and assigns) of the ONE PART,

AND

Priya Patel, daughter of Shri Ramesh Patel, residing at 12, Nehru Colony, Jabalpur, Madhya Pradesh 482002 (hereinafter referred to as the "Tenant" / "Second Party", which expression shall, unless repugnant to the context, mean and include her heirs, executors, administrators, and permitted assigns) of the OTHER PART.

WHEREAS the Landlord is the absolute owner and is in peaceful possession of the residential premises described hereunder;

WHEREAS the Tenant has approached the Landlord with a request to let out the said premises on rent for residential purposes;

AND WHEREAS the Landlord has agreed to let out the said premises to the Tenant on the terms and conditions hereinafter contained;

NOW, THEREFORE, in consideration of the mutual covenants and agreements herein contained, the parties hereby agree as follows:

1. DESCRIPTION OF DEMISED PREMISES

1.1 The Landlord hereby agrees to let out and the Tenant hereby agrees to take on rent the residential premises situated at Flat No. 302, Shree Ganesh Apartments, Napier Town, Jabalpur, Madhya Pradesh 482005 (hereinafter referred to as the "Demised Premises"), comprising of two bedrooms, one hall, one kitchen, and two bathrooms, admeasuring approximately 850 sq. ft. built-up area, together with all fixtures, fittings, and amenities attached thereto.

1.2 The Demised Premises are currently in habitable condition and the Tenant has inspected the same and found it to be satisfactory before entering into this Agreement.

2. TERM OF LEASE

2.1 The term of this lease shall be for a period of three (3) years commencing from 15th January, 2026 ("Commencement Date") and expiring on 14th January, 2029 ("Expiry Date"), unless terminated earlier in accordance with the provisions of this Agreement.

2.2 LOCK-IN PERIOD: Both parties agree that this Agreement shall be subject to a lock-in period of three (3) years from the Commencement Date. During the said lock-in period, neither party shall be entitled to terminate this Agreement for any reason whatsoever. In the event the Tenant seeks to vacate the Demised Premises during the lock-in period, the Tenant shall be liable to pay rent for the entire remaining lock-in period as damages to the Landlord.

3. MONTHLY RENT

3.1 The Tenant shall pay a monthly rent of INR 8,000 (Rupees Eight Thousand Only) to the Landlord, payable in advance on or before the 5th day of each calendar month.

3.2 The rent shall be paid by way of bank transfer / UPI to the Landlord's bank account or by any other mode as mutually agreed between the parties.

3.3 In the event the rent is not paid within 5 (five) days of the due date, the Tenant shall be liable to pay a late payment charge of 2% (two percent) per month on the outstanding rent amount.

4. SECURITY DEPOSIT

4.1 The Tenant has deposited a sum of INR 96,000 (Rupees Ninety-Six Thousand Only) being equivalent to twelve (12) months' rent, as security deposit with the Landlord at the time of execution of this Agreement.

4.2 The security deposit shall be retained by the Landlord throughout the term of this Agreement and shall be refunded to the Tenant within thirty (30) days of the Tenant vacating the Demised Premises, after deducting any outstanding rent, arrears, damages to the premises, or any other amounts payable by the Tenant under this Agreement.

4.3 The security deposit shall not carry any interest and the Landlord shall not be liable to pay any interest on the said deposit.

4.4 The Landlord shall be entitled to adjust the security deposit against any dues, damages, or claims arising out of the Tenant's occupation of the Demised Premises.

5. USE OF PREMISES

5.1 The Demised Premises shall be used by the Tenant solely for residential purposes and for the occupation by the Tenant and her immediate family members.

5.2 The Tenant shall not use the Demised Premises for any commercial, business, or illegal activity, nor shall the premises be used for any purpose other than as a private residence.

5.3 The Tenant shall not sub-let, part with possession, or assign the Demised Premises or any part thereof to any third party without the prior written consent of the Landlord.

6. MAINTENANCE AND REPAIRS

6.1 The Landlord shall be responsible for structural repairs and maintenance of the Demised Premises including roof, walls, and external structure.

6.2 The Tenant shall be responsible for day-to-day maintenance and minor repairs including plumbing, electrical fixtures, whitewash, painting, and replacement of consumables at her own cost.

6.3 The Tenant shall keep the Demised Premises in clean and habitable condition and shall not cause any damage or defacement to the premises.

6.4 The Tenant shall bear the charges for electricity, water supply, gas, and any other utility consumed in the Demised Premises during the tenancy period.

7. ALTERATIONS AND ADDITIONS

7.1 The Tenant shall not make any structural alterations, additions, or modifications to the Demised Premises without the prior written consent of the Landlord.

7.2 Any alterations or additions made with the consent of the Landlord shall, at the option of the Landlord, either be removed by the Tenant at the time of vacating the premises or shall become the property of the Landlord without any compensation to the Tenant.

8. TERMINATION AND EVICTION

8.1 The Landlord shall be entitled to terminate this Agreement and require the Tenant to vacate the Demised Premises by providing a notice of seven (7) days in writing, in the event of:
    (a) Non-payment of rent for a consecutive period of two months;
    (b) Breach of any term or condition of this Agreement;
    (c) Use of the Demised Premises for illegal or unauthorized purposes;
    (d) Sub-letting or parting with possession without consent; or
    (e) If the Landlord bona fide requires the premises for his own use or for the use of his family members.

8.2 Upon expiry or earlier termination of this Agreement, the Tenant shall hand over peaceful and vacant possession of the Demised Premises to the Landlord in the same condition as it was received, reasonable wear and tear excepted.

8.3 If the Tenant fails to vacate the Demised Premises upon termination or expiry of this Agreement, the Tenant shall be liable to pay damages at the rate of twice the monthly rent for each month of overstay.

9. INSURANCE AND RISK

9.1 The Landlord shall not be liable for any loss, damage, or injury to the Tenant or any person lawfully on the premises or to any property belonging to the Tenant or others caused by fire, theft, act of God, or any other cause whatsoever.

9.2 The Tenant is advised to obtain appropriate insurance coverage for her personal belongings at her own cost.

10. GENERAL COVENANTS BY THE TENANT

10.1 The Tenant shall not do any act that may cause nuisance, annoyance, or disturbance to the neighbours or other occupants of the building.

10.2 The Tenant shall comply with all laws, rules, and regulations of the local municipality and housing society applicable to the Demised Premises.

10.3 The Tenant shall not keep any hazardous, inflammable, or dangerous goods or materials in the Demised Premises.

10.4 The Tenant shall permit the Landlord or his authorized representative to inspect the Demised Premises at reasonable times with prior intimation.

11. GENERAL COVENANTS BY THE LANDLORD

11.1 The Landlord shall ensure that the Tenant is able to peacefully enjoy and occupy the Demised Premises during the term of this Agreement without any interruption or disturbance from the Landlord or any person claiming through him.

11.2 The Landlord shall pay all existing taxes, levies, and charges imposed on the property by the local authority.

12. MISCELLANEOUS

12.1 Severability. If any provision of this Agreement is found to be invalid or unenforceable by any court of competent jurisdiction, the remaining provisions shall continue in full force and effect.

12.2 Entire Agreement. This Agreement constitutes the entire agreement between the parties and supersedes all prior discussions, negotiations, and understandings relating to the subject matter hereof.

12.3 Amendments. No amendment or modification of this Agreement shall be valid unless in writing and signed by both parties.

12.4 Waiver. No failure or delay by either party in enforcing any provision of this Agreement shall constitute a waiver of that provision or any other provision.

12.5 Force Majeure. Neither party shall be liable for any failure to perform its obligations under this Agreement if such failure results from circumstances beyond the reasonable control of that party, including but not limited to acts of God, war, civil unrest, or government action.

12.6 Counterparts. This Agreement may be executed in two or more counterparts, each of which shall be deemed an original and all of which together shall constitute one and the same instrument.

IN WITNESS WHEREOF, the parties have set their respective hands on the date first mentioned above in the presence of the attesting witnesses.

LANDLORD (First Party)

Signature: _____________________
Name: Suresh Kumar Sharma
Date: 10 January 2026

TENANT (Second Party)

Signature: _____________________
Name: Priya Patel
Date: 10 January 2026

WITNESS 1

Signature: _____________________
Name: _____________________
Address: _____________________
Date: _____________________

WITNESS 2

Signature: _____________________
Name: _____________________
Address: _____________________
Date: _____________________
""".strip()


# Section heading detection helper
_SECTION_HEADS = {
    "1. DESCRIPTION OF DEMISED PREMISES",
    "2. TERM OF LEASE",
    "3. MONTHLY RENT",
    "4. SECURITY DEPOSIT",
    "5. USE OF PREMISES",
    "6. MAINTENANCE AND REPAIRS",
    "7. ALTERATIONS AND ADDITIONS",
    "8. TERMINATION AND EVICTION",
    "9. INSURANCE AND RISK",
    "10. GENERAL COVENANTS BY THE TENANT",
    "11. GENERAL COVENANTS BY THE LANDLORD",
    "12. MISCELLANEOUS",
}

_BOLD_KEYWORDS = {
    "BETWEEN", "AND", "WHEREAS", "NOW, THEREFORE",
    "IN WITNESS WHEREOF",
    "LANDLORD (FIRST PARTY)", "TENANT (SECOND PARTY)",
    "WITNESS 1", "WITNESS 2",
}


class RentAgreementPDF(FPDF):
    """Custom PDF class with running header/footer."""

    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, "Residential Rent Agreement - Suresh Kumar Sharma & Priya Patel", align="C")
        self.ln(4)
        self.set_draw_color(180, 180, 180)
        self.line(15, self.get_y(), 195, self.get_y())
        self.ln(6)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")


def _render_text(pdf: FPDF, text: str) -> None:
    """Render agreement text into the PDF with minimal, robust formatting."""
    pdf.set_text_color(30, 30, 30)

    for raw_line in text.split("\n"):
        line = raw_line.rstrip()
        stripped = line.strip()

        # Blank line -> vertical spacing
        if not stripped:
            pdf.ln(3)
            continue

        # Skip the duplicate title (we draw it separately)
        if stripped == "RESIDENTIAL RENT AGREEMENT":
            continue

        # ---- Section headings (e.g. "1. DESCRIPTION OF DEMISED PREMISES") ----
        if stripped in _SECTION_HEADS:
            pdf.ln(2)
            pdf.set_font("Helvetica", "B", 11)
            pdf.multi_cell(w=0, h=6, text=stripped, new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 10)
            continue

        # ---- Bold keywords (BETWEEN, AND, WHEREAS …) ----
        if stripped in _BOLD_KEYWORDS:
            pdf.ln(2)
            pdf.set_font("Helvetica", "B", 10)
            pdf.multi_cell(w=0, h=6, text=stripped, new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 10)
            continue

        # ---- Everything else: regular body text ----
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(w=0, h=5.5, text=stripped, new_x="LMARGIN", new_y="NEXT")


def generate_demo_rent():
    """Generate the demo rent agreement PDF and TXT files."""
    output_dir = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs"
    )
    os.makedirs(output_dir, exist_ok=True)

    # --- Save plain text ---
    txt_path = os.path.join(output_dir, "demo_rent_agreement.txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(DEMO_RENT_AGREEMENT)
    print(f"[OK] Text saved to {txt_path}")

    # --- Generate PDF ---
    pdf_path = os.path.join(output_dir, "demo_rent_agreement.pdf")

    pdf = RentAgreementPDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # Title block
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(20, 20, 80)
    pdf.cell(0, 14, "RESIDENTIAL RENT AGREEMENT", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.set_draw_color(20, 20, 80)
    pdf.line(30, pdf.get_y(), 180, pdf.get_y())
    pdf.ln(8)

    # Body
    _render_text(pdf, DEMO_RENT_AGREEMENT)

    pdf.output(pdf_path)
    print(f"[OK] PDF saved to {pdf_path}")

    # --- Print planted flaws summary ---
    print()
    print("=" * 60)
    print("  6 PLANTED FLAWS in this Rent Agreement")
    print("=" * 60)
    flaws = [
        ("1", "NO jurisdiction clause", "MISSING",
         "Critical for Tier 2/3; without it, forum-shopping risk"),
        ("2", "NO dispute resolution method", "MISSING",
         "Forces parties to civil court; no arbitration/mediation path"),
        ("3", "Security deposit = 12 months rent", "HIGH_RISK",
         "Sec 4.1: INR 96,000 for INR 8,000/mo; violates state rent control acts"),
        ("4", "3-year lock-in period", "HIGH_RISK",
         "Sec 2.2: Unreasonable for residential rent; one-sided"),
        ("5", "NO registration clause", "HIGH_RISK_IF_MISSING",
         "Lease >11 months must be registered under Registration Act 1908"),
        ("6", "Landlord can evict with 7 days notice", "HIGH_RISK",
         "Sec 8.1: Extremely short, one-sided; violates natural justice"),
    ]
    for num, title, severity, detail in flaws:
        print(f"  {num}. {title} ({severity})")
        print(f"     -> {detail}")
    print("=" * 60)


if __name__ == "__main__":
    generate_demo_rent()
