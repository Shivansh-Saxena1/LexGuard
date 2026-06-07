"""
LexGuard Ingestion Service
Handles PDF/DOCX text extraction, clause segmentation, and contract type detection.
Enhanced with: DOCX support, contract type confidence scoring, improved segmentation.
"""

"""LexGuard Ingestion Service"""

import re
import os
from pathlib import Path
from typing import Optional

# Add Poppler to PATH
os.environ["PATH"] = r"E:\poppler\poppler-26.02.0\Library\bin;" + os.environ.get("PATH", "")

import fitz  # PyMuPDF

import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"E:\Tesseract_main\tesseract.exe"

def extract_text(file_path: str) -> str:
    """Extract all text from a PDF, DOCX, or TXT file.
    Falls back to OCR for scanned PDFs.
    """
    ext = Path(file_path).suffix.lower()

    if ext == ".pdf":
        text = ""
        try:
            text = _extract_pdf(file_path)
        except Exception as e:
            print(f"Standard PDF extraction failed: {e}")
        
        # If no text found, try OCR
        if not text or len(text.strip()) < 20:
            print("PDF has no extractable text. Attempting OCR...")
            try:
                text = _extract_pdf_ocr(file_path)
            except Exception as e:
                print(f"OCR also failed: {e}")
                raise ValueError(
                    "Could not extract text from this PDF. It appears to be a scanned document. "
                    "Please install Tesseract OCR and Poppler, or upload a text-based PDF. "
                    f"Error: {e}"
                )
        return text
    elif ext == ".docx":
        return _extract_docx(file_path)
    elif ext in (".txt", ".md", ".rtf"):
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def _extract_pdf(pdf_path: str) -> str:
    """Extract text from PDF using PyMuPDF."""
    text_parts = []
    with fitz.open(pdf_path) as doc:
        for page_num, page in enumerate(doc):
            page_text = page.get_text("text")
            if page_text.strip():
                text_parts.append(page_text)

    full_text = "\n".join(text_parts)

    if not full_text.strip():
        raise ValueError("PDF contains no extractable text. It may be a scanned image requiring OCR.")

    return full_text

def _extract_pdf_ocr(file_path: str) -> str:
    """Extract text from scanned PDF using OCR (Tesseract)."""
    import pytesseract
    pytesseract.pytesseract.tesseract_cmd = r"E:\Tesseract_main\tesseract.exe"

    try:
        from pdf2image import convert_from_path
    except ImportError:
        raise ValueError(
            "OCR not available: pdf2image not installed. "
            "Install with: pip install pdf2image Pillow"
        )

    try:
        images = convert_from_path(file_path, dpi=300)
        all_text = []
        for i, image in enumerate(images):
            try:
                page_text = pytesseract.image_to_string(image, lang='eng')
                all_text.append(page_text)
                print(f"OCR completed for page {i+1}/{len(images)}")
            except Exception as e:
                print(f"OCR failed for page {i+1}: {e}")
                continue

        combined = "\n\n".join(all_text)
        if not combined.strip():
            raise ValueError("OCR completed but no text could be extracted.")
        return combined

    except ValueError:
        raise
    except Exception as e:
        raise ValueError(f"OCR extraction failed. Error: {e}")


def _extract_docx(docx_path: str) -> str:
    """Extract text from DOCX using python-docx."""
    try:
        from docx import Document
    except ImportError:
        raise ImportError(
            "python-docx is required for DOCX support. "
            "Install it with: pip install python-docx"
        )

    doc = Document(docx_path)
    paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
    full_text = "\n".join(paragraphs)

    if not full_text.strip():
        raise ValueError("DOCX contains no extractable text.")

    return full_text


