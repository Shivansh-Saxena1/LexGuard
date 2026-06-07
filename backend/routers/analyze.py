"""
LexGuard V3 - Analysis Router
Contract analysis, comparison, and export endpoints.
"""

from __future__ import annotations

import logging
import os
import uuid
from pathlib import Path
from typing import Optional, List
from datetime import datetime

from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
import io

from models.schemas import (
    AnalysisResult,
    BatchAnalysisRequest,
    BatchAnalysisResponse,
    CompareRequest,
    CompareResponse,
    ClauseComparison,
    ContractFileInfo,
    ContractType,
    ExportFormat,
    ExportResponse,
    AnalysisResponse,
    ClauseAnalysis,
    ClauseCategory,
    RiskLevel,
)
from services.ingestion import extract_text, segment_clauses, detect_contract_type
from services.redliner import generate_redlines
from services.export_service import export_analysis
from services.llm_client import get_llm_client

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/analyze", tags=["analysis"])

# In-memory store for analysis results
_analysis_store: dict[str, AnalysisResult] = {}


def _get_analysis(analysis_id: str) -> AnalysisResult:
    """Retrieve an analysis result from the in-memory store."""
    result = _analysis_store.get(analysis_id)
    if not result:
        raise HTTPException(status_code=404, detail=f"Analysis {analysis_id} not found")
    return result


# ──────────────────────────────────────────────
# Analyze uploaded file
# ──────────────────────────────────────────────

@router.post("", response_model=AnalysisResponse)
@router.post("/", response_model=AnalysisResponse)
async def analyze_contract(
    file: UploadFile = File(...),
    contract_type: Optional[str] = Query(default=None),
    language: str = Query(default="en"),
):
    """Analyze an uploaded contract file (alias for /analyze/upload)."""
    return await analyze_upload(file=file, contract_type=contract_type, language=language)


@router.post("/upload", response_model=AnalysisResponse)
async def analyze_upload(
    file: UploadFile = File(...),
    contract_type: Optional[str] = Query(default=None),
    language: str = Query(default="en"),
):
    """Upload and analyze a contract file (PDF, DOCX, TXT)."""
    try:
        contents = await file.read()
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Failed to read uploaded file.") from exc

    # Save temporarily
    tmp_dir = Path("uploads")
    tmp_dir.mkdir(exist_ok=True)
    tmp_path = tmp_dir / f"{uuid.uuid4().hex}_{file.filename}"
    try:
        with open(tmp_path, "wb") as f:
            f.write(contents)

        # Extract text
        try:
            text = extract_text(str(tmp_path))
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"Text extraction failed: {exc}") from exc

        if not text or len(text.strip()) < 20:
            raise HTTPException(status_code=400, detail="Extracted text is too short for analysis.")

        # Detect contract type
        detected_type = detect_contract_type(text)
        ct = ContractType.OTHER
        if contract_type:
            try:
                ct = ContractType(contract_type.upper())
            except ValueError:
                pass
        elif detected_type:
            try:
                ct = ContractType(detected_type.upper())
            except ValueError:
                pass

        # Analyze
        result = _analyze_text(text, ct)
        result.file_info = ContractFileInfo(
            filename=file.filename or "uploaded_file",
            file_type=Path(file.filename or "").suffix.lstrip(".") or "txt",
            file_size=len(contents),
        )

        _analysis_store[result.contract_id] = result
        return AnalysisResponse(success=True, message="Analysis completed", result=result)

    finally:
        if tmp_path.exists():
            tmp_path.unlink()


# ──────────────────────────────────────────────
# Analyze pasted text
# ──────────────────────────────────────────────

@router.post("/text", response_model=AnalysisResponse)
async def analyze_text(
    contract_text: str = Query(...),
    contract_type: Optional[str] = Query(default=None),
    language: str = Query(default="en"),
):
    """Analyze contract text directly."""
    if not contract_text or len(contract_text.strip()) < 20:
        raise HTTPException(status_code=400, detail="Text is too short for analysis.")

    ct = ContractType.OTHER
    if contract_type:
        try:
            ct = ContractType(contract_type.upper())
        except ValueError:
            pass
    else:
        detected = detect_contract_type(contract_text)
        if detected:
            try:
                ct = ContractType(detected.upper())
            except ValueError:
                pass

    result = _analyze_text(contract_text, ct)
    _analysis_store[result.contract_id] = result
    return AnalysisResponse(success=True, message="Analysis completed", result=result)


