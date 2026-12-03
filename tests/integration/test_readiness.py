import pytest
from fastapi.testclient import TestClient

from src.api.main import create_app


@pytest.mark.integration
def test_liveness_is_independent_of_runtime_dependencies():
    app = create_app(
        retriever_factory=lambda: (_ for _ in ()).throw(RuntimeError("no index")),
        workflow_factory=lambda _: object(),
    )

    with TestClient(app) as client:
        response = client.get("/live")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.integration
def test_readiness_reports_unavailable_dependency():
    app = create_app(
        retriever_factory=lambda: (_ for _ in ()).throw(RuntimeError("no index")),
        workflow_factory=lambda _: object(),
    )

    with TestClient(app) as client:
        response = client.get("/ready")

    assert response.status_code == 503
    assert response.json()["status"] == "unavailable"
