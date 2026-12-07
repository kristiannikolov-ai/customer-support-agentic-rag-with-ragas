"""Configuration settings for the project."""

import os
from pathlib import Path
from typing import Union

from dotenv import load_dotenv
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()


class Settings(BaseSettings):
    """Project settings."""

    model_config = SettingsConfigDict(
        env_file="./.env", env_file_encoding="utf-8", extra="allow"
    )

    # Base paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    INDEX_DIR: Path = DATA_DIR / "indexes"

    # Data settings
    DATA_URL: str = "hf://datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset/Bitext_Sample_Customer_Support_Training_Dataset_27K_responses-v11.csv"
    RAW_DATA_PATH: str = str(DATA_DIR / "customer_care_emails.csv")
    PROCESSED_DATA_PATH: str = str(DATA_DIR / "processed_data.csv")

    # Kaggle settings

    # Embeddings settings
    EMBEDDINGS_MODEL_NAME: str = "sentence-transformers/all-MiniLM-L6-v2"

    # LLM settings
    LLM_MODEL_NAME: str = "gpt-4o-mini"
    LLM_TEMPERATURE: float = 0
    LLM_MAX_TOKENS: int = 100

    # Local LLM settings
    OLLAMA_MODEL_NAME: str = "llama3.2:3b"

    FAISS_INDEX_PATH: str = str(INDEX_DIR / "active")

    FAISS_TOP_K: int = 5

    # Open AI API settings
    OPENAI_API_KEY: Union[SecretStr, None] = None

    # Evaluation settings
    EVALUATION_SAMPLE_SIZE: int = 10
    EVALUATION_OUTPUT_DIR: str = str(BASE_DIR / "evaluation_results")
    EVALUATION_RANDOM_SEED: int = 123
    EVALUATION_BENCHMARK_PATH: str = str(DATA_DIR / "evaluation" / "golden_cases.jsonl")
    EVALUATION_BENCHMARK_REVISION: str = "v1"
    EVALUATION_PROVIDER: str = "configured"

    # Logging settings
    LOGGING_LEVEL: str = "INFO"
    LOGGING_FILE: str = str(BASE_DIR / "logs" / "preprocessing.log")

    # HTTP exposure controls. Keep public exposure disabled until explicitly configured.
    CORS_ORIGINS: str = ""
    AUTH_ENABLED: bool = False
    API_KEY: SecretStr | None = None
    RATE_LIMIT_ENABLED: bool = False
    RATE_LIMIT_REQUESTS: int = 60
    RATE_LIMIT_WINDOW_SECONDS: int = 60

    # Ensure that the data directory exists
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        os.makedirs(self.DATA_DIR, exist_ok=True)
        os.makedirs(self.INDEX_DIR, exist_ok=True)
        os.makedirs(self.BASE_DIR / "logs", exist_ok=True)
        os.makedirs(self.EVALUATION_OUTPUT_DIR, exist_ok=True)


settings = Settings()
