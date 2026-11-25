from collections.abc import Callable
from dataclasses import dataclass

import pytest


@dataclass
class FakeDocument:
    metadata: dict[str, str]


class FakeRetriever:
    def invoke(self, query: str) -> list[FakeDocument]:
        return [FakeDocument(metadata={"source": "fake", "query": query})]


class FakeProvider:
    def invoke(self, value: str) -> str:
        return value


@pytest.fixture
def fake_retriever() -> FakeRetriever:
    return FakeRetriever()


@pytest.fixture
def fake_provider() -> FakeProvider:
    return FakeProvider()


@pytest.fixture
def fake_scanner_nodes() -> dict[str, Callable[..., dict[str, object]]]:
    def question_scanner(_: object) -> dict[str, object]:
        return {"question_status": [0]}

    def question_check(state: dict[str, object]) -> dict[str, object]:
        return {"question": state["question"], "question_valid": True}

    def topic(_: object) -> dict[str, object]:
        return {"on_topic": "No"}

    def answer_scanner(_: object) -> dict[str, object]:
        return {"answer_status": [0]}

    return {
        "scan_prompt_injection": question_scanner,
        "scan_toxicity": question_scanner,
        "scan_token_limit": question_scanner,
        "question_check_node": question_check,
        "topic_classifier": topic,
        "grade_documents_node": lambda _: {"documents": []},
        "check_language_same": answer_scanner,
        "check_relevance": answer_scanner,
        "check_sentiment": answer_scanner,
        "answer_check_node": lambda state: {"llm_output": state["llm_output"]},
        "answer_node": lambda _: {"llm_output": "fake", "prompt": "fake"},
    }
