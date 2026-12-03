"""Stable, non-sensitive API error contracts."""

from dataclasses import dataclass


@dataclass
class DependencyUnavailableError(RuntimeError):
    """Raised when the workflow cannot serve a request."""

    message: str = "The service dependencies are unavailable."


def error_payload(outcome: str, message: str, request_id: str) -> dict[str, str]:
    """Build a stable error body without exposing internal exception details."""

    return {"outcome": outcome, "reason": message, "request_id": request_id}
