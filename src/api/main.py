"""FastAPI application factory for the RAG Graph API."""

import logging
import os
import warnings
from collections.abc import Callable
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.responses import FileResponse

from src.api.schemas import AnswerRequest, AnswerResponse
from src.api.dependencies import RuntimeDependencies
from src.api.errors import DependencyUnavailableError, error_payload
from src.api.observability import RequestContextMiddleware
from src.config import settings

warnings.filterwarnings("ignore")
logger = logging.getLogger(__name__)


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
        runtime = RuntimeDependencies()
        application.state.runtime = runtime
        try:
            runtime.retriever = retriever_factory()
            logger.info("Creating the workflow")
            runtime.workflow = workflow_factory(runtime.retriever)
            yield
        except Exception as exc:
            runtime.error = type(exc).__name__
            logger.exception("Failed to load FAISS index and create the workflow")
            yield
        finally:
            application.state.runtime = RuntimeDependencies()
            logger.info("Workflow deleted")

    application = FastAPI(title="Rag Graph API", version="0.1.0", lifespan=lifespan)
    application.add_middleware(RequestContextMiddleware)
    origins = [
        origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()
    ]
    if origins:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=origins,
            allow_credentials=False,
            allow_methods=["GET", "POST"],
            allow_headers=["Content-Type", "X-Request-ID"],
        )
    static_path = os.path.join(os.path.dirname(__file__), "static")
    application.mount("/static", StaticFiles(directory=static_path), name="static")

    @application.get("/")
    def read_root():
        return FileResponse(static_path + "/index.html")

    @application.post("/answer")
    async def answer(question: AnswerRequest):
        try:
            runtime: RuntimeDependencies = application.state.runtime
            if not runtime.ready:
                raise DependencyUnavailableError()
            state = runtime.workflow.invoke({"question": question.question})
            return AnswerResponse.model_validate(state)
        except DependencyUnavailableError:
            raise
        except Exception:
            logger.exception("Failed to answer the question")
            raise DependencyUnavailableError() from None

    @application.get("/live")
    def live():
        return JSONResponse(content={"status": "ok"})

    @application.get("/ready")
    def ready(request: Request):
        runtime: RuntimeDependencies = application.state.runtime
        if not runtime.ready:
            request_id = getattr(request.state, "request_id", "unknown")
            return JSONResponse(
                status_code=503,
                content={
                    "status": "unavailable",
                    **error_payload(
                        "dependency_unavailable",
                        "The service dependencies are unavailable.",
                        request_id,
                    ),
                },
            )
        return JSONResponse(content={"status": "ok"})

    @application.get("/health")
    def health():
        return live()

    @application.exception_handler(DependencyUnavailableError)
    async def dependency_error(request: Request, _: DependencyUnavailableError):
        request_id = getattr(request.state, "request_id", "unknown")
        return JSONResponse(
            status_code=503,
            content=error_payload(
                "dependency_unavailable",
                "The service dependencies are unavailable.",
                request_id,
            ),
        )

    return application


app = create_app()
