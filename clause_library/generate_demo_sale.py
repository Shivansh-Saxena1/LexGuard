"""
LexGuard Demo Sale of Land Agreement Generator
Creates a realistic Indian sale of agricultural land agreement with 7 deliberately planted
flaws commonly found in Tier 2/3 Indian city contracts.

Planted Flaws:
1. NO jurisdiction clause (missing)
2. NO dispute resolution method (missing)
3. NO title verification requirement (HIGH_RISK_IF_MISSING)
4. NO encumbrance certificate requirement (HIGH_RISK_IF_MISSING)
5. Entire earnest money forfeited on buyer default regardless of reason (HIGH_RISK - against Section 74 ICA)
6. NO specific performance clause (HIGH_RISK_IF_MISSING - weak remedy under Specific Relief Act)
7. NO RERA compliance clause (HIGH_RISK_IF_MISSING for developer sales)
"""

import os
from fpdf import FPDF

# ---------------------------------------------------------------------------
# Contract text (plain-text version saved alongside PDF)
# ---------------------------------------------------------------------------

DEMO_SALE_DEED = """
AGREEMENT FOR SALE OF AGRICULTURAL LAND

This Agreement for Sale of Agricultural Land ("Agreement") is made and executed on this 5th day of February, 2026,

BETWEEN

Rajesh Agro Industries Private Limited, a company incorporated under the Companies Act, 2013, having its registered office at 78, Industrial Area, Phase I, Pithampur, District Dhar, Madhya Pradesh 454775, represented herein by its Authorized Signatory Shri Rajesh Mehta, Managing Director (hereinafter referred to as the "Seller" / "First Party", which expression shall, unless repugnant to the context, mean and include its successors and permitted assigns) of the ONE PART,

AND

Meena Devi, wife of Shri Harish Chandra, residing at Village Dewas, Tehsil & District Ujjain, Madhya Pradesh 456001 (hereinafter referred to as the "Buyer" / "Second Party", which expression shall, unless repugnant to the context, mean and include her heirs, executors, administrators, and permitted assigns) of the OTHER PART.

WHEREAS the Seller is the absolute owner and is in peaceful possession of the agricultural land more particularly described in Schedule I hereunder, having acquired the same by virtue of a registered sale deed dated 12 March 2020, registered as Document No. 456/2020 in the Office of the Sub-Registrar, Ujjain;

WHEREAS the Seller has represented that the said land is free from all encumbrances, liens, charges, and attachments and that the Seller has good, valid, and marketable title to the said land;

WHEREAS the Buyer has agreed to purchase the said agricultural land from the Seller on the terms and conditions hereinafter contained;

NOW, THEREFORE, in consideration of the mutual covenants and agreements herein contained, the parties hereby agree as follows:

1. DESCRIPTION OF THE SCHEDULE PROPERTY

1.1 The agricultural land which is the subject matter of this Agreement is more particularly described in Schedule I appended hereto and forms an integral part of this Agreement.

1.2 The total area of the Schedule Property is 2.5 acres (approximately 10,890 sq. meters) as per the revenue records of the Government of Madhya Pradesh.

1.3 The Schedule Property is currently agricultural land and is classified as such in the revenue records. The parties acknowledge that any change of land use shall be subject to applicable laws and regulations.

2. TOTAL CONSIDERATION

2.1 The total consideration for the sale of the Schedule Property is fixed at INR 25,00,000 (Rupees Twenty-Five Lakh Only).

2.2 The said consideration is inclusive of all amounts payable for the land and all rights attached thereto.

2.3 The consideration shall be paid by the Buyer to the Seller in the manner set out in Clause 3 hereof.

3. PAYMENT SCHEDULE

3.1 EARNEST MONEY: The Buyer has paid a sum of INR 5,00,000 (Rupees Five Lakh Only) as earnest money to the Seller at the time of execution of this Agreement, receipt of which the Seller hereby acknowledges.

3.2 The balance consideration of INR 20,00,000 (Rupees Twenty Lakh Only) shall be paid by the Buyer to the Seller at the time of execution and registration of the Sale Deed.

3.3 All payments shall be made by way of account payee cheque / demand draft / bank transfer drawn in favour of the Seller.

3.4 The Seller shall issue receipts for all payments received from the Buyer.

4. FORFEITURE OF EARNEST MONEY

4.1 If the Buyer fails or neglects to complete the purchase in accordance with the terms of this Agreement for any reason whatsoever, including but not limited to inability to arrange funds, change of mind, or any other cause, the entire earnest money of INR 5,00,000 deposited under Clause 3.1 shall stand absolutely forfeited by the Seller without any further notice or reference to the Buyer.

4.2 The forfeiture under Clause 4.1 shall be without prejudice to any other right or remedy that the Seller may have against the Buyer for breach of this Agreement.

4.3 The Buyer hereby waives any right to claim refund of the earnest money or any part thereof in the event of default on her part.

5. OBLIGATIONS OF THE SELLER

5.1 The Seller shall execute and register the Sale Deed in favour of the Buyer upon receipt of the full and final consideration as stipulated in Clause 2.

5.2 The Seller shall deliver vacant possession of the Schedule Property to the Buyer at the time of execution of the Sale Deed.

5.3 The Seller shall hand over all original title documents, revenue records, tax paid receipts, and other relevant documents pertaining to the Schedule Property to the Buyer at the time of execution of the Sale Deed.

5.4 The Seller shall pay all outstanding taxes, dues, and charges in respect of the Schedule Property up to the date of execution of the Sale Deed.

5.5 The Seller shall obtain all necessary consents, permissions, and No Objection Certificates required for the transfer of the Schedule Property, including but not limited to consent under the Madhya Pradesh Land Revenue Code, if applicable.

6. OBLIGATIONS OF THE BUYER

6.1 The Buyer shall pay the balance consideration in full on or before the date fixed for execution of the Sale Deed.

6.2 The Buyer shall bear the cost of stamp duty, registration charges, and all other expenses incidental to the execution and registration of the Sale Deed.

6.3 The Buyer shall be responsible for obtaining any permissions required for change of land use, if desired, after the execution of the Sale Deed.

7. TIME OF ESSENCE

7.1 Time shall be of the essence of this Agreement. The Buyer shall complete the purchase within a period of ninety (90) days from the date of this Agreement ("Completion Date").

7.2 If the Sale Deed is not executed and registered on or before the Completion Date, the Seller shall be entitled, at its sole option, to either extend the Completion Date by a further period of thirty (30) days or to treat this Agreement as cancelled and forfeit the earnest money in terms of Clause 4.

8. POSSESSION AND ENJOYMENT

8.1 The Seller shall be entitled to remain in possession and continue to enjoy the Schedule Property and receive all rents, profits, and income therefrom until the execution and registration of the Sale Deed and payment of full consideration.

8.2 The Buyer shall be entitled to peaceful possession and enjoyment of the Schedule Property only upon execution and registration of the Sale Deed and payment of the full consideration.

9. RISK AND INSURANCE

9.1 All risks in respect of the Schedule Property shall remain with the Seller until the execution and registration of the Sale Deed and delivery of possession to the Buyer.

9.2 The Seller shall keep the Schedule Property insured against fire and other risks until the Sale Deed is executed and registered.

10. COVENANTS BY THE SELLER

10.1 The Seller covenants with the Buyer that:
    (a) The Seller has good, valid, and marketable title to the Schedule Property free from all encumbrances;
    (b) The Schedule Property is not subject to any mortgage, charge, lien, or attachment;
    (c) There is no litigation, dispute, or claim pending or threatened in respect of the Schedule Property;
    (d) The Seller has not entered into any prior agreement for sale or arrangement with any third party in respect of the Schedule Property;
    (e) The Schedule Property is not subject to any acquisition proceedings under the Land Acquisition Act or any other law;
    (f) The Seller has the full right, power, and authority to sell and transfer the Schedule Property.

10.2 The Seller shall indemnify and keep the Buyer indemnified against all claims, demands, actions, losses, damages, costs, and expenses that the Buyer may incur or suffer by reason of any breach of the covenants contained in this Clause 10.

11. DEFAULT BY THE SELLER

11.1 If the Seller fails or refuses to execute and register the Sale Deed in favour of the Buyer after receipt of the full consideration, the Buyer shall be entitled to a refund of the earnest money along with interest at the rate of 18% per annum from the date of payment until the date of refund.

11.2 The remedy under Clause 11.1 shall be in addition to and not in derogation of any other right or remedy available to the Buyer under law.

12. MISCELLANEOUS

12.1 Severability. If any provision of this Agreement is found to be invalid or unenforceable by any court of competent jurisdiction, the remaining provisions shall continue in full force and effect.

12.2 Entire Agreement. This Agreement constitutes the entire agreement between the parties and supersedes all prior discussions, negotiations, and understandings relating to the subject matter hereof.

12.3 Amendments. No amendment or modification of this Agreement shall be valid unless in writing and signed by both parties.

12.4 Waiver. No failure or delay by either party in enforcing any provision of this Agreement shall constitute a waiver of that provision or any other provision.

12.5 Force Majeure. Neither party shall be liable for any failure to perform its obligations under this Agreement if such failure results from circumstances beyond the reasonable control of that party.

12.6 Counterparts. This Agreement may be executed in two or more counterparts, each of which shall be deemed an original.

12.7 Costs and Expenses. Each party shall bear its own costs and expenses in connection with the negotiation and execution of this Agreement, except as otherwise provided herein.

12.8 Survival. The covenants, representations, and indemnities contained in this Agreement shall survive the execution and registration of the Sale Deed.

IN WITNESS WHEREOF, the parties have set their respective hands on the date first mentioned above in the presence of the attesting witnesses.

FOR AND ON BEHALF OF RAJESH AGRO INDUSTRIES PRIVATE LIMITED

Authorized Signatory

Signature: _____________________
Name: Rajesh Mehta
Title: Managing Director
Date: 5 February 2026

BUYER (Second Party)

Signature: _____________________
Name: Meena Devi
Date: 5 February 2026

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

SCHEDULE I - Description of the Schedule Property

All that piece and parcel of agricultural land bearing Survey No. 45/2, situated at Village Dewas, Tehsil & District Ujjain, Madhya Pradesh, admeasuring 2.5 acres (approximately 10,890 sq. meters), bounded as follows:

NORTH: Land of Shri Mohan Lal
SOUTH: Village road
EAST: Land of Smt. Kamla Bai
WEST: Land of Shri Babulal

Together with all rights, easements, and appurtenances attached thereto or belonging thereto.
""".strip()


