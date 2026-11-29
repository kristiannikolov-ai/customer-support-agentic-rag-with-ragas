from typing import Any

from src.graph.contracts import RejectionReason, WorkflowOutcome
from src.graph.state import AgentState
from src.retrieval.service import RetrievalService


def retrieve(state: AgentState, faiss_retriever) -> dict[str, Any]:
    """
    Retrieve documents from the FAISS index.

    Args:
        state (AgentState): The graph state.

    Returns:
        Dict[str, Any]: The updated graph state.
    """

    # Retrieve the question
    question = state["question"]

    # Retrieve documents
    result = RetrievalService(faiss_retriever).retrieve(question)
    if not result.has_evidence:
        return {
            "documents": [],
            "outcome": WorkflowOutcome.NO_EVIDENCE,
            "reason": RejectionReason.NO_EVIDENCE,
            "answer": "I could not find support information to answer that safely.",
        }
    return {"documents": [item.content for item in result.evidence]}
