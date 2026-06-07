"""
LexGuard Demo NDA Generator
Creates a realistic Indian NDA with 4 deliberately planted flaws for live demo.
Flaws:
1. 99-year confidentiality period
2. Missing liability cap
3. Pre-existing IP transfer
4. 5-year global non-compete
"""

import os

DEMO_NDA = """
NON-DISCLOSURE AGREEMENT

This Non-Disclosure Agreement ("Agreement") is entered into on this 15th day of May, 2026 ("Effective Date"),

BETWEEN

TechVista Solutions Private Limited, a company incorporated under the Companies Act, 2013, having its registered office at 42, Cyber City, Phase II, Gurugram, Haryana 122002 (hereinafter referred to as the "Disclosing Party" or "Company"),

AND

InnovateTech Labs Private Limited, a company incorporated under the Companies Act, 2013, having its registered office at 15, Tech Park, Whitefield, Bengaluru, Karnataka 560066 (hereinafter referred to as the "Receiving Party" or "Recipient").

WHEREAS the Disclosing Party possesses certain confidential and proprietary information relating to its business operations, technology, and intellectual property;

WHEREAS the Receiving Party desires to receive such confidential information solely for the purpose of evaluating a potential business collaboration between the parties (the "Purpose");

NOW, THEREFORE, in consideration of the mutual covenants and agreements herein contained, the parties agree as follows:

1. DEFINITIONS

1.1 "Confidential Information" shall mean all information, whether in written, oral, electronic, graphic, or any other form, disclosed by the Disclosing Party to the Receiving Party, including but not limited to: trade secrets, proprietary algorithms, source code, business plans, financial data, customer lists, pricing strategies, marketing strategies, product roadmaps, technical specifications, research data, and any other information that is designated as confidential or that reasonably ought to be treated as confidential given the nature of the information and circumstances of disclosure.

1.2 "Permitted Disclosees" shall mean the Receiving Party's employees, officers, directors, and professional advisors who have a genuine need to know the Confidential Information for the Purpose and who are bound by confidentiality obligations no less restrictive than those contained in this Agreement.

2. OBLIGATIONS OF RECEIVING PARTY

2.1 The Receiving Party shall maintain the confidentiality of all Confidential Information received from the Disclosing Party and shall not disclose such information to any third party without the prior written consent of the Disclosing Party, except as provided in this Agreement.

2.2 The Receiving Party shall use the Confidential Information solely for the Purpose and shall not use such information for any other purpose, including for the benefit of the Receiving Party's own business or any third party.

2.3 The Receiving Party shall restrict access to the Confidential Information to Permitted Disclosees and shall ensure that all such persons are aware of and comply with the confidentiality obligations under this Agreement. The Receiving Party shall be responsible for any breach of this Agreement by any Permitted Disclosee.

3. DURATION OF CONFIDENTIALITY OBLIGATIONS

3.1 The Receiving Party's obligations of confidentiality under this Agreement shall continue for a period of ninety-nine (99) years from the date of disclosure of the Confidential Information, regardless of the termination or expiration of this Agreement. The parties acknowledge that the nature of the Confidential Information, including trade secrets and proprietary technology, warrants this extended protection period.

4. EXCLUSIONS

4.1 The obligations under this Agreement shall not apply to information that: (a) was publicly known at the time of disclosure; (b) becomes publicly known through no fault of the Receiving Party; (c) was already in the Receiving Party's possession prior to disclosure by the Disclosing Party; (d) is independently developed by the Receiving Party without use of the Confidential Information; or (e) is rightfully obtained from a third party without restriction on disclosure.

5. INTELLECTUAL PROPERTY

5.1 All intellectual property, including but not limited to inventions, designs, data, processes, improvements, trade secrets, copyrights, patents, and trademark rights, whether created before or after the Effective Date, that relate in any way to the business, technology, or contemplated business of the Disclosing Party, shall be the sole and exclusive property of the Disclosing Party. The Receiving Party hereby irrevocably assigns and transfers to the Disclosing Party all right, title, and interest in any such intellectual property, including any pre-existing intellectual property of the Receiving Party that may relate to the Disclosing Party's business or technology.

5.2 Nothing in this Agreement shall be construed as granting any license or other right to the Receiving Party in or to any Confidential Information or intellectual property of the Disclosing Party, except as expressly set forth herein.

6. NON-COMPETE AND NON-SOLICITATION

6.1 The Receiving Party agrees that, for a period of five (5) years following the termination or expiration of this Agreement, it shall not, directly or indirectly, engage in any business activity that competes with the business of the Disclosing Party anywhere in the world. This restriction shall apply to all lines of business currently conducted or contemplated by the Disclosing Party, including but not limited to artificial intelligence, machine learning, cloud computing, and enterprise software solutions.

6.2 During the term of this Agreement and for a period of two (2) years following its termination, the Receiving Party shall not, directly or indirectly, solicit, induce, or attempt to induce any employee, contractor, or consultant of the Disclosing Party to leave their engagement with the Disclosing Party.

7. RETURN OF CONFIDENTIAL INFORMATION

7.1 Upon written request by the Disclosing Party, or upon termination of this Agreement, the Receiving Party shall promptly return or destroy all Confidential Information in its possession, including all copies, notes, and abstracts, and shall provide written certification of such destruction within fifteen (15) days.

8. REMEDIES

8.1 The Receiving Party acknowledges that any breach of this Agreement may cause irreparable harm to the Disclosing Party for which monetary damages alone would be inadequate. The Disclosing Party shall be entitled to seek injunctive relief and specific performance in addition to all other remedies available at law or in equity, without the requirement of posting any bond or other security.

8.2 The Receiving Party shall be liable for all losses, damages, costs, and expenses (including legal fees on a full indemnity basis) arising from any breach of this Agreement, without any limitation on the amount of such liability. The Receiving Party waives any right to claim that losses are too remote or were not foreseeable.

9. TERM AND TERMINATION

9.1 This Agreement shall commence on the Effective Date and shall continue for a period of five (5) years, unless earlier terminated by either party in accordance with this Agreement.

9.2 The Disclosing Party may terminate this Agreement at any time without cause by providing thirty (30) days' written notice to the Receiving Party.

10. MISCELLANEOUS

10.1 Governing Law. This Agreement shall be governed by and construed in accordance with the laws of India. The courts of New Delhi shall have exclusive jurisdiction over any disputes arising under this Agreement.

10.2 Severability. If any provision of this Agreement is found to be invalid or unenforceable, the remaining provisions shall continue in full force and effect.

10.3 Entire Agreement. This Agreement constitutes the entire agreement between the parties and supersedes all prior discussions, negotiations, and agreements relating to the subject matter hereof.

10.4 Amendments. No amendment or modification of this Agreement shall be valid unless in writing and signed by authorized representatives of both parties.

10.5 Waiver. No failure to enforce any provision of this Agreement shall constitute a waiver of that provision or any other provision.

10.6 Counterparts. This Agreement may be executed in counterparts, each of which shall be deemed an original.

IN WITNESS WHEREOF, the parties have executed this Agreement as of the Effective Date.

FOR AND ON BEHALF OF
TECHVISTA SOLUTIONS PRIVATE LIMITED

Signature: _____________________
Name: Rajesh Kumar
Title: Chief Executive Officer
Date: 15 May 2026

FOR AND ON BEHALF OF
INNOVATETECH LABS PRIVATE LIMITED

Signature: _____________________
Name: Priya Sharma
Title: Managing Director
Date: 15 May 2026
"""

