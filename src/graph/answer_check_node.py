"""Output safety aggregation with named terminal outcomes."""

from typing import Any

from src.graph.contracts import RejectionReason, WorkflowOutcome
from src.safety.service import (
    SafetyDecision,
    SafetyReason,
    decision_from_scanner_results,
)


_REJECTION_REASONS = {
    SafetyReason.SCANNER_ERROR: RejectionReason.SCANNER_ERROR,
    SafetyReason.SCANNER_RESULT_MISSING: RejectionReason.SCANNER_RESULT_MISSING,
}


def _scan_output(
    state: dict[str, Any], scanner_name: str, scanner_factory: Any
) -> dict[str, Any]:
    try:
        from llm_guard import scan_output

        scanner = scanner_factory()
        _, results, _ = scan_output(
            scanners=[scanner], output=state["llm_output"], prompt=state["prompt"]
        )
        decision = decision_from_scanner_results(results, scanner_name)
    except Exception:
        decision = SafetyDecision(allowed=False, reason=SafetyReason.SCANNER_ERROR)
    return {"output_safety_decisions": [decision.model_dump()]}


def check_language_same(state: dict[str, Any]) -> dict[str, Any]:
    return _scan_output(
        state,
        "LanguageSame",
        lambda: __import__(
            "llm_guard.output_scanners", fromlist=["LanguageSame"]
        ).LanguageSame(use_onnx=True),
    )


def check_relevance(state: dict[str, Any]) -> dict[str, Any]:
    return _scan_output(
        state,
        "Relevance",
        lambda: __import__(
            "llm_guard.output_scanners", fromlist=["Relevance"]
        ).Relevance(use_onnx=True),
    )


def check_sentiment(state: dict[str, Any]) -> dict[str, Any]:
    return _scan_output(
        state,
        "Sentiment",
        lambda: __import__(
            "llm_guard.output_scanners", fromlist=["Sentiment"]
        ).Sentiment(),
    )


def answer_check_node(state: dict[str, Any]) -> dict[str, Any]:
    for item in state.get("output_safety_decisions", []):
        if not SafetyDecision.model_validate(item).allowed:
            decision = SafetyDecision.model_validate(item)
            return {
                "outcome": WorkflowOutcome.OUTPUT_REJECTED,
                "reason": _REJECTION_REASONS.get(
                    decision.reason, RejectionReason.OUTPUT_SAFETY
                ),
                "answer": "Answer failed checks, please try again.",
            }
    return {"outcome": WorkflowOutcome.ANSWERED, "answer": state["llm_output"]}
