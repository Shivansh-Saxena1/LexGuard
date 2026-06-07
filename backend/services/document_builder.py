"""
LexGuard — Document Builder Service

Generates:
1. Corrected versions of uploaded contract documents (applying AI redline
   suggestions while preserving layout) — supports PDF, DOCX, and TXT.
2. Professional PDF analysis reports with full clause-by-clause detail,
   risk breakdowns, missing clause tables, contradictions, redline
   suggestions, and compliance information.
"""

from __future__ import annotations

import io
import os
import copy
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

import fitz  # PyMuPDF

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Risk-level colour palette (consistent with frontend / report theme)
# ---------------------------------------------------------------------------

RISK_COLORS = {
    "CRITICAL": "#DC2626",
    "HIGH": "#EA580C",
    "MEDIUM": "#D97706",
    "LOW": "#16A34A",
    "MISSING": "#9333EA",
}


# ===================================================================
# Function 1: generate_corrected_document
# ===================================================================

def generate_corrected_document(
    original_file_path: str,
    clauses: list[dict],
    contract_type: str,
) -> tuple[bytes, str]:
    """Generate a corrected version of the original contract document.

    For PDF (PyMuPDF):
      - Add red highlight + popup annotation for each clause with a redline
        (risk_level != "MISSING").
      - Append new pages at the end for MISSING clauses.

    For DOCX (python-docx):
      - Replace clause text with redline text, preserving paragraph formatting.
      - Prepend "[CORRECTED] " to changed paragraphs.
      - Add a comment-style note after each changed paragraph.
      - Append new section for MISSING clauses.

    For TXT:
      - Simple text replacement with "[CORRECTED] " prefix.
      - Append MISSING clause section at the end.

    Parameters
    ----------
    original_file_path : str
        Path to the original uploaded document.
    clauses : list[dict]
        List of clause dicts.  Each must contain at least:
          - ``text`` (str): original clause text
          - ``redline`` (str | None): AI-generated replacement text
          - ``risk_level`` (str): one of CRITICAL/HIGH/MEDIUM/LOW/MISSING
        Additional keys like ``id``, ``clause_type``, ``risk`` are tolerated.
    contract_type : str
        Detected or selected contract type (e.g. "NDA", "Rent Agreement").

    Returns
    -------
    tuple[bytes, str]
        (corrected_file_bytes, mime_type)
    """
    path = Path(original_file_path)
    if not path.exists():
        raise FileNotFoundError(f"Original file not found: {original_file_path}")

    suffix = path.suffix.lower()

    if suffix == ".pdf":
        return _corrected_pdf(original_file_path, clauses, contract_type)
    elif suffix in (".docx", ".doc"):
        return _corrected_docx(original_file_path, clauses, contract_type)
    elif suffix == ".txt":
        return _corrected_txt(original_file_path, clauses, contract_type)
    else:
        raise ValueError(
            f"Unsupported file format: {suffix}. Supported: PDF, DOCX, TXT"
        )


# ----- PDF correction -----

