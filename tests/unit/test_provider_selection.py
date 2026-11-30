import pytest

from src.llm.provider import ProviderConfigurationError, create_provider


@pytest.mark.unit
def test_openai_requires_a_key():
    with pytest.raises(ProviderConfigurationError):
        create_provider("openai", "model", api_key=None)
