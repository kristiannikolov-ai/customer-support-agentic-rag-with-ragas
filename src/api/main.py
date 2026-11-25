"""FastAPI application factory for the RAG Graph API."""

import logging
import os
import warnings
from collections.abc import Callable
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.responses import FileResponse

warnings.filterwarnings("ignore")
logger = logging.getLogger(__name__)


class Question(BaseModel):
    question: str


def _default_retriever_factory() -> Any:
    from src.graph.utils import load_faiss_index

    return load_faiss_index()


def _default_workflow_factory(retriever: Any) -> Any:
    from src.graph.graph import create_workflow

    return create_workflow(retriever)


def create_app(
    retriever_factory: Callable[[], Any] = _default_retriever_factory,
    workflow_factory: Callable[[Any], Any] = _default_workflow_factory,
) -> FastAPI:
    """Create the HTTP application with replaceable runtime dependencies."""

    @asynccontextmanager
    async def lifespan(application: FastAPI):
        try:
            retriever = retriever_factory()
            logger.info("Creating the workflow")
            application.state.workflow = workflow_factory(retriever)
            yield
        except Exception:
            logger.exception("Failed to load FAISS index and create the workflow")
            raise HTTPException(
                status_code=500,
                detail="Failed to load FAISS index and create the workflow.",
            ) from None
        finally:
            if hasattr(application.state, "workflow"):
                del application.state.workflow
            logger.info("Workflow deleted")

    application = FastAPI(title="Rag Graph API", version="0.1.0", lifespan=lifespan)
    static_path = os.path.join(os.path.dirname(__file__), "static")
    application.mount("/static", StaticFiles(directory=static_path), name="static")

    @application.get("/")
    def read_root():
        return FileResponse(static_path + "/index.html")

    @application.post("/answer")
    async def answer(question: Question):
        try:
            state = application.state.workflow.invoke({"question": question.question})
            logger.info("Generated workflow response")
            return JSONResponse(content=state)
        except Exception:
            logger.exception("Failed to answer the question")
            raise HTTPException(
                status_code=500,
                detail="Failed to answer the question.",
            ) from None

    @application.get("/health")
    def health():
        return JSONResponse(content={"status": "ok"})

    return application


app = create_app()