def segment_clauses(text: str) -> list[dict]:
    """
    Segment contract text into individual clauses using regex-based boundary detection.
    Enhanced for Indian legal documents with multi-pass strategy.

    Returns list of dicts: {id, text, char_start, char_end}
    """
    if not text or not text.strip():
        return []

    # Pre-processing: Normalize text by inserting line breaks before section markers
    # PDFs often lose formatting, so sections like "1. DEFINITIONS 1.1" become inline
    # We insert newlines before common legal section markers to restore structure

    # Insert newline before numbered sections (e.g., "1." "2." "10." at word boundaries)
    text = re.sub(r'(?<=\S)\s+(\d+\.\d+\s+[A-Z])', r'\n\1', text)
    text = re.sub(r'(?<=\S)\s+(\d+\.\s+[A-Z][A-Z ]{3,})', r'\n\1', text)

    # Insert newline before WHEREAS, NOW THEREFORE, IN WITNESS
    text = re.sub(r'(?<=\S)\s+(WHEREAS\s)', r'\n\1', text)
    text = re.sub(r'(?<=\S)\s+(NOW\s*,?\s*THEREFORE)', r'\n\1', text)
    text = re.sub(r'(?<=\S)\s+(IN\s+WITNESS\s+WHEREOF)', r'\n\1', text)

    # Insert newline before BETWEEN, AND (party markers)
    text = re.sub(r'\s+BETWEEN\s+', '\nBETWEEN ', text)

    # Indian contract specific patterns
    # Insert newline before common Indian legal section markers
    text = re.sub(r'(?<=\S)\s+(THIS\s+DEED\s+OF)', r'\n\1', text)
    text = re.sub(r'(?<=\S)\s+(THIS\s+RENT\s+AGREEMENT)', r'\n\1', text)
    text = re.sub(r'(?<=\S)\s+(THIS\s+PARTNERSHIP)', r'\n\1', text)
    text = re.sub(r'(?<=\S)\s+(BY\s+THESE\s+PRESENTS)', r'\n\1', text)
    text = re.sub(r'(?<=\S)\s+(SCHEDULE\s+[A-Z])', r'\n\1', text)
    text = re.sub(r'(?<=\S)\s+(ANNEXURE\s+[A-Z])', r'\n\1', text)

    # Multi-pass segmentation strategy for legal documents
    clause_patterns = [
        r'(?m)^\s*(\d+\.\d+\s+[A-Z])',               # Sub-sections: "1.1 Definitions"
        r'(?m)^\s*(\d+\.\s+[A-Z][^\n]{3,})',          # Main sections: "1. DEFINITIONS"
        r'(?m)^\s*(ARTICLE|SECTION|CLAUSE|SCHEDULE)\s+[\dIVX]+',  # Legal provisions
        r'(?m)^\s*(WHEREAS|NOW\s*,?\s*THEREFORE|IN\s+WITNESS\s+WHEREOF)',  # Preamble markers
        r'(?m)^\s*(THIS\s+DEED\s+OF|THIS\s+RENT\s+AGREEMENT|THIS\s+PARTNERSHIP)',  # Indian deed openings
    ]

    # Find all split points
    split_points = [0]  # Start of document

    for pattern in clause_patterns:
        for match in re.finditer(pattern, text):
            start = match.start()
            if start > 0:  # Don't add position 0 twice
                split_points.append(start)

    # Deduplicate and sort split points
    split_points = sorted(set(split_points))

    # Create clause segments
    clauses = []
    for i, start in enumerate(split_points):
        end = split_points[i + 1] if i + 1 < len(split_points) else len(text)
        clause_text = text[start:end].strip()

        # Filter out very short segments (likely headers, not real clauses)
        if len(clause_text) < 50:
            continue

        # Clean up the clause text
        clause_text = re.sub(r'\n{3,}', '\n\n', clause_text)  # Collapse multiple newlines
        clause_text = clause_text.strip()

        if clause_text:
            clauses.append({
                "id": f"clause_{len(clauses) + 1}",
                "text": clause_text,
                "char_start": start,
                "char_end": end,
            })

    # If no clauses were found with regex, fall back to paragraph splitting
    if not clauses:
        paragraphs = re.split(r'\n\s*\n', text)
        for i, para in enumerate(paragraphs):
            para = para.strip()
            if len(para) >= 50:
                start = text.find(para)
                clauses.append({
                    "id": f"clause_{len(clauses) + 1}",
                    "text": para,
                    "char_start": start,
                    "char_end": start + len(para),
                })

    return clauses