# ──────────────────────────────────────────────
# Batch analysis
# ──────────────────────────────────────────────

@router.post("/batch", response_model=BatchAnalysisResponse)
async def batch_analyze(request: BatchAnalysisRequest):
    """Analyze multiple contracts at once."""
    results = []
    for req in request.contracts:
        ct = req.contract_type or ContractType.OTHER
        result = _analyze_text(req.contract_text, ct)
        _analysis_store[result.contract_id] = result
        results.append(result)

    total_flagged = sum(r.flagged_clauses_count for r in results)
    return BatchAnalysisResponse(
        success=True,
        message="Batch analysis completed",
        results=results,
        total_processed=len(results),
        total_flagged=total_flagged,
    )


# ──────────────────────────────────────────────
# Compare two contracts
# ──────────────────────────────────────────────

@router.post("/compare", response_model=CompareResponse)
async def compare_contracts(request: CompareRequest):
    """Compare two contract texts and identify differences."""
    ct = request.contract_type or ContractType.OTHER
    result1 = _analyze_text(request.original_text, ct)
    result2 = _analyze_text(request.revised_text, ct)

    comparisons = []
    clauses1 = {c.category: c for c in result1.clauses}
    clauses2 = {c.category: c for c in result2.clauses}

    all_categories = set(clauses1.keys()) | set(clauses2.keys())

    for category in all_categories:
        c1 = clauses1.get(category)
        c2 = clauses2.get(category)

        if c1 and c2:
            if c1.risk_level != c2.risk_level:
                change = "improved" if c2.risk_score < c1.risk_score else "worsened"
            else:
                change = "unchanged"
            comparisons.append(ClauseComparison(
                clause_id=f"cmp_{category.value}",
                original_text=c1.clause_text[:200],
                revised_text=c2.clause_text[:200],
                risk_change=change,
                category=category,
                original_risk=c1.risk_level,
                revised_risk=c2.risk_level,
                summary=f"Risk {change}: {c1.risk_level.value} → {c2.risk_level.value}",
            ))
        elif c1 and not c2:
            comparisons.append(ClauseComparison(
                clause_id=f"cmp_{category.value}",
                original_text=c1.clause_text[:200],
                revised_text="[Clause removed in revised version]",
                risk_change="removed",
                category=category,
                original_risk=c1.risk_level,
                revised_risk=RiskLevel.LOW,
                summary=f"Clause present in original but missing in revised",
            ))
        elif c2 and not c1:
            comparisons.append(ClauseComparison(
                clause_id=f"cmp_{category.value}",
                original_text="[Clause not in original]",
                revised_text=c2.clause_text[:200],
                risk_change="added",
                category=category,
                original_risk=RiskLevel.LOW,
                revised_risk=c2.risk_level,
                summary=f"New clause added in revised version",
            ))

    if result2.overall_risk_score < result1.overall_risk_score:
        overall_change = "improved"
    elif result2.overall_risk_score > result1.overall_risk_score:
        overall_change = "worsened"
    else:
        overall_change = "unchanged"

    return CompareResponse(
        success=True,
        message="Comparison completed",
        comparisons=comparisons,
        overall_change=overall_change,
        original_risk=result1.overall_risk_level,
        revised_risk=result2.overall_risk_level,
    )


# ──────────────────────────────────────────────
# Get previous analysis
# ──────────────────────────────────────────────

