"""Pydantic v2 contracts for the LangGraph AP Auditor Agent and execution traces."""

from typing import Literal
from pydantic import BaseModel, Field


class TraceStep(BaseModel):
    """Single deterministic or LLM step logged in the agent execution trace."""
    node: str
    tool: str
    status: Literal["OK", "SKIPPED", "ERROR"] = "OK"
    duration_ms: float
    summary: str
    timestamp: str


class VisionRecoveryResult(BaseModel):
    """Structured output from Gemini Vision when recovering a logo-only vendor name."""
    recovered_vendor_name: str | None = Field(
        default=None,
        description="Seller/vendor name read from the invoice header/logo. Null if genuinely unreadable.",
    )
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence score between 0.0 and 1.0.")
    evidence_note: str = Field(description="Brief note on where on the page the vendor name appeared.")


class AuditVerdict(BaseModel):
    """Final CFO-ready audit verdict grounded strictly in verified tool outputs."""
    invoice_id: str
    action: Literal["APPROVE", "HOLD_FOR_REVIEW", "REJECT", "REQUEST_VENDOR_INFO"]
    risk_level: Literal["LOW", "MEDIUM", "HIGH"]
    rationale: str = Field(description="Concise 2-4 sentence explanation citing exact tool facts.")
    evidence_cited: list[str] = Field(
        default_factory=list,
        description="Specific flags, dates, amounts, or peer invoice IDs backing this verdict.",
    )
    recommended_next_step: str = Field(description="Concrete action for the AP analyst.")