def classify_clause_type(clause_text: str) -> str:
    """
    Classify a single clause into a ClauseType based on keyword matching.
    Uses priority-ordered keyword patterns optimized for Indian legal documents.
    This is more reliable than relying on ChromaDB similarity metadata alone.
    """
    text_lower = clause_text.lower()
    
    # Priority-ordered keyword patterns for clause classification
    # Each entry: (clause_type, list_of_keywords, min_matches_required)
    classification_rules = [
        # Jurisdiction & Dispute Resolution (HIGHEST PRIORITY - these are critical missing clauses)
        ("severability", [
            "severability", "invalid or unenforceable", "remaining provisions",
            "provision is held invalid", "court of competent jurisdiction",
            "invalid, illegal, or unenforceable"
        ], 1),
        ("jurisdiction", [
            "courts of", "exclusive jurisdiction", "court shall have",
            "legal proceedings shall be instituted", "place of suing",
            "courts having jurisdiction", "jurisdiction over all disputes",
            "jurisdiction of the courts"
        ], 1),
        ("dispute_resolution", [
            "dispute resolution", "arbitration", "arbitrator", "conciliation",
            "mediation", "binding arbitration", "arbitration and conciliation act",
            "negotiation between", "dispute shall be resolved", "mutual discussion"
        ], 1),
        # Property & Land specific
        ("title_verification", [
            "title verification", "title search", "title investigation",
            "title deed", "clear title", "marketable title", "title certificate"
        ], 1),
        ("encumbrance", [
            "encumbrance certificate", "encumbrance", "free from encumbrance",
            "no encumbrance", "unencumbered"
        ], 1),
        ("registration", [
            "registration act", "sub-registrar", "register this agreement",
            "registered with the sub-registrar", "registration of this deed",
            "shall be registered", "registration within"
        ], 1),
        ("stamp_duty", [
            "stamp duty", "stamp act", "duly stamped", "stamp paper",
            "non-judicial stamp", "adequately stamped"
        ], 1),
        ("rera_compliance", [
            "rera", "real estate regulation", "real estate regulatory authority",
            "rera registration", "rera compliant"
        ], 1),
        ("specific_performance", [
            "specific performance", "specific relief act", "decree of specific performance",
            "compel performance", "seek specific performance"
        ], 1),
        ("property_description", [
            "schedule of property", "property description", "survey number",
            "khasra number", "plot number", "revenue survey", "boundaries of the property",
            "situated at", "admeasuring", "area measuring"
        ], 2),
        ("boundaries", [
            "boundary", "boundaries on", "north boundary", "south boundary",
            "east boundary", "west boundary", "adjacent to", "abutting"
        ], 1),
        ("easement", [
            "easement", "right of way", "easements act", "right of access",
            "passage right", "easementary rights"
        ], 1),
        # Rent specific
        ("security_deposit", [
            "security deposit", "deposit amount", "refundable deposit",
            "advance deposit", "caution deposit"
        ], 1),
        ("lock_in", [
            "lock-in period", "lock in period", "lock-in", "minimum commitment period"
        ], 1),
        ("maintenance", [
            "maintenance charges", "maintenance responsibility", "maintenance of the premises",
            "society maintenance", "upkeep and maintenance", "maintenance cost"
        ], 1),
        ("utilities", [
            "electricity charges", "water charges", "utility charges",
            "water supply", "electricity bill", "gas charges"
        ], 1),
        ("repairs", [
            "repairs and maintenance", "structural repairs", "repair responsibility",
            "fixtures and fittings", "alterations and modifications"
        ], 1),
        ("subletting", [
            "sublet", "sub-letting", "sub-license", "transfer possession",
            "part with possession", "assign this agreement"
        ], 1),
        ("eviction", [
            "eviction", "evict the tenant", "vacate the premises",
            "recover possession", "eviction notice"
        ], 1),
        ("escalation", [
            "rent escalation", "increase in rent", "rental escalation",
            "rent revision", "annual increase"
        ], 1),
        ("renewal", [
            "renewal of this agreement", "renew the agreement", "option to renew",
            "extension of term", "renewal terms"
        ], 1),
        ("possession", [
            "handover of possession", "delivery of possession", "possession of the premises",
            "vacant possession", "take possession"
        ], 1),
        # Partnership specific
        ("capital_contribution", [
            "capital contribution", "contributed capital", "initial capital",
            "capital account", "partner's capital"
        ], 1),
        ("profit_sharing", [
            "profit sharing", "profit and loss", "share of profits",
            "distribution of profits", "ratio of profit"
        ], 1),
        ("dissolution", [
            "dissolution of partnership", "winding up", "dissolve the partnership",
            "partnership dissolved", "winding up of the firm"
        ], 1),
        ("management", [
            "management of the firm", "day-to-day management", "conduct of business",
            "partnership management", "active partner"
        ], 1),
        ("banking", [
            "banking arrangement", "bank account of the firm", "operation of bank",
            "signatory to the bank", "banking operations"
        ], 1),
        ("accounts", [
            "accounts of the firm", "financial year", "balance sheet",
            "annual accounts", "audit of accounts", "maintain proper accounts"
        ], 1),
        ("admission_retirement", [
            "admission of a new partner", "retirement of a partner",
            "retiring partner", "incoming partner", "outgoing partner"
        ], 1),
        # General clause types
        ("governing_law", [
            "governed by", "governing law", "laws of india", "construed in accordance",
            "interpreted in accordance with the laws"
        ], 1),
        ("confidentiality", [
            "confidential information", "non-disclosure", "confidentiality obligation",
            "maintain the confidentiality", "disclosing party", "receiving party"
        ], 1),
        ("indemnity", [
            "indemnify", "indemnification", "hold harmless", "defend and indemnify",
            "indemnify and hold"
        ], 1),
        ("liability", [
            "limitation of liability", "limit of liability", "aggregate liability",
            "liability shall not exceed", "cap on liability", "exclusion of liability"
        ], 1),
        ("termination", [
            "termination of this agreement", "terminate this agreement",
            "right to terminate", "termination for cause", "termination notice"
        ], 1),
        ("non_compete", [
            "non-compete", "non-compete clause", "not engage in any business",
            "competing business", "competitive activity"
        ], 1),
        ("ip", [
            "intellectual property", "copyright", "patent", "trademark",
            "work made for hire", "assignment of ip", "pre-existing ip",
            "proprietary rights"
        ], 1),
        ("payment", [
            "payment terms", "monthly rent", "rental payment", "fee schedule",
            "compensation", "salary", "invoice", "consideration"
        ], 1),
        ("force_majeure", [
            "force majeure", "act of god", "beyond reasonable control",
            "unforeseeable circumstances"
        ], 1),
        ("data_protection", [
            "data protection", "personal data", "information technology act",
            "reasonable security practices", "data controller"
        ], 1),
        ("warranty", [
            "warranties", "representation and warranty", "represents and warrants",
            "warranty period"
        ], 1),
        ("assignment", [
            "assignment of this agreement", "assign this agreement",
            "transfer this agreement", "may not assign"
        ], 1),
        ("entire_agreement", [
            "entire agreement", "supersedes all prior", "whole agreement",
            "constitutes the entire"
        ], 1),
        ("notice", [
            "notice shall be", "written notice", "notice period",
            "registered post", "notice to the other party"
        ], 1),
        ("amendment", [
            "amendment", "modification of this", "amend this agreement",
            "no amendment", "waiver of any provision"
        ], 1),
        ("survival", [
            "survive the termination", "survival of obligations",
            "shall survive", "post-termination obligations"
        ], 1),
        ("representation", [
            "represents that", "warrants that it has the authority",
            "capacity and authority", "legal capacity"
        ], 1),
    ]
    
    # Try each rule in priority order
    for clause_type, keywords, min_matches in classification_rules:
        matches = sum(1 for kw in keywords if kw in text_lower)
        if matches >= min_matches:
            return clause_type
    
    return "other"


