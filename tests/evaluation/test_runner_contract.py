import json

import pytest

from src.evaluation.runner import EvaluationRunner, load_cases


class FakeWorkflow:
    def invoke(self, state, config=None):
        del config
        question = state["question"]
        if "unsafe" in question.lower():
            return {"answer": "", "outcome": "rejected_input", "reason": "unsafe_input"}
        return {
            "answer": f"Answer for {question}",
            "outcome": "answered",
            "reason": None,
        }


@pytest.mark.evaluation
def test_load_cases_is_versioned_and_stable(tmp_path):
    path = tmp_path / "cases.jsonl"
    path.write_text(
        json.dumps(
            {
                "case_id": "case-1",
                "question": "Where is my order?",
                "reference": "Track it.",
            }
        )
        + "\n",
        encoding="utf-8",
    )
    assert load_cases(path) == [
        {
            "case_id": "case-1",
            "question": "Where is my order?",
            "reference": "Track it.",
        }
    ]


@pytest.mark.evaluation
def test_runner_emits_contract_records_with_fake_workflow(tmp_path):
    path = tmp_path / "cases.jsonl"
    path.write_text(
        "\n".join(
            [
                json.dumps(
                    {
                        "case_id": "case-1",
                        "question": "Where is my order?",
                        "reference": "Track it.",
                    }
                ),
                json.dumps(
                    {"case_id": "case-2", "question": "Unsafe prompt", "reference": ""}
                ),
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    runner = EvaluationRunner(lambda: FakeWorkflow(), benchmark_revision="v1")
    report = runner.run(
        path,
        code_revision="abc123",
        provider="fake",
        model="fake-model",
        index_version="idx-1",
    )
    assert report["benchmark_revision"] == "v1"
    assert report["code_revision"] == "abc123"
    assert report["provider"] == "fake"
    assert report["model"] == "fake-model"
    assert report["index_version"] == "idx-1"
    assert [record["outcome"] for record in report["records"]] == [
        "answered",
        "rejected_input",
    ]
    assert all(record["latency_ms"] >= 0 for record in report["records"])
