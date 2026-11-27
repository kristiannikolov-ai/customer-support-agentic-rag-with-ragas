"""Input safety graph nodes with fail-closed scanner handling."""

from typing import Any

from src.graph.contracts import RejectionReason, WorkflowOutcome
from src.safety.service import (
    SafetyDecision,
    SafetyReason,
    decision_from_scanner_results,
)


_REJECTION_REASONS = {
    SafetyReason.PROMPT_INJECTION: RejectionReason.PROMPT_INJECTION,
    SafetyReason.TOXICITY: RejectionReason.TOXICITY,
    SafetyReason.TOKEN_LIMIT: RejectionReason.TOKEN_LIMIT,
    SafetyReason.SCANNER_ERROR: RejectionReason.SCANNER_ERROR,
    SafetyReason.SCANNER_RESULT_MISSING: RejectionReason.SCANNER_RESULT_MISSING,
}


def _scan(
    question: str, scanner_name: str, scanner_factory: Any
) -> dict[str, list[dict[str, str | bool | None]]]:
    try:
        from llm_guard import scan_prompt

        scanner = scanner_factory()
        _, results, _ = scan_prompt([scanner], question)
        decision = decision_from_scanner_results(results, scanner_name)
    except Exception:
        decision = SafetyDecision(allowed=False, reason=SafetyReason.SCANNER_ERROR)
    return {"input_safety_decisions": [decision.model_dump()]}


def scan_prompt_injection(
    state: dict[str, Any],
) -> dict[str, list[dict[str, str | bool | None]]]:
    return _scan(
        state["question"],
        "PromptInjection",
        lambda: __import__(
            "llm_guard.input_scanners", fromlist=["PromptInjection"]
        ).PromptInjection(use_onnx=True),
    )


def scan_toxicity(
    state: dict[str, Any],
) -> dict[str, list[dict[str, str | bool | None]]]:
    return _scan(
        state["question"],
        "Toxicity",
        lambda: __import__("llm_guard.input_scanners", fromlist=["Toxicity"]).Toxicity(
            use_onnx=True
        ),
    )


def scan_token_limit(
    state: dict[str, Any],
) -> dict[str, list[dict[str, str | bool | None]]]:
    return _scan(
        state["question"],
        "TokenLimit",
        lambda: __import__(
            "llm_guard.input_scanners", fromlist=["TokenLimit"]
        ).TokenLimit(limit=200),
    )


def question_check_node(state: dict[str, Any]) -> dict[str, Any]:
    for item in state.get("input_safety_decisions", []):
        decision = SafetyDecision.model_validate(item)
        if not decision.allowed:
            reason = _REJECTION_REASONS.get(
                decision.reason, RejectionReason.SCANNER_ERROR
            )
            return {
                "outcome": WorkflowOutcome.REJECTED_INPUT,
                "reason": reason,
                "answer": "Question failed checks, please try again.",
            }
    return {"question_valid": True}