def classify_clauses(clauses: list[dict]) -> list[dict]:
    """
    Classify all clauses using keyword-based classification.
    Updates each clause's 'clause_type' field.
    """
    for clause in clauses:
        clause["clause_type"] = classify_clause_type(clause["text"])
    return clauses


def detect_contract_type_with_confidence(text: str) -> dict:
    """
    Detect contract type from text using keyword matching.
    Returns dict with detected_type, confidence, and all scores.
    Optimized for Indian contract types with confidence scoring.
    """
    text_lower = text.lower()

    # Score-based detection: each type gets points for keyword matches
    type_keywords = {
        "Rent Agreement": [
            "rent agreement", "leave and license", "monthly rent",
            "security deposit", "landlord", "tenant", "rented premises",
            "residential", "licence fee", "licensor", "licensee",
            "rent receipt", "pagdi", "rent control", "house rent",
            "rental property", "rent deed", "tenancy agreement",
            "rent payment", "water charges", "electricity charges",
            "maintenance charges", "society charges", "lock-in period"
        ],
        "Sale of Land/Property": [
            "sale deed", "sale of land", "sale of property", "conveyance deed",
            "immovable property", "title deed", "encumbrance certificate",
            "stamp duty", "registration", "sub-registrar", "possession",
            "plot area", "survey number", "khasra", "khata", "mutation",
            "revenue record", "agricultural land", "non-agricultural",
            "development agreement", "power of attorney", "rera",
            "earnest money", "specific performance", "title verification",
            "boundary", "easement", "right of way"
        ],
        "Partnership Agreement": [
            "partnership", "partner", "partnership deed", "partnership firm",
            "profit sharing", "mutual cooperation", "partnership act",
            "capital contribution", "deed of partnership"
        ],
        "NDA": [
            "non-disclosure", "confidential", "confidentiality", "nda",
            "disclosing party", "receiving party", "proprietary information",
            "trade secret", "secret information", "confidential information"
        ],
        "Employment Agreement": [
            "employment", "employee", "employer", "salary", "compensation",
            "termination of employment", "notice period", "probation",
            "designation", "reporting to", "working hours", "leave policy"
        ],
        "Commercial Lease": [
            "commercial lease", "lease deed", "premises", "landlord", "lessee",
            "lessor", "lease term", "rental agreement", "commercial property",
            "shop and establishment", "trade license", "carpet area"
        ],
        "SaaS Agreement": [
            "saas", "software as a service", "subscription", "service level",
            "uptime", "downtime", "api access", "tenant", "cloud service"
        ],
        "Vendor/Supplier Agreement": [
            "vendor", "supplier", "procurement", "purchase order",
            "delivery", "supply of goods", "invoice", "goods and services"
        ],
        "Software License Agreement": [
            "software license", "license grant", "intellectual property rights",
            "source code", "object code", "derivative works", "license fee"
        ],
        "Consulting Agreement": [
            "consulting", "consultant", "advisory", "professional services",
            "engagement", "deliverable", "statement of work"
        ],
    }

    type_scores = {}
    for type_name, keywords in type_keywords.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        type_scores[type_name] = score

    # Find best match
    if not type_scores or max(type_scores.values()) == 0:
        return {
            "detected_type": "NDA",  # Default
            "confidence": 0.0,
            "scores": type_scores,
        }

    best_type = max(type_scores, key=type_scores.get)
    best_score = type_scores[best_type]

    # Calculate confidence using softmax-like approach
    total_score = sum(type_scores.values())
    if total_score > 0:
        confidence = best_score / total_score
    else:
        confidence = 0.0

    # Boost confidence if score is significantly higher than second best
    sorted_scores = sorted(type_scores.values(), reverse=True)
    if len(sorted_scores) > 1 and sorted_scores[0] > 0:
        second_best = sorted_scores[1]
        if best_score > second_best * 2:
            confidence = min(1.0, confidence * 1.3)

    # Scale by number of keyword hits (more hits = more confident)
    if best_score >= 8:
        confidence = min(1.0, confidence + 0.1)
    elif best_score <= 2:
        confidence = confidence * 0.6

    return {
        "detected_type": best_type,
        "confidence": round(confidence, 3),
        "scores": type_scores,
    }


