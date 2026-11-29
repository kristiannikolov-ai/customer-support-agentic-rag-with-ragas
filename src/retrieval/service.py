"""Bounded evidence mapping for a validated retriever."""

from typing import Any

from pydantic import BaseModel


class Citation(BaseModel):
    source: str


class Evidence(BaseModel):
    content: str
    citation: Citation


class RetrievalResult(BaseModel):
    evidence: list[Evidence]

    @property
    def has_evidence(self) -> bool:
        return bool(self.evidence)


class RetrievalService:
    def __init__(self, retriever: Any, top_k: int = 5, context_budget: int = 4000):
        self.retriever = retriever
        self.top_k = top_k
        self.context_budget = context_budget

    def retrieve(self, question: str) -> RetrievalResult:
        remaining = self.context_budget
        evidence = []
        for document in self.retriever.invoke(question)[: self.top_k]:
            if remaining <= 0:
                break
            content = document.page_content[:remaining]
            if content:
                evidence.append(
                    Evidence(
                        content=content,
                        citation=Citation(
                            source=str(document.metadata.get("source", "unknown"))
                        ),
                    )
                )
                remaining -= len(content)
        return RetrievalResult(evidence=evidence)
