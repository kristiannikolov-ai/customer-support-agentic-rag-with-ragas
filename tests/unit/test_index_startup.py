import sys

import pytest

from src.config import settings
from src.retrieval.index_manifest import ManifestValidationError


@pytest.mark.unit
def test_missing_index_fails_before_embedding_initialization(tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules, "langchain_community.vectorstores", None)
    monkeypatch.setitem(sys.modules, "langchain_huggingface", None)
    monkeypatch.setattr(settings, "FAISS_INDEX_PATH", str(tmp_path / "missing"))

    from src.graph.utils import load_faiss_index

    with pytest.raises(ManifestValidationError, match="missing or invalid manifest"):
        load_faiss_index()