# Section heading set for robust matching
_SECTION_HEADS = {
    "1. DESCRIPTION OF THE SCHEDULE PROPERTY",
    "2. TOTAL CONSIDERATION",
    "3. PAYMENT SCHEDULE",
    "4. FORFEITURE OF EARNEST MONEY",
    "5. OBLIGATIONS OF THE SELLER",
    "6. OBLIGATIONS OF THE BUYER",
    "7. TIME OF ESSENCE",
    "8. POSSESSION AND ENJOYMENT",
    "9. RISK AND INSURANCE",
    "10. COVENANTS BY THE SELLER",
    "11. DEFAULT BY THE SELLER",
    "12. MISCELLANEOUS",
}

_BOLD_KEYWORDS = {
    "BETWEEN", "AND", "WHEREAS", "NOW, THEREFORE",
    "IN WITNESS WHEREOF",
    "FOR AND ON BEHALF OF RAJESH AGRO INDUSTRIES PRIVATE LIMITED",
    "BUYER (SECOND PARTY)",
    "WITNESS 1", "WITNESS 2",
    "SCHEDULE I - DESCRIPTION OF THE SCHEDULE PROPERTY",
}


class SaleDeedPDF(FPDF):
    """Custom PDF class with running header/footer."""

    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(
            0, 8,
            "Agreement for Sale of Agricultural Land - Rajesh Agro Industries Pvt Ltd & Meena Devi",
            align="C",
        )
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
        if stripped == "AGREEMENT FOR SALE OF AGRICULTURAL LAND":
            continue

        # ---- Section headings ----
        if stripped in _SECTION_HEADS:
            pdf.ln(2)
            pdf.set_font("Helvetica", "B", 11)
            pdf.multi_cell(w=0, h=6, text=stripped, new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 10)
            continue

        # ---- Bold keywords ----
        if stripped in _BOLD_KEYWORDS:
            pdf.ln(2)
            pdf.set_font("Helvetica", "B", 10)
            pdf.multi_cell(w=0, h=6, text=stripped, new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 10)
            continue

        # ---- Everything else: regular body text ----
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(w=0, h=5.5, text=stripped, new_x="LMARGIN", new_y="NEXT")


