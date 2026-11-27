"""Fail-closed translation for LLM Guard scanner result mappings."""

from enum import StrEnum
from typing import Mapping

from pydantic import BaseModel


class SafetyReason(StrEnum):
    PROMPT_INJECTION = "prompt_injection"
    TOXICITY = "toxicity"
    TOKEN_LIMIT = "token_limit"
    SCANNER_ERROR = "scanner_error"
    SCANNER_RESULT_MISSING = "scanner_result_missing"
    OUTPUT_SAFETY = "output_safety"


class SafetyDecision(BaseModel):
    allowed: bool
    reason: SafetyReason | None = None


_REASONS = {
    "PromptInjection": SafetyReason.PROMPT_INJECTION,
    "Toxicity": SafetyReason.TOXICITY,
    "TokenLimit": SafetyReason.TOKEN_LIMIT,
}


def decision_from_scanner_results(
    results: Mapping[str, bool] | None, scanner_name: str
) -> SafetyDecision:
    """Translate LLM Guard's recorded `is_valid` result into a safe decision."""
    if results is None:
        return SafetyDecision(allowed=False, reason=SafetyReason.SCANNER_ERROR)
    if scanner_name not in results:
        return SafetyDecision(allowed=False, reason=SafetyReason.SCANNER_RESULT_MISSING)
    if results[scanner_name] is True:
        return SafetyDecision(allowed=True)
    return SafetyDecision(
        allowed=False, reason=_REASONS.get(scanner_name, SafetyReason.OUTPUT_SAFETY)
    )