@router.get("/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(analysis_id: str):
    """Retrieve a previous analysis result."""
    result = _get_analysis(analysis_id)
    return AnalysisResponse(success=True, result=result)


# ──────────────────────────────────────────────
# Export analysis
# ──────────────────────────────────────────────

@router.post("/{analysis_id}/export", response_model=ExportResponse)
async def export_analysis_endpoint(
    analysis_id: str,
    fmt: ExportFormat = Query(default=ExportFormat.JSON),
):
    """Export an analysis result in the specified format."""
    result = _get_analysis(analysis_id)
    try:
        return export_analysis(result, fmt)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Export failed: {exc}") from exc


# ──────────────────────────────────────────────
# Download corrected document (DOCX)
# ──────────────────────────────────────────────

@router.get("/{analysis_id}/corrected-document")
async def download_corrected_document(analysis_id: str):
    """Download corrected contract document as a Word (.docx) file with redlines applied."""
    result = _get_analysis(analysis_id)

    try:
        from docx import Document
        from docx.shared import Pt, Inches, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH
    except ImportError:
        raise HTTPException(
            status_code=500,
            detail="python-docx is not installed. Run: pip install python-docx"
        )

    doc = Document()

    # Title
    title = doc.add_heading("LexGuard V3 - Corrected Contract", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Metadata
    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = meta.add_run(f"Contract ID: {analysis_id}")
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(100, 100, 100)
    meta.add_run("\n")
    run2 = meta.add_run(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    run2.font.size = Pt(10)
    run2.font.color.rgb = RGBColor(100, 100, 100)

    doc.add_paragraph("")  # spacer

    # Corrected clauses
    for clause in result.clauses:
        if clause.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL):
            # High-risk clause with redlined version
            heading = doc.add_heading(f"[{clause.category.value}] - {clause.risk_level.value} RISK", level=2)

            # Original text (strikethrough style)
            orig_label = doc.add_paragraph()
            orig_run = orig_label.add_run("Original:")
            orig_run.bold = True
            orig_run.font.color.rgb = RGBColor(180, 0, 0)

            orig_para = doc.add_paragraph()
            orig_para.paragraph_format.left_indent = Inches(0.3)
            orig_text_run = orig_para.add_run(clause.clause_text)
            orig_text_run.font.color.rgb = RGBColor(180, 0, 0)
            orig_text_run.font.strike = True

            # Corrected text
            corr_label = doc.add_paragraph()
            corr_run = corr_label.add_run("Corrected:")
            corr_run.bold = True
            corr_run.font.color.rgb = RGBColor(0, 130, 0)

            corr_para = doc.add_paragraph()
            corr_para.paragraph_format.left_indent = Inches(0.3)
            corrected_text = clause.redlined_text if clause.redlined_text else clause.clause_text
            corr_text_run = corr_para.add_run(corrected_text)
            corr_text_run.font.color.rgb = RGBColor(0, 130, 0)

            # Recommendation
            if clause.recommendation:
                rec_label = doc.add_paragraph()
                rec_run = rec_label.add_run("Recommendation: ")
                rec_run.bold = True
                rec_run.font.size = Pt(9)
                rec_run2 = rec_label.add_run(clause.recommendation)
                rec_run2.font.size = Pt(9)
                rec_run2.font.color.rgb = RGBColor(80, 80, 80)

        else:
            # Low/Medium risk - just show the text
            heading = doc.add_heading(f"[{clause.category.value}]", level=3)
            para = doc.add_paragraph(clause.clause_text)
            if clause.risk_level == RiskLevel.MEDIUM:
                run_m = para.add_run(f"  (Medium Risk)")
                run_m.font.color.rgb = RGBColor(200, 150, 0)
                run_m.font.size = Pt(9)

        doc.add_paragraph("")  # spacer between clauses

    # Save to buffer
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={
            "Content-Disposition": f"attachment; filename=LexGuard_Corrected_{analysis_id}.docx"
        },
    )


# ──────────────────────────────────────────────
# Download report as PDF
# ──────────────────────────────────────────────

@router.get("/{analysis_id}/report-pdf")
async def download_report_pdf(analysis_id: str):
    """Download the full analysis report as a PDF file."""
    result = _get_analysis(analysis_id)

    try:
        from fpdf import FPDF
    except ImportError:
        raise HTTPException(
            status_code=500,
            detail="fpdf2 is not installed. Run: pip install fpdf2"
        )

    class PDF(FPDF):
        def header(self):
            self.set_font("Helvetica", "B", 10)
            self.set_text_color(100, 100, 100)
            self.cell(0, 8, "LexGuard V3 - Contract Risk Analysis Report", align="C",
                      new_x="LMARGIN", new_y="NEXT")
            self.set_draw_color(0, 102, 204)
            self.set_line_width(0.5)
            self.line(10, self.get_y(), 200, self.get_y())
            self.ln(6)

        def footer(self):
            self.set_y(-15)
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(150, 150, 150)
            self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C",
                      new_x="LMARGIN", new_y="NEXT")

    pdf = PDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # ---- Title Section ----
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 14, "LexGuard V3", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 14)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 8, "AI-Powered Contract Risk Analysis Report", align="C",
             new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    # Meta info
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(0, 5, f"Contract ID: {analysis_id}", align="C",
             new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 5, f"Contract Type: {result.contract_type.value}", align="C",
             new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 5, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
             align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)

    # ---- Risk Score Overview ----
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 10, "Risk Score Overview", new_x="LMARGIN", new_y="NEXT")

    # Score box
    score = result.overall_risk_score
    level = result.overall_risk_level.value

    if score >= 75:
        score_color = (220, 50, 50)
    elif score >= 50:
        score_color = (230, 150, 0)
    elif score >= 25:
        score_color = (200, 200, 0)
    else:
        score_color = (0, 160, 0)

    pdf.set_fill_color(*score_color)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 28)
    pdf.cell(50, 18, f"{score}", align="C", fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 14)
    pdf.cell(5, 18, "")
    pdf.cell(0, 18, f"/100  -  {level} RISK", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Stats row
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(60, 60, 60)
    pdf.cell(65, 7, f"Total Clauses: {result.total_clauses_count}", align="C")
    pdf.cell(65, 7, f"Flagged Clauses: {result.flagged_clauses_count}", align="C",
             new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)

    # ---- Executive Summary ----
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 10, "Executive Summary", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(40, 40, 40)
    pdf.multi_cell(0, 5, result.summary or "No summary available.")
    pdf.ln(6)

    # ---- Clause Analysis ----
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 10, "Clause-by-Clause Analysis", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    for clause in result.clauses:
        if pdf.get_y() > 250:
            pdf.add_page()

        if clause.risk_level == RiskLevel.CRITICAL:
            badge_color = (180, 0, 0)
            badge_text = "CRITICAL"
        elif clause.risk_level == RiskLevel.HIGH:
            badge_color = (220, 50, 50)
            badge_text = "HIGH"
        elif clause.risk_level == RiskLevel.MEDIUM:
            badge_color = (230, 150, 0)
            badge_text = "MEDIUM"
        else:
            badge_color = (0, 150, 0)
            badge_text = "LOW"

        # Category heading with risk badge
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(0, 51, 102)
        pdf.cell(120, 7, f"{clause.clause_id}  |  {clause.category.value}")

        # Risk badge
        pdf.set_fill_color(*badge_color)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(30, 7, badge_text, align="C", fill=True)

        # Score
        pdf.set_text_color(60, 60, 60)
        pdf.set_font("Helvetica", "", 9)
        pdf.cell(0, 7, f"  Score: {clause.risk_score}/10",
                 new_x="LMARGIN", new_y="NEXT")

        # Clause text
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(80, 80, 80)
        text_preview = clause.clause_text[:300] + ("..." if len(clause.clause_text) > 300 else "")
        pdf.multi_cell(0, 4.5, text_preview)
        pdf.ln(1)

        # Risk reason
        if clause.risk_reason:
            pdf.set_font("Helvetica", "B", 9)
            pdf.set_text_color(180, 0, 0)
            pdf.cell(0, 5, f"Risk: {clause.risk_reason}",
                     new_x="LMARGIN", new_y="NEXT")

        # Recommendation
        if clause.recommendation:
            pdf.set_font("Helvetica", "B", 9)
            pdf.set_text_color(0, 100, 0)
            pdf.cell(0, 5, f"Recommendation: {clause.recommendation}",
                     new_x="LMARGIN", new_y="NEXT")

        # Legal reference
        if clause.legal_reference:
            pdf.set_font("Helvetica", "I", 8)
            pdf.set_text_color(100, 100, 180)
            pdf.cell(0, 5, f"Legal Ref: {clause.legal_reference}",
                     new_x="LMARGIN", new_y="NEXT")

        # Separator
        pdf.set_draw_color(200, 200, 200)
        pdf.line(10, pdf.get_y() + 2, 200, pdf.get_y() + 2)
        pdf.ln(5)

    # ---- Recommendations ----
    if result.recommendations:
        if pdf.get_y() > 230:
            pdf.add_page()

        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(0, 51, 102)
        pdf.cell(0, 10, "Key Recommendations", new_x="LMARGIN", new_y="NEXT")

        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(40, 40, 40)
        for i, rec in enumerate(result.recommendations, 1):
            pdf.multi_cell(0, 5, f"{i}. {rec}")
            pdf.ln(2)

    # ---- Indian Law Notes ----
    if result.indian_law_notes:
        if pdf.get_y() > 240:
            pdf.add_page()

        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(0, 51, 102)
        pdf.cell(0, 10, "Applicable Indian Law", new_x="LMARGIN", new_y="NEXT")

        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(40, 40, 40)
        pdf.multi_cell(0, 5, result.indian_law_notes)

    # Output
    buffer = io.BytesIO()
    pdf.output(buffer)
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=LexGuard_Report_{analysis_id}.pdf"
        },
    )


