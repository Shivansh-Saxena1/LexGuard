"""
LexGuard V3 - Data Models and Schemas
All Pydantic models used across the application.
"""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime


# ──────────────────────────────────────────────
# Enums (must come first - used by everything else)
# ──────────────────────────────────────────────

class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class ClauseCategory(str, Enum):
    LIABILITY = "LIABILITY"
    TERMINATION = "TERMINATION"
    PAYMENT = "PAYMENT"
    INDEMNIFICATION = "INDEMNIFICATION"
    CONFIDENTIALITY = "CONFIDENTIALITY"
    INTELLECTUAL_PROPERTY = "INTELLECTUAL_PROPERTY"
    DISPUTE_RESOLUTION = "DISPUTE_RESOLUTION"
    FORCE_MAJEURE = "FORCE_MAJEURE"
    WARRANTIES = "WARRANTIES"
    AMENDMENT = "AMENDMENT"
    ASSIGNMENT = "ASSIGNMENT"
    GOVERNING_LAW = "GOVERNING_LAW"
    SEVERABILITY = "SEVERABILITY"
    NON_COMPETE = "NON_COMPETE"
    DATA_PROTECTION = "DATA_PROTECTION"
    GENERAL = "GENERAL"


class ContractType(str, Enum):
    EMPLOYMENT = "EMPLOYMENT"
    SERVICE_AGREEMENT = "SERVICE_AGREEMENT"
    NDA = "NDA"
    LEASE = "LEASE"
    SALES = "SALES"
    PARTNERSHIP = "PARTNERSHIP"
    LICENSING = "LICENSING"
    CONSULTING = "CONSULTING"
    FREELANCE = "FREELANCE"
    LOAN = "LOAN"
    INSURANCE = "INSURANCE"
    RENTAL = "RENTAL"
    VENDOR = "VENDOR"
    SOFTWARE_LICENSE = "SOFTWARE_LICENSE"
    OTHER = "OTHER"


class ExportFormat(str, Enum):
    PDF = "PDF"
    DOCX = "DOCX"
    JSON = "JSON"
    CSV = "CSV"
    HTML = "HTML"


