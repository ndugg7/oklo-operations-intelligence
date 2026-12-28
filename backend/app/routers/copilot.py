"""Employee Operations Copilot API routes."""

from __future__ import annotations

from fastapi import APIRouter
from app.copilot import EXAMPLE_QUESTIONS, answer_copilot_query
from app.schemas import CopilotQueryRequest, CopilotQueryResponse

router = APIRouter(prefix="/api/copilot", tags=["Employee Operations Copilot"])


@router.get("/examples")
def list_example_questions():
    return {"examples": EXAMPLE_QUESTIONS}


@router.post("/query", response_model=CopilotQueryResponse)
def query_copilot(payload: CopilotQueryRequest):
    return answer_copilot_query(payload)