# ──────────────────────────────────────────────
# Internal: Core analysis logic
# ──────────────────────────────────────────────

def _analyze_text(text: str, contract_type: ContractType) -> AnalysisResult:
    """Run the full analysis pipeline on contract text."""
    contract_id = f"ctr_{uuid.uuid4().hex[:8]}"

    # Segment into clauses
    try:
        clauses = segment_clauses(text)
    except Exception:
        clauses = [text]

    # Analyze each clause
    clause_analyses = []
    total_risk_score = 0.0
    flagged_count = 0

    for i, clause in enumerate(clauses):
        # Handle both string and dict clause formats
        if isinstance(clause, dict):
            clause_text = clause.get("text", clause.get("clause", str(clause)))
        else:
            clause_text = str(clause)

        analysis = _analyze_single_clause(i, clause_text)
        clause_analyses.append(analysis)
        total_risk_score += analysis.risk_score
        if analysis.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL):
            flagged_count += 1

    # Generate redlines for high-risk clauses
    clause_analyses = generate_redlines(clause_analyses, contract_type.value)

    # Calculate overall risk
    num_clauses = len(clause_analyses) or 1
    avg_risk = total_risk_score / num_clauses

    if avg_risk >= 7.5:
        overall_level = RiskLevel.CRITICAL
    elif avg_risk >= 5.0:
        overall_level = RiskLevel.HIGH
    elif avg_risk >= 2.5:
        overall_level = RiskLevel.MEDIUM
    else:
        overall_level = RiskLevel.LOW

    # Build summary
    summary = _generate_summary(clause_analyses, contract_type)

    # Build recommendations
    recommendations = []
    for ca in clause_analyses:
        if ca.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL) and ca.recommendation:
            recommendations.append(f"[{ca.category.value}] {ca.recommendation}")

    # Indian law notes
    indian_notes = _indian_law_notes(clause_analyses)

    return AnalysisResult(
        contract_id=contract_id,
        contract_type=contract_type,
        clauses=clause_analyses,
        overall_risk_score=round(avg_risk * 10, 1),
        overall_risk_level=overall_level,
        summary=summary,
        recommendations=recommendations[:10],
        flagged_clauses_count=flagged_count,
        total_clauses_count=len(clause_analyses),
        indian_law_notes=indian_notes,
    )