def _corrected_pdf(
    file_path: str,
    clauses: list[dict],
    contract_type: str,
) -> tuple[bytes, str]:
    doc = fitz.open(file_path)

    # Separate clauses into "has redline & not MISSING" vs "MISSING"
    redline_clauses = [
        c for c in clauses
        if c.get("redline") is not None and c.get("risk_level") != "MISSING"
    ]
    missing_clauses = [
        c for c in clauses
        if c.get("risk_level") == "MISSING" and c.get("redline") is not None
    ]

    # --- Annotate existing pages for clauses with redlines ---
    for clause in redline_clauses:
        clause_text = clause.get("text", "")
        redline_text = clause.get("redline", "")
        if not clause_text.strip() or not redline_text.strip():
            continue

        for page in doc:
            rectangles = page.search_for(clause_text)
            if not rectangles:
                # Try a shorter snippet if the full text is not found
                snippet = clause_text[:200]
                rectangles = page.search_for(snippet)
            if not rectangles:
                continue

            # Use only the first match to avoid over-annotating
            rect = rectangles[0]

            # Red highlight over original text
            highlight = page.add_highlight_annot(rect)
            highlight.set_colors(stroke=(1, 0, 0))  # red
            highlight.update()

            # Popup annotation with the replacement text
            popup_rect = fitz.Rect(
                rect.x1 + 10,
                rect.y0,
                rect.x1 + 350,
                rect.y0 + 120,
            )
            popup = page.add_text_annot(
                popup_rect,
                redline_text[:500],
                title="LexGuard Suggested Revision",
            )
            popup.update()

            break  # Only annotate the first page where text is found

    # --- Append new pages for MISSING clauses ---
    if missing_clauses:
        # Title page
        title_page = doc.new_page()
        title_rect = fitz.Rect(72, 200, title_page.rect.width - 72, 260)
        title_page.insert_textbox(
            title_rect,
            "LEXGUARD AI — ADDITIONAL RECOMMENDED CLAUSES",
            fontsize=18,
            fontname="helv",
            color=(0.11, 0.15, 0.21),
            align=fitz.TEXT_ALIGN_CENTER,
        )

        subtitle_rect = fitz.Rect(72, 270, title_page.rect.width - 72, 310)
        subtitle_text = (
            f"Contract Type: {contract_type}  |  "
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        )
        title_page.insert_textbox(
            subtitle_rect,
            subtitle_text,
            fontsize=10,
            fontname="helv",
            color=(0.4, 0.4, 0.4),
            align=fitz.TEXT_ALIGN_CENTER,
        )

        # One clause per page (or grouped if short)
        y_cursor = 100
        content_page = None

        for idx, clause in enumerate(missing_clauses):
            redline_text = clause.get("redline", "") or clause.get("suggestion", "")
            clause_type = clause.get("clause_type", "unknown")
            if not redline_text.strip():
                continue

            # Start a new content page if needed
            if content_page is None or y_cursor > content_page.rect.height - 100:
                content_page = doc.new_page()
                y_cursor = 72

            # Clause heading
            heading_rect = fitz.Rect(72, y_cursor, content_page.rect.width - 72, y_cursor + 20)
            content_page.insert_textbox(
                heading_rect,
                f"{idx + 1}. {clause_type.replace('_', ' ').title()} (MISSING)",
                fontsize=11,
                fontname="helv",
                color=(0.58, 0.20, 0.92),  # MISSING purple
            )
            y_cursor += 24

            # Clause body text
            body_rect = fitz.Rect(72, y_cursor, content_page.rect.width - 72, y_cursor + 300)
            inserted = content_page.insert_textbox(
                body_rect,
                redline_text[:2000],
                fontsize=9,
                fontname="helv",
                color=(0.2, 0.2, 0.2),
            )
            # Estimate height used
            lines_estimate = min(redline_text[:2000].count("\n") + 1, 30)
            y_cursor += lines_estimate * 13 + 16

    # Save to bytes
    buf = io.BytesIO()
    doc.save(buf)
    doc.close()
    return buf.getvalue(), "application/pdf"


# ----- DOCX correction -----

def _corrected_docx(
    file_path: str,
    clauses: list[dict],
    contract_type: str,
) -> tuple[bytes, str]:
    try:
        from docx import Document
        from docx.shared import Pt, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH
    except ImportError:
        raise ImportError(
            "python-docx is required for DOCX correction. "
            "Install it with: pip install python-docx"
        )

    doc = Document(file_path)

    redline_clauses = [
        c for c in clauses
        if c.get("redline") is not None and c.get("risk_level") != "MISSING"
    ]
    missing_clauses = [
        c for c in clauses
        if c.get("risk_level") == "MISSING" and c.get("redline") is not None
    ]

    # --- Replace text in existing paragraphs ---
    for clause in redline_clauses:
        clause_text = clause.get("text", "")
        redline_text = clause.get("redline", "")
        risk_explanation = ""
        risk_data = clause.get("risk")
        if isinstance(risk_data, dict):
            risk_explanation = risk_data.get("plain_english", "")
        elif hasattr(risk_data, "plain_english"):
            risk_explanation = risk_data.plain_english

        if not clause_text.strip() or not redline_text.strip():
            continue

        for para in doc.paragraphs:
            if clause_text.strip() not in para.text:
                continue

            # Preserve first run's formatting
            original_font_name = None
            original_font_size = None
            original_bold = None
            original_italic = None
            if para.runs:
                first_run = para.runs[0]
                original_font_name = first_run.font.name
                original_font_size = first_run.font.size
                original_bold = first_run.font.bold
                original_italic = first_run.font.italic

            # Clear existing runs
            for run in para.runs:
                run.text = ""

            # Write "[CORRECTED] " prefix
            if para.runs:
                prefix_run = para.runs[0]
                prefix_run.text = "[CORRECTED] "
                if original_font_name:
                    prefix_run.font.name = original_font_name
                if original_font_size:
                    prefix_run.font.size = original_font_size
                prefix_run.font.bold = True
                prefix_run.font.color.rgb = RGBColor(0xDC, 0x26, 0x26)

                # Replacement text in a new run
                new_run = para.add_run(redline_text)
                if original_font_name:
                    new_run.font.name = original_font_name
                if original_font_size:
                    new_run.font.size = original_font_size
                new_run.font.bold = original_bold
                new_run.font.italic = original_italic
            else:
                # Paragraph with no runs — set full text
                para.text = f"[CORRECTED] {redline_text}"

            # Add a comment-style note after the paragraph
            if risk_explanation:
                note_para = para.insert_paragraph_after("")
                note_run = note_para.add_run(
                    f"[LexGuard Note: {risk_explanation}]"
                )
                note_run.font.size = Pt(8)
                note_run.font.italic = True
                note_run.font.color.rgb = RGBColor(0x64, 0x64, 0x64)

            break  # Only modify the first matching paragraph

    # --- Append MISSING clause section ---
    if missing_clauses:
        doc.add_page_break()

        heading = doc.add_heading(
            "LEXGUARD AI — ADDITIONAL RECOMMENDED CLAUSES", level=1
        )
        for run in heading.runs:
            run.font.color.rgb = RGBColor(0x14, 0x16, 0x53)

        meta_para = doc.add_paragraph()
        meta_run = meta_para.add_run(
            f"Contract Type: {contract_type}  |  "
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        )
        meta_run.font.size = Pt(9)
        meta_run.font.italic = True
        meta_run.font.color.rgb = RGBColor(0x64, 0x64, 0x64)

        for idx, clause in enumerate(missing_clauses, start=1):
            redline_text = clause.get("redline", "") or clause.get("suggestion", "")
            clause_type = clause.get("clause_type", "unknown")
            if not redline_text.strip():
                continue

            sub_heading = doc.add_heading(
                f"{idx}. {clause_type.replace('_', ' ').title()} (MISSING)",
                level=2,
            )
            for run in sub_heading.runs:
                run.font.color.rgb = RGBColor(0x93, 0x33, 0xEA)

            body_para = doc.add_paragraph(redline_text)
            for run in body_para.runs:
                run.font.size = Pt(10)

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


