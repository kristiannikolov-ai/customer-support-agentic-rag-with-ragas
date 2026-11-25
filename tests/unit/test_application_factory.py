import ast
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


@pytest.mark.unit
def test_application_module_exposes_an_injectable_factory():
    module = ast.parse(Path("src/api/main.py").read_text(encoding="utf-8"))

    assert any(
        isinstance(node, ast.FunctionDef) and node.name == "create_app"
        for node in module.body
    )


@pytest.mark.unit
def test_application_factory_starts_without_external_dependencies(fake_retriever):
    from src.api.main import create_app

    app = create_app(
        retriever_factory=lambda: fake_retriever,
        workflow_factory=lambda retriever: object(),
    )

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