def generate_demo_sale():
    """Generate the demo sale deed PDF and TXT files."""
    output_dir = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs"
    )
    os.makedirs(output_dir, exist_ok=True)

    # --- Save plain text ---
    txt_path = os.path.join(output_dir, "demo_sale_deed.txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(DEMO_SALE_DEED)
    print(f"[OK] Text saved to {txt_path}")

    # --- Generate PDF ---
    pdf_path = os.path.join(output_dir, "demo_sale_deed.pdf")

    pdf = SaleDeedPDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # Title block
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(20, 20, 80)
    pdf.cell(0, 14, "AGREEMENT FOR SALE OF", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 14, "AGRICULTURAL LAND", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.set_draw_color(20, 20, 80)
    pdf.line(30, pdf.get_y(), 180, pdf.get_y())
    pdf.ln(8)

    # Body
    _render_text(pdf, DEMO_SALE_DEED)

    pdf.output(pdf_path)
    print(f"[OK] PDF saved to {pdf_path}")

    # --- Print planted flaws summary ---
    print()
    print("=" * 60)
    print("  7 PLANTED FLAWS in this Sale Agreement")
    print("=" * 60)
    flaws = [
        ("1", "NO jurisdiction clause", "MISSING",
         "No forum specified; creates litigation uncertainty"),
        ("2", "NO dispute resolution method", "MISSING",
         "No arbitration/mediation; forces civil court delays"),
        ("3", "NO title verification requirement", "HIGH_RISK_IF_MISSING",
         "Seller merely represents title; no independent verification"),
        ("4", "NO encumbrance certificate requirement", "HIGH_RISK_IF_MISSING",
         "No EC obtained; hidden mortgages/charges undetected"),
        ("5", "Entire earnest money forfeited on buyer default", "HIGH_RISK",
         "Clause 4.1: Full forfeiture violates Section 74 ICA"),
        ("6", "NO specific performance clause", "HIGH_RISK_IF_MISSING",
         "Buyer can only get refund + 18% interest; no right to compel sale"),
        ("7", "NO RERA compliance clause", "HIGH_RISK_IF_MISSING",
         "If seller is developer, RERA registration is mandatory"),
    ]
    for num, title, severity, detail in flaws:
        print(f"  {num}. {title} ({severity})")
        print(f"     -> {detail}")
    print("=" * 60)


if __name__ == "__main__":
    generate_demo_sale()
