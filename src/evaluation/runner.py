"""Deterministic, dependency-injected evaluation runner."""

from __future__ import annotations

import json
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any


def load_cases(path: str | Path) -> list[dict[str, Any]]:
    """Load a JSONL benchmark while rejecting malformed or duplicate cases."""

    cases: list[dict[str, Any]] = []
    seen: set[str] = set()
    for line_number, line in enumerate(
        Path(path).read_text(encoding="utf-8").splitlines(), 1
    ):
        if not line.strip():
            continue
        case = json.loads(line)
        case_id = case.get("case_id")
        if not isinstance(case_id, str) or not case_id or case_id in seen:
            raise ValueError(f"invalid or duplicate case_id at line {line_number}")
        if not isinstance(case.get("question"), str):
            raise ValueError(f"missing question at line {line_number}")
        seen.add(case_id)
        cases.append(case)
    return cases


def _records(cases: list[dict[str, Any]]) -> Iterator[dict[str, Any]]:
    yield from cases


class EvaluationRunner:
    """Run benchmark cases against an injected workflow factory."""

    def __init__(self, workflow_factory: Callable[[], Any], benchmark_revision: str):
        self.workflow_factory = workflow_factory
        self.benchmark_revision = benchmark_revision

    def run(
        self,
        benchmark_path: str | Path,
        *,
        code_revision: str,
        provider: str,
        model: str,
        index_version: str,
    ) -> dict[str, Any]:
        workflow = self.workflow_factory()
        records: list[dict[str, Any]] = []
        for case in _records(load_cases(benchmark_path)):
            started = time.perf_counter()
            error: str | None = None
            try:
                result = workflow.invoke({"question": case["question"]})
                outcome = str(result.get("outcome", "unknown"))
                answer = str(result.get("answer", ""))
                reason = result.get("reason")
            except Exception:
                outcome = "dependency_unavailable"
                answer = ""
                reason = "evaluation_error"
                error = "workflow invocation failed"
            records.append(
                {
                    "case_id": case["case_id"],
                    "question": case["question"],
                    "reference": case.get("reference", ""),
                    "answer": answer,
                    "outcome": outcome,
                    "reason": reason,
                    "error": error,
                    "latency_ms": round((time.perf_counter() - started) * 1000, 3),
                }
            )
        return {
            "benchmark_revision": self.benchmark_revision,
            "code_revision": code_revision,
            "provider": provider,
            "model": model,
            "index_version": index_version,
            "records": records,
        }
