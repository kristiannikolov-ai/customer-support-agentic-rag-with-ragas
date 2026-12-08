from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from src.config import settings
from src.retrieval.index_manifest import validate_manifest

if TYPE_CHECKING:
    from langchain_core.vectorstores import VectorStoreRetriever


def load_faiss_index() -> VectorStoreRetriever:
    """Validate the mounted index before loading any embedding dependencies."""
    index_dir = Path(settings.FAISS_INDEX_PATH)
    validate_manifest(index_dir, settings.EMBEDDINGS_MODEL_NAME)

    from langchain_community.vectorstores import FAISS
    from langchain_huggingface import HuggingFaceEmbeddings

    embeddings_model = HuggingFaceEmbeddings(model_name=settings.EMBEDDINGS_MODEL_NAME)
    vector_store = FAISS.load_local(
        str(index_dir),
        embeddings_model,
        allow_dangerous_deserialization=False,
    )
    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": settings.FAISS_TOP_K},
    )
