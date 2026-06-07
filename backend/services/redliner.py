"""
LexGuard V3 - Redliner Service
Generate suggested revisions for risky contract clauses.
"""

from typing import List
from models.schemas import ClauseAnalysis, RiskLevel


def generate_redlines(clauses: List[ClauseAnalysis], contract_type: str = "GENERAL") -> List[ClauseAnalysis]:
    """Generate redlined text for high-risk clauses."""
    for clause in clauses:
        if clause.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL):
            clause.redlined_text = _suggest_revision(clause)
    return clauses


def _suggest_revision(clause: ClauseAnalysis) -> str:
    """Generate a suggested revision for a flagged clause."""
    cat = clause.category.value
    revisions = {
        "LIABILITY": "Limit liability to contract value. Exclude indirect/consequential damages. Add mutual liability cap.",
        "TERMINATION": "Ensure mutual termination rights with 30-60 day notice. Add cure period for material breach.",
        "INDEMNIFICATION": "Make indemnification mutual. Cap at contract value. Limit to negligence/willful misconduct.",
        "NON_COMPETE": "May be void under Indian Contract Act Sec 27. Replace with non-solicitation clause limited to 6-12 months.",
        "CONFIDENTIALITY": "Limit duration to 2-3 years. Add standard exclusions (public info, independently developed).",
        "DISPUTE_RESOLUTION": "Use Indian arbitration under Arbitration & Conciliation Act 1996. Add mediation step first.",
        "PAYMENT": "Specify Net 30/45 terms with 1.5% monthly late fee. Add GST compliance clause.",
    }
    return revisions.get(cat, f"Review and negotiate this clause for balanced terms. {clause.recommendation}")