def _analyze_single_clause(index: int, text: str) -> ClauseAnalysis:
    """Analyze a single clause — uses LLM if available, else rule-based."""
    llm = get_llm_client()
    if llm and llm.is_available:
        try:
            llm_result = llm.analyze_clause(text)
            if llm_result and isinstance(llm_result, dict):
                return _llm_result_to_clause(index, text, llm_result)
        except Exception as e:
            logger.warning(f"LLM analysis failed for clause {index}: {e}")

    return _rule_based_analyze(index, text)


def _llm_result_to_clause(index: int, text: str, result: dict) -> ClauseAnalysis:
    """Convert LLM analysis result to ClauseAnalysis model."""
    risk_str = result.get("risk_level", "LOW").upper()
    try:
        risk_level = RiskLevel(risk_str)
    except ValueError:
        risk_level = RiskLevel.LOW

    cat_str = result.get("category", "GENERAL").upper()
    try:
        category = ClauseCategory(cat_str)
    except ValueError:
        category = ClauseCategory.GENERAL

    score = result.get("risk_score", 0)
    # Normalize to 0-10 if LLM returns 0-100
    if score > 10:
        score = score / 10.0

    return ClauseAnalysis(
        clause_id=f"clause_{index+1}",
        clause_text=text,
        category=category,
        risk_level=risk_level,
        risk_score=float(score),
        risk_reason=result.get("risk_reason", ""),
        recommendation=result.get("recommendation", ""),
        is_standard=bool(result.get("is_standard", True)),
        legal_reference=result.get("legal_reference"),
    )