# ----- TXT correction -----

def _corrected_txt(
    file_path: str,
    clauses: list[dict],
    contract_type: str,
) -> tuple[bytes, str]:
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()

    redline_clauses = [
        c for c in clauses
        if c.get("redline") is not None and c.get("risk_level") != "MISSING"
    ]
    missing_clauses = [
        c for c in clauses
        if c.get("risk_level") == "MISSING" and c.get("redline") is not None
    ]

    # Replace clause text with redline text
    for clause in redline_clauses:
        clause_text = clause.get("text", "")
        redline_text = clause.get("redline", "")
        if not clause_text.strip() or not redline_text.strip():
            continue
        if clause_text in text:
            text = text.replace(
                clause_text,
                f"[CORRECTED] {redline_text}",
            )

    # Append MISSING clause section
    if missing_clauses:
        text += "\n\n--- LEXGUARD AI — ADDITIONAL RECOMMENDED CLAUSES ---\n"
        text += f"Contract Type: {contract_type}\n"
        text += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"

        for idx, clause in enumerate(missing_clauses, start=1):
            redline_text = clause.get("redline", "") or clause.get("suggestion", "")
            clause_type = clause.get("clause_type", "unknown")
            if not redline_text.strip():
                continue
            text += f"{idx}. {clause_type.replace('_', ' ').title()} (MISSING)\n"
            text += f"{redline_text}\n\n"

    return text.encode("utf-8"), "text/plain"


# ===================================================================
# Function 2: generate_pdf_report
# ===================================================================