def generate_demo_nda():
    """Save the demo NDA to a PDF file."""
    output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
    os.makedirs(output_dir, exist_ok=True)

    # Save as text file (will be used as a simulated PDF for testing)
    txt_path = os.path.join(output_dir, "demo_nda.txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(DEMO_NDA.strip())

    print(f"Demo NDA saved to {txt_path}")
    print("\n4 Planted Flaws:")
    print("1. 99-year confidentiality period (Section 3.1) - Unreasonable under Section 27 ICA")
    print("2. Missing limitation of liability (Section 8.2) - Exposes to unlimited damages under Section 73 ICA")
    print("3. Pre-existing IP transfer (Section 5.1) - Violates Section 19 Copyright Act")
    print("4. 5-year global non-compete (Section 6.1) - Unenforceable under Section 27 ICA")

    # Also create a PDF version using PyMuPDF
    try:
        import fitz
        pdf_path = os.path.join(output_dir, "demo_nda.pdf")
        doc = fitz.open()

        # Split text into pages (roughly 3000 chars per page)
        text = DEMO_NDA.strip()
        page_chunks = []
        words = text.split()
        current_page = ""
        for word in words:
            if len(current_page) + len(word) + 1 > 2800:
                page_chunks.append(current_page)
                current_page = word
            else:
                current_page += " " + word if current_page else word
        if current_page:
            page_chunks.append(current_page)

        for chunk in page_chunks:
            page = doc.new_page()
            text_rect = fitz.Rect(72, 72, page.rect.width - 72, page.rect.height - 72)
            page.insert_textbox(
                text_rect,
                chunk,
                fontsize=11,
                fontname="helv",
                align=0,
            )

        doc.save(pdf_path)
        doc.close()
        print(f"Demo NDA PDF saved to {pdf_path}")
    except ImportError:
        print("PyMuPDF not available for PDF generation. Text version saved.")


if __name__ == "__main__":
    generate_demo_nda()
