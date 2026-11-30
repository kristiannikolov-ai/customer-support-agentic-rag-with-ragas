"""Provider contracts and validated selection."""

from abc import ABC, abstractmethod


class ProviderConfigurationError(ValueError):
    pass


class LLMProvider(ABC):
    @abstractmethod
    def classify_topic(self, question: str) -> bool: ...

    @abstractmethod
    def grade_document(self, question: str, document: str) -> bool: ...

    @abstractmethod
    def generate_answer(self, question: str, context: list[str]) -> str: ...


def create_provider(provider_type: str, model: str, api_key: str | None = None):
    if provider_type == "openai" and not api_key:
        raise ProviderConfigurationError("OpenAI provider requires an API key")
    if provider_type not in {"ollama", "openai"}:
        raise ProviderConfigurationError("Unsupported provider")
    return provider_type, model
