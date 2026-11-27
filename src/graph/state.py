from operator import add
from typing import Annotated, TypedDict

from src.graph.contracts import RejectionReason, WorkflowOutcome


class AgentState(TypedDict, total=False):
    """
    Graph state.

    Attributes:
    -----------
    question: str
    question_status: list
    question_valid: bool
    on_topic: bool
    prompt: str
    llm_output: str
    documents: List[str]
    answer_status: list
    answer_valid: bool
    llm_output: str
    prompt: str
    answer_valid: bool
    answer_status: list

    """

    question: str
    input_safety_decisions: Annotated[list, add]
    question_valid: bool
    on_topic: bool
    prompt: str
    llm_output: str
    documents: list[str]
    output_safety_decisions: Annotated[list, add]
    answer_valid: bool
    outcome: WorkflowOutcome
    reason: RejectionReason
    answer: str
