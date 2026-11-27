import pytest

from src.safety.service import SafetyReason, decision_from_scanner_results


@pytest.mark.unit
@pytest.mark.parametrize(
    ("results", "scanner_name", "expected"),
    [
        ({"PromptInjection": True}, "PromptInjection", (True, None)),
        (
            {"PromptInjection": False},
            "PromptInjection",
            (False, SafetyReason.PROMPT_INJECTION),
        ),
        ({"Toxicity": False}, "Toxicity", (False, SafetyReason.TOXICITY)),
        ({"TokenLimit": False}, "TokenLimit", (False, SafetyReason.TOKEN_LIMIT)),
        ({}, "PromptInjection", (False, SafetyReason.SCANNER_RESULT_MISSING)),
    ],
)
def test_translates_recorded_scanner_results_fail_closed(
    results, scanner_name, expected
):
    decision = decision_from_scanner_results(results, scanner_name)

    assert (decision.allowed, decision.reason) == expected


@pytest.mark.unit
def test_scanner_errors_are_rejected():
    decision = decision_from_scanner_results(None, "PromptInjection")

    assert decision.allowed is False
    assert decision.reason is SafetyReason.SCANNER_ERROR