def generate_pdf_report(
    analysis_data: dict,
) -> bytes:
    """Create a professional PDF analysis report using ReportLab.

    Parameters
    ----------
    analysis_data : dict
        Must contain the full analysis payload, typically serialised from
        ``AnalysisResponse``.  Expected top-level keys:
          - analysis_id, contract_type, filename, overall_score,
            risk_breakdown, clauses, missing_clause_details, contradictions,
            compliance, executive_summary, analysis_timestamp, processing_time_ms

    Returns
    -------
    bytes
        The complete PDF file as bytes.
    """
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch, mm
        from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY, TA_RIGHT
        from reportlab.platypus import (
            SimpleDocTemplate,
            Paragraph,
            Spacer,
            Table,
            TableStyle,
            PageBreak,
            HRFlowable,
            KeepTogether,
        )
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
    except ImportError:
        raise ImportError(
            "reportlab is required for PDF report generation. "
            "Install it with: pip install reportlab"
        )

    # --- Register Chinese font (may not be present on all systems) ---
    noto_path = "/usr/share/fonts/truetype/chinese/NotoSansSC[wght].ttf"
    if os.path.exists(noto_path):
        try:
            pdfmetrics.registerFont(TTFont("NotoSansSC", noto_path))
            _has_noto = True
        except Exception:
            _has_noto = False
    else:
        _has_noto = False

    _body_font = "NotoSansSC" if _has_noto else "Helvetica"
    _bold_font = "NotoSansSC" if _has_noto else "Helvetica-Bold"

    # --- Risk colours ---
    CLR_CRITICAL = colors.HexColor("#DC2626")
    CLR_HIGH = colors.HexColor("#EA580C")
    CLR_MEDIUM = colors.HexColor("#D97706")
    CLR_LOW = colors.HexColor("#16A34A")
    CLR_MISSING = colors.HexColor("#9333EA")

    RISK_COLOR_MAP = {
        "CRITICAL": CLR_CRITICAL,
        "HIGH": CLR_HIGH,
        "MEDIUM": CLR_MEDIUM,
        "LOW": CLR_LOW,
        "MISSING": CLR_MISSING,
    }

    PAGE_W, PAGE_H = A4
    MARGIN = 50

    # --- Extract data helpers ---
    analysis_id = analysis_data.get("analysis_id", "N/A")
    contract_type = analysis_data.get("contract_type", "Unknown")
    filename = analysis_data.get("filename", "Unknown")
    overall_score = analysis_data.get("overall_score", 0)
    risk_breakdown = analysis_data.get("risk_breakdown", {})
    clauses = analysis_data.get("clauses", [])
    missing_clause_details = analysis_data.get("missing_clause_details", [])
    contradictions = analysis_data.get("contradictions", [])
    compliance = analysis_data.get("compliance") or {}
    executive_summary = analysis_data.get("executive_summary", "")
    analysis_timestamp = analysis_data.get("analysis_timestamp", "")
    processing_time_ms = analysis_data.get("processing_time_ms", 0)

    compliance_score = compliance.get("compliance_score", 0) if compliance else 0
    violations = compliance.get("violations", []) if compliance else []
    recommendations = compliance.get("recommendations", []) if compliance else []
    act_references = compliance.get("act_references", []) if compliance else []

    # --- Page number callback ---
    page_count_holder = [0]

    def _page_number(canvas, doc):
        page_count_holder[0] += 1
        page_num = page_count_holder[0]
        # Skip page number on cover page (page 1)
        if page_num > 1:
            canvas.saveState()
            canvas.setFont("Helvetica", 8)
            canvas.setFillColor(colors.HexColor("#94A3B8"))
            canvas.drawCentredString(
                PAGE_W / 2.0, 25,
                f"LexGuard AI — Page {page_num - 1}",
            )
            canvas.restoreState()

    # --- Build document ---
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        rightMargin=MARGIN,
        leftMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN,
    )

    styles = getSampleStyleSheet()

    # Custom styles
    cover_title_style = ParagraphStyle(
        "CoverTitle",
        parent=styles["Title"],
        fontName=_bold_font,
        fontSize=28,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=8,
        alignment=TA_CENTER,
    )
    cover_subtitle_style = ParagraphStyle(
        "CoverSubtitle",
        parent=styles["Title"],
        fontName=_body_font,
        fontSize=16,
        textColor=colors.HexColor("#475569"),
        spaceAfter=24,
        alignment=TA_CENTER,
    )
    cover_meta_style = ParagraphStyle(
        "CoverMeta",
        parent=styles["BodyText"],
        fontName=_body_font,
        fontSize=10,
        textColor=colors.HexColor("#64748B"),
        spaceAfter=4,
        alignment=TA_CENTER,
    )
    section_heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading1"],
        fontName=_bold_font,
        fontSize=16,
        textColor=colors.HexColor("#0F172A"),
        spaceBefore=20,
        spaceAfter=10,
    )
    sub_heading_style = ParagraphStyle(
        "SubHeading",
        parent=styles["Heading2"],
        fontName=_bold_font,
        fontSize=12,
        textColor=colors.HexColor("#334155"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "BodyText2",
        parent=styles["BodyText"],
        fontName=_body_font,
        fontSize=9,
        leading=13,
        alignment=TA_JUSTIFY,
        spaceAfter=6,
    )
    small_style = ParagraphStyle(
        "SmallText",
        parent=styles["BodyText"],
        fontName=_body_font,
        fontSize=7.5,
        leading=10,
        spaceAfter=3,
    )
    disclaimer_style = ParagraphStyle(
        "Disclaimer",
        parent=styles["BodyText"],
        fontName=_body_font,
        fontSize=7,
        leading=9,
        textColor=colors.HexColor("#94A3B8"),
        spaceAfter=4,
    )

    story: list = []

    # ===================================================================
    # 1. COVER PAGE
    # ===================================================================
    story.append(Spacer(1, 100))
    story.append(Paragraph("LexGuard AI", cover_title_style))
    story.append(Spacer(1, 8))
    story.append(Paragraph("Contract Risk Analysis Report", cover_subtitle_style))
    story.append(Spacer(1, 24))
    story.append(HRFlowable(width="80%", color=colors.HexColor("#DC2626")))
    story.append(Spacer(1, 24))

    meta_lines = [
        f"<b>Filename:</b> {_esc(filename)}",
        f"<b>Contract Type:</b> {_esc(contract_type)}",
        f"<b>Date:</b> {_esc(analysis_timestamp or datetime.now().strftime('%Y-%m-%d %H:%M:%S'))}",
        f"<b>Analysis ID:</b> {_esc(str(analysis_id))}",
    ]
    for line in meta_lines:
        story.append(Paragraph(line, cover_meta_style))

    story.append(Spacer(1, 40))
    story.append(Paragraph(
        "Powered by SEBI &amp; SEC Quality-Sourced Clause Library",
        ParagraphStyle(
            "CoverTagline",
            parent=styles["BodyText"],
            fontName=_body_font,
            fontSize=9,
            textColor=colors.HexColor("#9333EA"),
            alignment=TA_CENTER,
        ),
    ))

    story.append(PageBreak())

    # ===================================================================
    # 2. EXECUTIVE SUMMARY
    # ===================================================================
    story.append(Paragraph("Executive Summary", section_heading_style))
    story.append(HRFlowable(width="100%", color=colors.HexColor("#E2E8F0")))
    story.append(Spacer(1, 8))

    if executive_summary:
        summary_paras = executive_summary.split("\n\n")
        for para_text in summary_paras:
            para_text = para_text.strip()
            if para_text:
                story.append(Paragraph(_esc(para_text), body_style))
    else:
        story.append(Paragraph("No executive summary was generated for this analysis.", body_style))

    story.append(Spacer(1, 12))

    # ===================================================================
    # 3. RISK OVERVIEW
    # ===================================================================
    story.append(Paragraph("Risk Overview", section_heading_style))
    story.append(HRFlowable(width="100%", color=colors.HexColor("#E2E8F0")))
    story.append(Spacer(1, 10))

    # --- Overall Risk Score as large coloured number ---
    if overall_score >= 70:
        score_color = CLR_CRITICAL
    elif overall_score >= 50:
        score_color = CLR_HIGH
    elif overall_score >= 30:
        score_color = CLR_MEDIUM
    else:
        score_color = CLR_LOW

    score_display_style = ParagraphStyle(
        "ScoreDisplay",
        parent=styles["Title"],
        fontName=_bold_font,
        fontSize=48,
        textColor=score_color,
        alignment=TA_CENTER,
        spaceAfter=4,
    )
    story.append(Paragraph(str(overall_score), score_display_style))
    story.append(Paragraph(
        "Overall Risk Score (0–100)",
        ParagraphStyle(
            "ScoreLabel",
            parent=styles["BodyText"],
            fontName=_body_font,
            fontSize=10,
            textColor=colors.HexColor("#64748B"),
            alignment=TA_CENTER,
            spaceAfter=16,
        ),
    ))

    # --- Risk breakdown table ---
    breakdown_header = ["Risk Level", "Count", "Colour"]
    breakdown_rows = [breakdown_header]
    for level in ["CRITICAL", "HIGH", "MEDIUM", "LOW", "MISSING"]:
        count = risk_breakdown.get(level, 0)
        breakdown_rows.append([level, str(count), ""])

    breakdown_col_widths = [2.2 * inch, 1.2 * inch, 2.2 * inch]
    breakdown_table = Table(breakdown_rows, colWidths=breakdown_col_widths)

    breakdown_style_cmds = [
        ("FONTNAME", (0, 0), (-1, 0), _bold_font),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    # Colour-code each row
    for i, level in enumerate(["CRITICAL", "HIGH", "MEDIUM", "LOW", "MISSING"], start=1):
        clr = RISK_COLOR_MAP.get(level, colors.black)
        breakdown_style_cmds.append(("TEXTCOLOR", (0, i), (0, i), clr))
        breakdown_style_cmds.append(("FONTNAME", (0, i), (0, i), _bold_font))
        # Light background for the colour cell
        breakdown_style_cmds.append(("BACKGROUND", (2, i), (2, i), clr))
        # Alternating row background (except colour cell)
        if i % 2 == 0:
            breakdown_style_cmds.append(
                ("BACKGROUND", (0, i), (1, i), colors.HexColor("#F8FAFC"))
            )

    breakdown_table.setStyle(TableStyle(breakdown_style_cmds))
    story.append(breakdown_table)
    story.append(Spacer(1, 12))

    # --- Compliance Score ---
    story.append(Paragraph(
        f"<b>Compliance Score:</b> {compliance_score}/100",
        sub_heading_style,
    ))
    story.append(Spacer(1, 6))

    # ===================================================================
    # 4. CLAUSE ANALYSIS TABLE
    # ===================================================================
    story.append(PageBreak())
    story.append(Paragraph("Clause Analysis", section_heading_style))
    story.append(HRFlowable(width="100%", color=colors.HexColor("#E2E8F0")))
    story.append(Spacer(1, 8))

    if clauses:
        clause_header = ["#", "Type", "Risk Level", "Score", "Has Redline"]
        clause_rows = [clause_header]

        for idx, clause in enumerate(clauses, start=1):
            clause_type = clause.get("clause_type", "other")
            risk_data = clause.get("risk")
            if isinstance(risk_data, dict):
                risk_level = risk_data.get("risk_level", "LOW")
                risk_score = risk_data.get("risk_score", 1)
            elif hasattr(risk_data, "risk_level"):
                risk_level = getattr(risk_data, "risk_level", "LOW")
                risk_score = getattr(risk_data, "risk_score", 1)
            else:
                risk_level = clause.get("risk_level", "LOW")
                risk_score = clause.get("risk_score", 1)

            has_redline = "Yes" if clause.get("redline") else "No"

            clause_rows.append([
                str(idx),
                clause_type.replace("_", " ").title(),
                risk_level,
                str(risk_score),
                has_redline,
            ])

        clause_col_widths = [0.4 * inch, 2.0 * inch, 1.2 * inch, 0.7 * inch, 1.0 * inch]
        clause_table = Table(clause_rows, colWidths=clause_col_widths)

        clause_style_cmds = [
            ("FONTNAME", (0, 0), (-1, 0), _bold_font),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (0, 0), (0, -1), "CENTER"),
            ("ALIGN", (3, 0), (3, -1), "CENTER"),
            ("ALIGN", (4, 0), (4, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]

        # Colour-code each row by risk level + alternating bg
        for i, clause in enumerate(clauses, start=1):
            risk_data = clause.get("risk")
            if isinstance(risk_data, dict):
                risk_level = risk_data.get("risk_level", "LOW")
            elif hasattr(risk_data, "risk_level"):
                risk_level = getattr(risk_data, "risk_level", "LOW")
            else:
                risk_level = clause.get("risk_level", "LOW")

            clr = RISK_COLOR_MAP.get(risk_level, colors.black)
            clause_style_cmds.append(("TEXTCOLOR", (2, i), (2, i), clr))
            clause_style_cmds.append(("FONTNAME", (2, i), (2, i), _bold_font))

            if i % 2 == 0:
                clause_style_cmds.append(
                    ("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F8FAFC"))
                )

        clause_table.setStyle(TableStyle(clause_style_cmds))
        story.append(clause_table)
    else:
        story.append(Paragraph("No clause analysis data available.", body_style))

    story.append(Spacer(1, 12))

    # ===================================================================
    # 5. MISSING CLAUSES SECTION
    # ===================================================================
    if missing_clause_details:
        story.append(PageBreak())
        story.append(Paragraph("Missing Clauses", section_heading_style))
        story.append(HRFlowable(width="100%", color=colors.HexColor("#E2E8F0")))
        story.append(Spacer(1, 8))

        missing_header = ["Type", "Severity", "Legal Basis"]
        missing_rows = [missing_header]

        for mc in missing_clause_details:
            if isinstance(mc, dict):
                mc_type = mc.get("clause_type", "unknown")
                mc_severity = mc.get("severity", "HIGH")
                mc_legal = mc.get("legal_basis", "—")
            elif hasattr(mc, "clause_type"):
                mc_type = getattr(mc, "clause_type", "unknown")
                mc_severity = getattr(mc, "severity", "HIGH")
                mc_legal = getattr(mc, "legal_basis", "—")
            else:
                mc_type = "unknown"
                mc_severity = "HIGH"
                mc_legal = "—"

            missing_rows.append([
                mc_type.replace("_", " ").title(),
                str(mc_severity),
                _esc(mc_legal[:120]),
            ])

        missing_col_widths = [1.8 * inch, 1.0 * inch, 3.5 * inch]
        missing_table = Table(missing_rows, colWidths=missing_col_widths)

        missing_style_cmds = [
            ("FONTNAME", (0, 0), (-1, 0), _bold_font),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]

        for i, mc in enumerate(missing_clause_details, start=1):
            if isinstance(mc, dict):
                mc_severity = mc.get("severity", "HIGH")
            elif hasattr(mc, "severity"):
                mc_severity = getattr(mc, "severity", "HIGH")
            else:
                mc_severity = "HIGH"

            sev_clr = RISK_COLOR_MAP.get(mc_severity, CLR_MISSING)
            missing_style_cmds.append(("TEXTCOLOR", (1, i), (1, i), sev_clr))
            missing_style_cmds.append(("FONTNAME", (1, i), (1, i), _bold_font))

            if i % 2 == 0:
                missing_style_cmds.append(
                    ("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F8FAFC"))
                )

        missing_table.setStyle(TableStyle(missing_style_cmds))
        story.append(missing_table)

        # Also add detail for each missing clause
        story.append(Spacer(1, 10))
        for idx, mc in enumerate(missing_clause_details, start=1):
            if isinstance(mc, dict):
                mc_type = mc.get("clause_type", "unknown")
                mc_display = mc.get("display_name", mc_type.replace("_", " ").title())
                mc_suggestion = mc.get("suggestion", "")
            elif hasattr(mc, "clause_type"):
                mc_type = getattr(mc, "clause_type", "unknown")
                mc_display = getattr(mc, "display_name", mc_type.replace("_", " ").title())
                mc_suggestion = getattr(mc, "suggestion", "")
            else:
                mc_display = f"Missing Clause {idx}"
                mc_suggestion = ""

            if mc_suggestion:
                story.append(Paragraph(
                    f"<b>{idx}. {mc_display}</b>",
                    sub_heading_style,
                ))
                story.append(Paragraph(_esc(mc_suggestion[:500]), small_style))
                story.append(Spacer(1, 4))

    # ===================================================================
    # 6. CONTRADICTIONS SECTION
    # ===================================================================
    if contradictions:
        story.append(PageBreak())
        story.append(Paragraph("Contradictions Detected", section_heading_style))
        story.append(HRFlowable(width="100%", color=colors.HexColor("#E2E8F0")))
        story.append(Spacer(1, 8))

        for idx, contra in enumerate(contradictions, start=1):
            if isinstance(contra, dict):
                c_type = contra.get("contradiction_type", "unknown")
                c_explanation = contra.get("explanation", "No explanation provided.")
                c_severity = contra.get("severity", "MEDIUM")
                c_a_text = contra.get("clause_a_text", "")
                c_b_text = contra.get("clause_b_text", "")
            elif hasattr(contra, "explanation"):
                c_type = getattr(contra, "contradiction_type", "unknown")
                c_explanation = getattr(contra, "explanation", "No explanation provided.")
                c_severity = getattr(contra, "severity", "MEDIUM")
                c_a_text = getattr(contra, "clause_a_text", "")
                c_b_text = getattr(contra, "clause_b_text", "")
            else:
                c_type = "unknown"
                c_explanation = "Contradiction detected."
                c_severity = "MEDIUM"
                c_a_text = ""
                c_b_text = ""

            sev_clr = RISK_COLOR_MAP.get(c_severity, CLR_MEDIUM)

            story.append(Paragraph(
                f"Contradiction {idx}: <font color='{_hex_color(sev_clr)}'>{c_severity}</font> "
                f"— {_esc(c_type.replace('_', ' ').title())}",
                sub_heading_style,
            ))

            if c_a_text:
                story.append(Paragraph(
                    f"<b>Clause A:</b> {_esc(c_a_text[:300])}",
                    small_style,
                ))
            if c_b_text:
                story.append(Paragraph(
                    f"<b>Clause B:</b> {_esc(c_b_text[:300])}",
                    small_style,
                ))
            story.append(Paragraph(
                f"<b>Explanation:</b> {_esc(c_explanation[:500])}",
                small_style,
            ))
            story.append(HRFlowable(width="100%", color=colors.HexColor("#E2E8F0")))
            story.append(Spacer(1, 4))

    # ===================================================================
    # 7. REDLINE SUGGESTIONS SECTION
    # ===================================================================
    redline_clauses = [
        c for c in clauses if c.get("redline") is not None and c.get("redline", "").strip()
    ]

    if redline_clauses:
        story.append(PageBreak())
        story.append(Paragraph("Redline Suggestions", section_heading_style))
        story.append(HRFlowable(width="100%", color=colors.HexColor("#E2E8F0")))
        story.append(Spacer(1, 8))

        for idx, clause in enumerate(redline_clauses, start=1):
            clause_type = clause.get("clause_type", "other")
            original_text = clause.get("text", "")
            revised_text = clause.get("redline", "")

            risk_data = clause.get("risk")
            if isinstance(risk_data, dict):
                risk_level = risk_data.get("risk_level", "MEDIUM")
                risk_english = risk_data.get("plain_english", "")
            elif hasattr(risk_data, "risk_level"):
                risk_level = getattr(risk_data, "risk_level", "MEDIUM")
                risk_english = getattr(risk_data, "plain_english", "")
            else:
                risk_level = clause.get("risk_level", "MEDIUM")
                risk_english = ""

            rl_clr = RISK_COLOR_MAP.get(risk_level, CLR_MEDIUM)

            story.append(Paragraph(
                f"Redline {idx}: {_esc(clause_type.replace('_', ' ').title())} "
                f"— <font color='{_hex_color(rl_clr)}'>{risk_level}</font>",
                sub_heading_style,
            ))

            story.append(Paragraph(
                f"<b>Original:</b> {_esc(original_text[:400])}{'...' if len(original_text) > 400 else ''}",
                small_style,
            ))
            story.append(Paragraph(
                f"<b>Revised:</b> {_esc(revised_text[:500])}{'...' if len(revised_text) > 500 else ''}",
                small_style,
            ))
            if risk_english:
                story.append(Paragraph(
                    f"<b>Reason:</b> {_esc(risk_english[:300])}",
                    small_style,
                ))

            story.append(HRFlowable(width="100%", color=colors.HexColor("#E2E8F0")))
            story.append(Spacer(1, 4))

    # ===================================================================
    # 8. COMPLIANCE SECTION
    # ===================================================================
    story.append(PageBreak())
    story.append(Paragraph("Compliance Analysis", section_heading_style))
    story.append(HRFlowable(width="100%", color=colors.HexColor("#E2E8F0")))
    story.append(Spacer(1, 8))

    # Compliance score display
    if compliance_score >= 80:
        comp_clr = CLR_LOW
    elif compliance_score >= 60:
        comp_clr = CLR_MEDIUM
    elif compliance_score >= 40:
        comp_clr = CLR_HIGH
    else:
        comp_clr = CLR_CRITICAL

    comp_display_style = ParagraphStyle(
        "CompScoreDisplay",
        parent=styles["Title"],
        fontName=_bold_font,
        fontSize=36,
        textColor=comp_clr,
        alignment=TA_CENTER,
        spaceAfter=4,
    )
    story.append(Paragraph(f"{compliance_score}/100", comp_display_style))
    story.append(Paragraph(
        "Compliance Score",
        ParagraphStyle(
            "CompLabel",
            parent=styles["BodyText"],
            fontName=_body_font,
            fontSize=10,
            textColor=colors.HexColor("#64748B"),
            alignment=TA_CENTER,
            spaceAfter=16,
        ),
    ))

    # Violations
    if violations:
        story.append(Paragraph("<b>Violations</b>", sub_heading_style))
        for v in violations:
            story.append(Paragraph(
                f"• {_esc(str(v)[:300])}",
                small_style,
            ))
        story.append(Spacer(1, 8))

    # Recommendations
    if recommendations:
        story.append(Paragraph("<b>Recommendations</b>", sub_heading_style))
        for r in recommendations:
            story.append(Paragraph(
                f"• {_esc(str(r)[:300])}",
                small_style,
            ))
        story.append(Spacer(1, 8))

    # Act references
    if act_references:
        story.append(Paragraph("<b>Legal Act References</b>", sub_heading_style))
        for ref in act_references:
            story.append(Paragraph(
                f"• {_esc(str(ref)[:200])}",
                small_style,
            ))
        story.append(Spacer(1, 8))

    # ===================================================================
    # 9. DISCLAIMER
    # ===================================================================
    story.append(Spacer(1, 30))
    story.append(HRFlowable(width="100%", color=colors.HexColor("#CBD5E1")))
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "This report is generated by LexGuard AI and does not constitute legal advice. "
        "The clause library is sourced from SEBI (India) model agreements and SEC (USA) "
        "EDGAR filings. Please consult a qualified Indian legal professional before making "
        "decisions.",
        disclaimer_style,
    ))

    # --- Build ---
    doc.build(story, onFirstPage=_page_number, onLaterPages=_page_number)

    return buf.getvalue()


# ===================================================================
# Utility helpers
# ===================================================================

def _esc(text: str) -> str:
    """Escape special XML/HTML characters for ReportLab Paragraph objects."""
    if not text:
        return ""
    return (
        text
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#39;")
    )


def _hex_color(reportlab_color) -> str:
    """Convert a ReportLab color object to a hex string like '#DC2626'."""
    r = int(reportlab_color.red * 255)
    g = int(reportlab_color.green * 255)
    b = int(reportlab_color.blue * 255)
    return f"#{r:02X}{g:02X}{b:02X}"
