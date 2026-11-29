from dataclasses import dataclass

import pytest

from src.retrieval.service import RetrievalService


@dataclass
class Document:
    page_content: str
    metadata: dict[str, str]


@pytest.mark.unit
def test_retrieval_returns_bounded_cited_evidence():
    retriever = type(
        "Retriever",
        (),
        {"invoke": lambda _, __: [Document("abcdef", {"source": "faq"})]},
    )()

    result = RetrievalService(retriever, top_k=1, context_budget=4).retrieve("question")

    assert result.has_evidence is True
    assert result.evidence[0].content == "abcd"
    assert result.evidence[0].citation.source == "faq"


@pytest.mark.unit
def test_empty_retrieval_has_no_evidence():
    retriever = type("Retriever", (), {"invoke": lambda _, __: []})()

    assert RetrievalService(retriever).retrieve("question").has_evidence is False
