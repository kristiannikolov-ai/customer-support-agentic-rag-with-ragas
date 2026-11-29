from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from loguru import logger

from src.config import settings
from src.retrieval.index_manifest import validate_manifest


def load_faiss_index() -> FAISS:
    """
    Load the FAISS index.

    Returns:
        FAISS retriever object.
    """
    try:
        logger.info("Loading FAISS index...")
        embeddings_model = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDINGS_MODEL_NAME
        )
        index_dir = Path(settings.FAISS_INDEX_PATH)
        validate_manifest(index_dir, settings.EMBEDDINGS_MODEL_NAME)
        vector_store = FAISS.load_local(
            str(index_dir),
            embeddings_model,
            allow_dangerous_deserialization=False,
        )
    except Exception as e:
        logger.exception("Failed to load FAISS index.")
        raise e

    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": settings.FAISS_TOP_K},
    )

    return retriever
