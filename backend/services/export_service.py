"""
LexGuard V3 - Export Service
Export analysis results to various formats.
"""

import json
import csv
import os
from datetime import datetime
from typing import Optional

from models.schemas import AnalysisResult, ExportFormat, ExportResponse


def export_analysis(
    result: AnalysisResult,
    fmt: ExportFormat = ExportFormat.JSON,
    output_dir: str = "exports",
) -> ExportResponse:
    """Export analysis result to the specified format."""

    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_filename = f"analysis_{result.contract_id}_{timestamp}"

    if fmt == ExportFormat.JSON:
        return _export_json(result, output_dir, base_filename)
    elif fmt == ExportFormat.CSV:
        return _export_csv(result, output_dir, base_filename)
    elif fmt == ExportFormat.HTML:
        return _export_html(result, output_dir, base_filename)
    elif fmt == ExportFormat.PDF:
        return _export_html(result, output_dir, base_filename)  # PDF falls back to HTML
    elif fmt == ExportFormat.DOCX:
        return _export_html(result, output_dir, base_filename)  # DOCX falls back to HTML
    else:
        return _export_json(result, output_dir, base_filename)


def _export_json(result: AnalysisResult, output_dir: str, base_filename: str) -> ExportResponse:
    filepath = os.path.join(output_dir, f"{base_filename}.json")
    data = result.model_dump() if hasattr(result, 'model_dump') else result.dict()
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str, ensure_ascii=False)

    return ExportResponse(
        success=True,
        message="JSON export completed",
        file_path=filepath,
        format=ExportFormat.JSON,
        filename=f"{base_filename}.json",
    )


def _export_csv(result: AnalysisResult, output_dir: str, base_filename: str) -> ExportResponse:
    filepath = os.path.join(output_dir, f"{base_filename}.csv")
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Clause ID", "Category", "Risk Level", "Risk Score", "Risk Reason", "Recommendation"])
        for clause in result.clauses:
            writer.writerow([
                clause.clause_id,
                clause.category.value,
                clause.risk_level.value,
                clause.risk_score,
                clause.risk_reason,
                clause.recommendation,
            ])

    return ExportResponse(
        success=True,
        message="CSV export completed",
        file_path=filepath,
        format=ExportFormat.CSV,
        filename=f"{base_filename}.csv",
    )


def _export_html(result: AnalysisResult, output_dir: str, base_filename: str) -> ExportResponse:
    filepath = os.path.join(output_dir, f"{base_filename}.html")

    risk_colors = {"LOW": "#28a745", "MEDIUM": "#ffc107", "HIGH": "#fd7e14", "CRITICAL": "#dc3545"}
    color = risk_colors.get(result.overall_risk_level.value, "#6c757d")

    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>LexGuard Report</title>
<style>
body {{ font-family: Arial, sans-serif; margin: 40px; background: #f8f9fa; }}
.container {{ max-width: 900px; margin: auto; background: white; padding: 30px; border-radius: 8px; }}
h1 {{ color: #1a1a2e; }} h2 {{ color: #16213e; border-bottom: 2px solid #0f3460; padding-bottom: 5px; }}
.clause {{ border-left: 4px solid #ccc; padding: 10px 14px; margin: 8px 0; background: #f8f9fa; }}
.badge {{ display: inline-block; padding: 2px 8px; border-radius: 10px; color: white; font-size: 0.8em; font-weight: bold; }}
</style></head><body><div class="container">
<h1>LexGuard Analysis Report</h1>
<p>Contract: {result.contract_id} | Type: {result.contract_type.value}</p>
<h2>Overall Risk: <span class="badge" style="background:{color}">{result.overall_risk_level.value}</span> ({result.overall_risk_score}/10)</h2>
<p>{result.summary}</p>
<h2>Clauses ({result.total_clauses_count} total, {result.flagged_clauses_count} flagged)</h2>
"""
    for c in result.clauses:
        cc = risk_colors.get(c.risk_level.value, "#6c757d")
        html += f"""<div class="clause">
<strong>{c.category.value}</strong> <span class="badge" style="background:{cc}">{c.risk_level.value}</span> ({c.risk_score}/10)
<p>{c.risk_reason}</p><p><i>Fix: {c.recommendation}</i></p></div>\n"""

    if result.recommendations:
        html += "<h2>Top Recommendations</h2><ul>"
        for r in result.recommendations:
            html += f"<li>{r}</li>"
        html += "</ul>"

    html += "</div></body></html>"

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)

    fmt = ExportFormat.HTML
    return ExportResponse(
        success=True,
        message="HTML export completed",
        file_path=filepath,
        format=fmt,
        filename=f"{base_filename}.html",
    )