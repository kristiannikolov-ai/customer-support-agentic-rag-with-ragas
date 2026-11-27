"""Graph-based workflow construction for the assistant."""

from collections.abc import Callable, Mapping
from functools import partial
from typing import Any

from langgraph.graph import END, START, StateGraph

from src.graph.state import AgentState
from src.graph.contracts import RejectionReason, WorkflowOutcome


def _dependency_safe(
    node: Callable[..., dict[str, Any]],
) -> Callable[..., dict[str, Any]]:
    """Convert an unavailable runtime dependency into a terminal workflow result."""

    def run(state: dict[str, Any]) -> dict[str, Any]:
        try:
            return node(state)
        except Exception:
            return {
                "outcome": WorkflowOutcome.DEPENDENCY_UNAVAILABLE,
                "reason": RejectionReason.DEPENDENCY_FAILURE,
                "answer": "I am unable to access the support service right now.",
            }

    return run


def _default_nodes() -> dict[str, Callable[..., dict[str, Any]]]:
    """Load runtime node implementations only when a production workflow starts."""
    from src.graph.answer_check_node import (
        answer_check_node,
        check_language_same,
        check_relevance,
        check_sentiment,
    )
    from src.graph.answer_node import answer_node
    from src.graph.docs_grader_node import grade_documents_node
    from src.graph.question_check_node import (
        question_check_node,
        scan_prompt_injection,
        scan_token_limit,
        scan_toxicity,
    )
    from src.graph.topic_check_node import topic_classifier

    return {
        "answer_check_node": answer_check_node,
        "answer_node": answer_node,
        "check_language_same": check_language_same,
        "check_relevance": check_relevance,
        "check_sentiment": check_sentiment,
        "grade_documents_node": grade_documents_node,
        "question_check_node": question_check_node,
        "scan_prompt_injection": scan_prompt_injection,
        "scan_token_limit": scan_token_limit,
        "scan_toxicity": scan_toxicity,
        "topic_classifier": topic_classifier,
    }


def create_workflow(
    retriever: Any, nodes: Mapping[str, Callable[..., dict[str, Any]]] | None = None
):
    """Compile a workflow with injected or production node implementations."""
    nodes = dict(nodes if nodes is not None else _default_nodes())
    from src.graph.retriever_node import retrieve

    workflow = StateGraph(AgentState)
    workflow.add_node("scan_prompt_injection", nodes["scan_prompt_injection"])
    workflow.add_node("scan_toxicity", nodes["scan_toxicity"])
    workflow.add_node("scan_token_limit", nodes["scan_token_limit"])
    workflow.add_node("question_check_node", nodes["question_check_node"])
    workflow.add_conditional_edges(
        "question_check_node",
        lambda state: "topic_classifier" if state.get("outcome") is None else END,
        {"topic_classifier": "topic_classifier", END: END},
    )
    workflow.add_node("topic_classifier", _dependency_safe(nodes["topic_classifier"]))
    workflow.add_conditional_edges(
        "topic_classifier",
        lambda state: "retrieve_docs" if state.get("outcome") is None else END,
        {"retrieve_docs": "retrieve_docs", END: END},
    )
    workflow.add_node(
        "retrieve_docs", _dependency_safe(partial(retrieve, faiss_retriever=retriever))
    )
    workflow.add_node("docs_grader", _dependency_safe(nodes["grade_documents_node"]))
    workflow.add_node("check_language_same", nodes["check_language_same"])
    workflow.add_node("check_relevance", nodes["check_relevance"])
    workflow.add_node("check_sentiment", nodes["check_sentiment"])
    workflow.add_node("answer_check_node", nodes["answer_check_node"])
    workflow.add_node("generate_answer", _dependency_safe(nodes["answer_node"]))

    workflow.add_edge(START, "scan_prompt_injection")
    workflow.add_edge(START, "scan_toxicity")
    workflow.add_edge(START, "scan_token_limit")
    workflow.add_edge("scan_prompt_injection", "question_check_node")
    workflow.add_edge("scan_toxicity", "question_check_node")
    workflow.add_edge("scan_token_limit", "question_check_node")
    workflow.add_edge("retrieve_docs", "docs_grader")
    workflow.add_conditional_edges(
        "docs_grader",
        lambda state: "generate_answer" if state.get("outcome") is None else END,
        {"generate_answer": "generate_answer", END: END},
    )
    workflow.add_conditional_edges(
        "generate_answer",
        lambda state: "check_language_same" if state.get("outcome") is None else END,
        {"check_language_same": "check_language_same", END: END},
    )
    workflow.add_edge("generate_answer", "check_relevance")
    workflow.add_edge("generate_answer", "check_sentiment")
    workflow.add_edge("check_language_same", "answer_check_node")
    workflow.add_edge("check_relevance", "answer_check_node")
    workflow.add_edge("check_sentiment", "answer_check_node")
    workflow.add_edge("answer_check_node", END)

    return workflow.compile()


if __name__ == "__main__":
    from src.graph.utils import load_faiss_index

    faiss_retriever = load_faiss_index()
    app = create_workflow(faiss_retriever)
    app.get_graph().draw_mermaid_png(output_file_path="flow.png")
