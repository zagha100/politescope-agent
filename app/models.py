from typing import Optional, List
from pydantic import BaseModel, Field
from app.taxonomy import (
    OffenseStatus,
    TargetType,
    TargetBasis,
    PragmaticStrategy,
    Explicitness,
    Severity,
)

class ClassificationInput(BaseModel):
    text: str = Field(..., description="The short social-media-style post, comment, or reply to analyze.")
    platform_context: Optional[str] = Field(None, description="Optional context about the platform name or rules.")
    previous_post_or_thread_context: Optional[str] = Field(None, description="Optional previous message or post context.")
    speaker_role: Optional[str] = Field(None, description="Optional role/persona of the speaker.")
    target_context: Optional[str] = Field(None, description="Optional background on who/what the text is directed at.")

class AgentAuditTrail(BaseModel):
    agent_name: str = Field(..., description="Name of the agent.")
    decision_trace: str = Field(..., description="The internal rules and checks executed by the agent.")
    short_rationale_summary: str = Field(..., description="Concise, user-facing summary explaining the agent's specific outcome.")

class FinalReport(BaseModel):
    offense_status: OffenseStatus
    target_type: TargetType
    target_basis: TargetBasis
    pragmatic_strategy: PragmaticStrategy
    explicitness: Explicitness
    severity: Severity
    human_review: bool
    prompt_injection_attempt: bool
    explanation: str = Field(..., description="The visible classification explanation summarizing why these labels were assigned.")
    evidence_phrase: Optional[str] = Field(None, description="Clean, non-graphic snippet from input confirming the label (if safe to show).")
    human_review_reason: Optional[str] = Field(None, description="Reason human review is flagged, if applicable.")
    safer_rewrite: Optional[str] = Field(None, description="A suggested polite, safe alternative if the text is classified as abusive or potentially abusive.")
    audit_trail: List[AgentAuditTrail] = Field(default_factory=list, description="Step-by-step agent audit trail representing decisions.")
