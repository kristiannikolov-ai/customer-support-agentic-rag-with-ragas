"""HTTP request and response contracts."""

from pydantic import BaseModel, Field

from src.graph.contracts import RejectionReason, WorkflowOutcome


class AnswerRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


class AnswerResponse(BaseModel):
    answer: str
    outcome: WorkflowOutcome
    reason: RejectionReason | None = None
