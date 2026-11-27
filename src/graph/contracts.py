"""Typed outcomes shared by graph nodes and the API boundary."""

from enum import StrEnum

from pydantic import BaseModel


class WorkflowOutcome(StrEnum):
    ANSWERED = "answered"
    REJECTED_INPUT = "rejected_input"
    OUT_OF_SCOPE = "out_of_scope"
    NO_EVIDENCE = "no_evidence"
    OUTPUT_REJECTED = "output_rejected"
    DEPENDENCY_UNAVAILABLE = "dependency_unavailable"


class RejectionReason(StrEnum):
    PROMPT_INJECTION = "prompt_injection"
    TOXICITY = "toxicity"
    TOKEN_LIMIT = "token_limit"
    SCANNER_ERROR = "scanner_error"
    SCANNER_RESULT_MISSING = "scanner_result_missing"
    OFF_TOPIC = "off_topic"
    NO_EVIDENCE = "no_evidence"
    OUTPUT_SAFETY = "output_safety"
    DEPENDENCY_FAILURE = "dependency_failure"


class WorkflowResult(BaseModel):
    outcome: WorkflowOutcome
    reason: RejectionReason | None = None
    answer: str
