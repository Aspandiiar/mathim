from pathlib import Path
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    llm_provider: Literal[
        "openai",
        "gemini",
        "openrouter",
        "deepseek",
    ] = "deepseek"

    llm_api_key: SecretStr = SecretStr("")
    llm_model: str = "deepseek-chat"
    llm_base_url: str = "https://api.deepseek.com"

    max_retries: int = 3
    render_runtime: Literal["runc", "runsc"] = "runc"
    render_timeout: int = 120

    output_dir: Path = Path("outputs")


settings = Settings()