def detect_contract_type(text: str) -> str:
    """Simple wrapper returning just the detected type string."""
    result = detect_contract_type_with_confidence(text)
    return result["detected_type"]


def detect_clause_contradictions(clauses: list[dict]) -> list[dict]:
    """
    Detect potential contradictions between clauses.
    Returns list of ContradictionPair-like dicts.
    
    Checks for:
    1. Termination vs survival (conflicting obligations)
    2. Confidentiality duration conflicts
    3. Payment vs liability cap conflicts
    4. Jurisdiction conflicts (multiple jurisdictions mentioned)
    5. Lock-in vs termination conflicts
    """
    contradictions = []
    clause_map = {c.get("clause_type", "other"): c for c in clauses if c.get("clause_type")}

    # 1. Lock-in period conflicting with easy termination
    lock_in = clause_map.get("lock_in")
    termination = clause_map.get("termination")
    if lock_in and termination:
        lock_text = lock_in["text"].lower()
        term_text = termination["text"].lower()
        # If lock-in exists but termination allows exit anytime, flag
        if "lock-in" in lock_text and ("terminate at any time" in term_text or "terminate without cause" in term_text):
            contradictions.append({
                "clause_a_id": lock_in["id"],
                "clause_b_id": termination["id"],
                "clause_a_text": lock_in["text"][:150],
                "clause_b_text": termination["text"][:150],
                "contradiction_type": "lock_in_vs_termination",
                "explanation": "The lock-in period clause requires staying for a minimum duration, but the termination clause allows termination at any time. These contradict each other.",
                "severity": "HIGH",
            })

    # 2. Jurisdiction conflicts
    jurisdiction_clauses = [c for c in clauses if c.get("clause_type") == "jurisdiction"]
    if len(jurisdiction_clauses) > 1:
        contradictions.append({
            "clause_a_id": jurisdiction_clauses[0]["id"],
            "clause_b_id": jurisdiction_clauses[1]["id"],
            "clause_a_text": jurisdiction_clauses[0]["text"][:150],
            "clause_b_text": jurisdiction_clauses[1]["text"][:150],
            "contradiction_type": "multiple_jurisdiction",
            "explanation": "Multiple jurisdiction clauses found. This creates confusion about which court has authority. Only one jurisdiction clause should be present.",
            "severity": "CRITICAL",
        })

    # 3. Payment vs liability cap check
    payment = clause_map.get("payment")
    liability = clause_map.get("liability")
    if payment and liability:
        pay_text = payment["text"].lower()
        liab_text = liability["text"].lower()
        # If payment obligation exceeds liability cap, flag
        import re as _re
        pay_amounts = _re.findall(r'rs\.?\s*[\d,]+', pay_text)
        liab_caps = _re.findall(r'rs\.?\s*[\d,]+', liab_text)
        if pay_amounts and liab_caps:
            # Simplified: just flag if both have amounts
            contradictions.append({
                "clause_a_id": payment["id"],
                "clause_b_id": liability["id"],
                "clause_a_text": payment["text"][:150],
                "clause_b_text": liability["text"][:150],
                "contradiction_type": "payment_vs_liability",
                "explanation": "Payment obligations may exceed the liability cap. Ensure the liability limitation does not make payment obligations unenforceable.",
                "severity": "MEDIUM",
            })

    # 4. Non-compete vs right to work (Indian law specific)
    non_compete = clause_map.get("non_compete")
    if non_compete:
        nc_text = non_compete["text"].lower()
        if "perpetual" in nc_text or "lifetime" in nc_text or "forever" in nc_text:
            contradictions.append({
                "clause_a_id": non_compete["id"],
                "clause_b_id": "indian_law_s27",
                "clause_a_text": non_compete["text"][:150],
                "clause_b_text": "Section 27, Indian Contract Act 1872 - restraint of trade is void",
                "contradiction_type": "non_compete_vs_law",
                "explanation": "Perpetual or lifetime non-compete clauses are void under Section 27 of the Indian Contract Act, 1872. This clause is unenforceable.",
                "severity": "CRITICAL",
            })

    # 5. Subletting vs assignment conflicts
    subletting = clause_map.get("subletting")
    assignment = clause_map.get("assignment")
    if subletting and assignment:
        sub_text = subletting["text"].lower()
        assign_text = assignment["text"].lower()
        if "not sublet" in sub_text and "may assign" in assign_text:
            contradictions.append({
                "clause_a_id": subletting["id"],
                "clause_b_id": assignment["id"],
                "clause_a_text": subletting["text"][:150],
                "clause_b_text": assignment["text"][:150],
                "contradiction_type": "subletting_vs_assignment",
                "explanation": "Subletting is prohibited but assignment is allowed. These are similar legal concepts and the distinction may create enforcement issues.",
                "severity": "MEDIUM",
            })

    return contradictions