def _rule_based_analyze(index: int, text: str) -> ClauseAnalysis:
    """Rule-based clause analysis (original fallback)."""
    text_lower = text.lower()
    category = _detect_category(text_lower)
    risk_score = 0.0
    risk_level = RiskLevel.LOW
    risk_reason = ""
    recommendation = ""
    is_standard = True
    legal_ref = None

    if category == ClauseCategory.LIABILITY:
        if any(w in text_lower for w in ["unlimited liability", "solely liable", "all damages"]):
            risk_score = 8.0
            risk_level = RiskLevel.HIGH
            risk_reason = "Unlimited or one-sided liability clause detected."
            recommendation = "Cap liability at contract value. Exclude indirect/consequential damages."
            is_standard = False
            legal_ref = "Indian Contract Act 1872, Sec 73"
        elif "liability" in text_lower:
            risk_score = 3.0
            risk_level = RiskLevel.MEDIUM
            risk_reason = "Liability clause present — verify caps and exclusions."
            recommendation = "Ensure liability is capped and mutual."
    elif category == ClauseCategory.TERMINATION:
        if any(w in text_lower for w in ["terminate at will", "sole discretion", "without cause"]):
            risk_score = 7.0
            risk_level = RiskLevel.HIGH
            risk_reason = "One-sided termination rights detected."
            recommendation = "Add mutual termination rights with reasonable notice period."
            is_standard = False
            legal_ref = "Indian Contract Act 1872, Sec 39"
        elif "terminat" in text_lower:
            risk_score = 2.5
            risk_level = RiskLevel.MEDIUM
            risk_reason = "Termination clause present — check for balance."
            recommendation = "Verify notice period and cure provisions are mutual."
    elif category == ClauseCategory.INDEMNIFICATION:
        if any(w in text_lower for w in ["indemnify against all", "hold harmless from any"]):
            risk_score = 7.5
            risk_level = RiskLevel.HIGH
            risk_reason = "Broad indemnification obligation detected."
            recommendation = "Limit indemnification to negligence/willful misconduct. Make mutual."
            is_standard = False
        elif "indemnif" in text_lower:
            risk_score = 3.5
            risk_level = RiskLevel.MEDIUM
            risk_reason = "Indemnification clause present — verify scope."
            recommendation = "Ensure indemnification is mutual and capped."
    elif category == ClauseCategory.NON_COMPETE:
        risk_score = 6.5
        risk_level = RiskLevel.HIGH
        risk_reason = "Non-compete clause may be void under Indian Contract Act Sec 27."
        recommendation = "Replace with narrower non-solicitation clause. Limit duration to 6-12 months."
        is_standard = False
        legal_ref = "Indian Contract Act 1872, Sec 27"
    elif category == ClauseCategory.CONFIDENTIALITY:
        if any(w in text_lower for w in ["perpetual confidentiality", "never disclose"]):
            risk_score = 5.5
            risk_level = RiskLevel.MEDIUM
            risk_reason = "Overly broad or perpetual confidentiality obligation."
            recommendation = "Limit confidentiality duration to 2-3 years with clear exclusions."
        else:
            risk_score = 2.0
            risk_level = RiskLevel.LOW
            risk_reason = "Standard confidentiality clause."
    elif category == ClauseCategory.DISPUTE_RESOLUTION:
        if any(w in text_lower for w in ["foreign jurisdiction", "governed by laws of", "courts of"]):
            risk_score = 6.0
            risk_level = RiskLevel.MEDIUM
            risk_reason = "Dispute resolution may involve foreign jurisdiction."
            recommendation = "Use Indian arbitration under Arbitration & Conciliation Act 1996."
            legal_ref = "Arbitration & Conciliation Act 1996"
        else:
            risk_score = 2.0
            risk_level = RiskLevel.LOW
            risk_reason = "Dispute resolution clause present."
    elif category == ClauseCategory.PAYMENT:
        if any(w in text_lower for w in ["no late fee", "penalty of", "forfeiture"]):
            risk_score = 5.0
            risk_level = RiskLevel.MEDIUM
            risk_reason = "Payment terms may be unfavorable."
            recommendation = "Specify Net 30/45 terms with 1.5% monthly late fee and GST compliance."
        else:
            risk_score = 1.5
            risk_level = RiskLevel.LOW
            risk_reason = "Payment terms present."
    else:
        risk_score = 1.0
        risk_level = RiskLevel.LOW
        risk_reason = "Standard clause — no significant risks identified."

    return ClauseAnalysis(
        clause_id=f"clause_{index+1}",
        clause_text=text,
        category=category,
        risk_level=risk_level,
        risk_score=risk_score,
        risk_reason=risk_reason,
        recommendation=recommendation,
        is_standard=is_standard,
        legal_reference=legal_ref,
    )


