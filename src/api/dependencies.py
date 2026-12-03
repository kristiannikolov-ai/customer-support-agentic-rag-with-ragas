"""Runtime dependency state for the HTTP application."""

from dataclasses import dataclass
from typing import Any


@dataclass
class RuntimeDependencies:
    """Dependencies constructed during application lifespan."""

    retriever: Any = None
    workflow: Any = None
    error: str | None = None

    @property
    def ready(self) -> bool:
        return self.workflow is not None and self.error is None