class AnalysisStatus(str, Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


# ──────────────────────────────────────────────
# Clause-level models (must come before AnalysisResult)
# ──────────────────────────────────────────────

class ClauseAnalysis(BaseModel):
    clause_id: str = Field(..., description="Unique identifier for the clause")
    clause_text: str = Field(..., description="Original text of the clause")
    category: ClauseCategory = Field(default=ClauseCategory.GENERAL)
    risk_level: RiskLevel = Field(default=RiskLevel.LOW)
    risk_score: float = Field(default=0.0, ge=0.0, le=100)
    risk_reason: str = Field(default="")
    recommendation: str = Field(default="")
    original_clause: Optional[str] = Field(default=None)
    redlined_text: Optional[str] = Field(default=None)
    is_standard: bool = Field(default=True)
    legal_reference: Optional[str] = Field(default=None)


class ClauseComparison(BaseModel):
    clause_id: str = Field(...)
    original_text: str = Field(...)
    revised_text: str = Field(...)
    risk_change: str = Field(default="unchanged")
    category: ClauseCategory = Field(default=ClauseCategory.GENERAL)
    original_risk: RiskLevel = Field(default=RiskLevel.LOW)
    revised_risk: RiskLevel = Field(default=RiskLevel.LOW)
    summary: str = Field(default="")


class RiskAssessment(BaseModel):
    risk_level: RiskLevel = Field(default=RiskLevel.LOW)
    risk_score: float = Field(default=0.0, ge=0.0, le=10.0)
    risk_factors: List[str] = Field(default_factory=list)
    mitigation_suggestions: List[str] = Field(default_factory=list)
    indian_law_compliance: Optional[str] = Field(default=None)
    details: Optional[Dict[str, Any]] = Field(default=None)
    flags: List[str] = Field(default_factory=list)
    plain_english: str = Field(default="")
    one_sided: bool = Field(default=False)


class ContractFileInfo(BaseModel):
    filename: str = Field(...)
    file_type: str = Field(default="txt")
    file_size: int = Field(default=0)
    num_pages: Optional[int] = Field(default=None)
    uploaded_at: datetime = Field(default_factory=datetime.now)


# ──────────────────────────────────────────────
# Contract-level models
# ──────────────────────────────────────────────

class AnalysisResult(BaseModel):
    contract_id: str = Field(...)
    contract_type: ContractType = Field(default=ContractType.OTHER)
    file_info: Optional[ContractFileInfo] = Field(default=None)
    clauses: List[ClauseAnalysis] = Field(default_factory=list)
    overall_risk_score: float = Field(default=0.0, ge=0.0, le=100)  
    overall_risk_level: RiskLevel = Field(default=RiskLevel.LOW)
    summary: str = Field(default="")
    recommendations: List[str] = Field(default_factory=list)
    flagged_clauses_count: int = Field(default=0)
    total_clauses_count: int = Field(default=0)
    analyzed_at: datetime = Field(default_factory=datetime.now)
    indian_law_notes: Optional[str] = Field(default=None)


# ──────────────────────────────────────────────
# Request models
# ──────────────────────────────────────────────

class AnalysisRequest(BaseModel):
    contract_text: str = Field(...)
    contract_type: Optional[ContractType] = Field(default=None)
    language: str = Field(default="en")
    detail_level: str = Field(default="standard")


class BatchAnalysisRequest(BaseModel):
    contracts: List[AnalysisRequest] = Field(...)
    parallel: bool = Field(default=True)


class CompareRequest(BaseModel):
    original_text: str = Field(...)
    revised_text: str = Field(...)
    contract_type: Optional[ContractType] = Field(default=None)


# ──────────────────────────────────────────────
# Response models
# ──────────────────────────────────────────────

class AnalysisResponse(BaseModel):
    success: bool = Field(default=True)
    message: str = Field(default="Analysis completed")
    result: Optional[AnalysisResult] = Field(default=None)


class BatchAnalysisResponse(BaseModel):
    success: bool = Field(default=True)
    message: str = Field(default="Batch analysis completed")
    results: List[AnalysisResult] = Field(default_factory=list)
    total_processed: int = Field(default=0)
    total_flagged: int = Field(default=0)


class CompareResponse(BaseModel):
    success: bool = Field(default=True)
    message: str = Field(default="Comparison completed")
    comparisons: List[ClauseComparison] = Field(default_factory=list)
    overall_change: str = Field(default="unchanged")
    original_risk: RiskLevel = Field(default=RiskLevel.LOW)
    revised_risk: RiskLevel = Field(default=RiskLevel.LOW)


class ExportResponse(BaseModel):
    success: bool = Field(default=True)
    message: str = Field(default="Export completed")
    file_path: Optional[str] = Field(default=None)
    file_content: Optional[str] = Field(default=None)
    format: ExportFormat = Field(default=ExportFormat.PDF)
    filename: str = Field(default="analysis_report")


# ──────────────────────────────────────────────
# System models
# ──────────────────────────────────────────────

class HealthResponse(BaseModel):
    model_config = {"protected_namespaces": ()}
    status: str = Field(default="healthy")
    version: str = Field(default="3.0.0")
    model_loaded: bool = Field(default=False)
    vector_store_ready: bool = Field(default=False)
    timestamp: datetime = Field(default_factory=datetime.now)


class ErrorResponse(BaseModel):
    success: bool = Field(default=False)
    error: str = Field(...)
    detail: Optional[str] = Field(default=None)
    error_code: Optional[str] = Field(default=None)


class ChatRequest(BaseModel):
    message: str = Field(...)
    contract_id: Optional[str] = Field(default=None)
    conversation_history: List[Dict[str, str]] = Field(default_factory=list)


class ChatResponse(BaseModel):
    success: bool = Field(default=True)
    reply: str = Field(default="")
    sources: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)