def _detect_category(text: str) -> ClauseCategory:
    """Detect clause category from text content."""
    category_keywords = {
        ClauseCategory.LIABILITY: ["liability", "liable", "damages", "responsible for"],
        ClauseCategory.TERMINATION: ["terminat", "end this agreement", "cancel", "cease"],
        ClauseCategory.PAYMENT: ["payment", "pay", "fee", "compensation", "invoice", "gst"],
        ClauseCategory.INDEMNIFICATION: ["indemnif", "hold harmless", "defend against"],
        ClauseCategory.CONFIDENTIALITY: ["confidenti", "non-disclosure", "proprietary information", "trade secret"],
        ClauseCategory.INTELLECTUAL_PROPERTY: ["intellectual property", "copyright", "patent", "trademark", "ip rights"],
        ClauseCategory.DISPUTE_RESOLUTION: ["dispute", "arbitrat", "mediat", "jurisdiction", "governing law"],
        ClauseCategory.FORCE_MAJEURE: ["force majeure", "act of god", "unforeseeable", "uncontrollable"],
        ClauseCategory.NON_COMPETE: ["non-compete", "noncompete", "not compete", "restrict from"],
        ClauseCategory.AMENDMENT: ["amend", "modif", "change to this", "alter this agreement"],
        ClauseCategory.ASSIGNMENT: ["assign", "transfer", "delegate"],
        ClauseCategory.WARRANTIES: ["warrant", "guarantee", "represent"],
        ClauseCategory.DATA_PROTECTION: ["data protection", "personal data", "privacy", "dpdpa", "it act"],
        ClauseCategory.GOVERNING_LAW: ["governed by", "laws of india", "indian law", "bharatiya"],
        ClauseCategory.SEVERABILITY: ["severab", "invalid provision", "unenforceable"],
    }
    for category, keywords in category_keywords.items():
        for kw in keywords:
            if kw in text:
                return category
    return ClauseCategory.GENERAL


def _generate_summary(clauses: List[ClauseAnalysis], contract_type: ContractType) -> str:
    """Generate a summary of the analysis."""
    total = len(clauses)
    flagged = sum(1 for c in clauses if c.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL))
    categories = set(c.category.value for c in clauses if not c.is_standard)

    if flagged == 0:
        return (
            f"This {contract_type.value} contract appears relatively balanced with {total} clauses analyzed. "
            f"No high-risk clauses were detected. Standard review recommended before signing."
        )
    else:
        cat_str = ", ".join(sorted(categories)) if categories else "general"
        return (
            f"Analysis of {total} clauses in this {contract_type.value} contract found {flagged} high-risk clauses. "
            f"Areas of concern: {cat_str}. "
            f"Key issues include unfavorable terms and potential conflicts with Indian contract law. "
            f"Detailed recommendations are provided for each flagged clause."
        )


def _indian_law_notes(clauses: List[ClauseAnalysis]) -> str:
    """Generate Indian law applicability notes."""
    notes = []
    for c in clauses:
        if c.legal_reference:
            notes.append(f"{c.category.value}: {c.legal_reference}")

    if not notes:
        return "Standard Indian Contract Act 1872 provisions apply."

    return "Applicable Indian laws: " + "; ".join(notes)