import pytest
from fastapi.testclient import TestClient

from src.api.main import create_app


class Workflow:
    def __init__(self, state):
        self.state = state

    def invoke(self, _):
        if isinstance(self.state, Exception):
            raise self.state
        return self.state


def make_app(state):
    return create_app(
        retriever_factory=lambda: object(),
        workflow_factory=lambda _: Workflow(state),
    )


@pytest.mark.integration
def test_answer_returns_request_id_and_typed_payload():
    with TestClient(
        make_app({"answer": "Here", "outcome": "answered"})
    ) as client:
        response = client.post("/answer", json={"question": "Where is my order?"})

    assert response.status_code == 200
    assert response.json()["answer"] == "Here"
    assert response.headers["X-Request-ID"]


@pytest.mark.integration
def test_answer_rejects_oversized_input():
    with TestClient(make_app({"answer": "unused", "outcome": "answered"})) as client:
        response = client.post("/answer", json={"question": "x" * 2001})

    assert response.status_code == 422


@pytest.mark.integration
def test_answer_rejects_malformed_input_with_request_id():
    with TestClient(make_app({"answer": "unused", "outcome": "answered"})) as client:
        response = client.post("/answer", json={"question": ""})
    assert response.status_code == 422
    assert response.headers["X-Request-ID"]


@pytest.mark.integration
def test_answer_preserves_non_success_workflow_outcomes():
    state = {"answer": "", "outcome": "no_evidence", "reason": "no_evidence"}
    with TestClient(make_app(state)) as client:
        response = client.post("/answer", json={"question": "Where is my order?"})
    assert response.status_code == 200
    assert response.json()["outcome"] == "no_evidence"


@pytest.mark.integration
def test_dependency_failure_is_a_safe_503():
    with TestClient(make_app(RuntimeError("provider unavailable"))) as client:
        response = client.post("/answer", json={"question": "Where is my order?"})

    assert response.status_code == 503
    assert response.json()["outcome"] == "dependency_unavailable"
    assert response.headers["X-Request-ID"]
