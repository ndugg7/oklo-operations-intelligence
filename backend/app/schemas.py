"""Pydantic schemas for Operations Intelligence API."""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field, field_validator


class CopilotQueryRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=600)
    include_superseded: bool = False
    department_context: str | None = Field(default=None, max_length=64)

    @field_validator("question")
    @classmethod
    def strip_question(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 3:
            raise ValueError("Question must contain at least 3 non-whitespace characters.")
        return cleaned


class PolicyCitation(BaseModel):
    doc_id: str
    doc_type: str
    title: str
    section: str
    version: str
    effective_date: str
    status: str
    department: str
    excerpt: str
    relevance_score: float


class PolicyVersionInfo(BaseModel):
    primary_policy_id: str | None = None
    version: str | None = None
    effective_date: str | None = None
    status: str | None = None
    superseded_versions_excluded: list[dict[str, str]] = Field(default_factory=list)


class EscalationGuidance(BaseModel):
    requires_human_review: bool
    target_department: str
    reason: str


class CopilotQueryResponse(BaseModel):
    question: str
    query_category: str
    abstained: bool
    abstention_reason: str | None = None
    engine_mode: Literal["deterministic_hybrid_rag", "gemini_assisted_synthesis"]
    engine_disclosure: str
    concise_answer: str
    policy_requirements: list[str]
    applicable_exceptions: list[str]
    citations: list[PolicyCitation]
    policy_version_info: PolicyVersionInfo
    recommended_next_action: str
    escalation_guidance: EscalationGuidance
    analytical_evidence: dict[str, Any] | None = None
    disclaimer: str
