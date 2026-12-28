"""Runtime configuration, read from environment variables / a local .env file.

Never put secrets in code or in the repo. In AWS, values come from the
runtime environment (and later Secrets Manager, Sprint 3 increment 3.5).
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SDC_", env_file=".env", extra="ignore")

    env: str = "local"
    aws_region: str = "us-east-1"

    # Bedrock
    bedrock_model_id: str = "us.anthropic.claude-haiku-4-5-20251001-v1:0"
    bedrock_max_tokens: int = 1024
    knowledge_base_id: str | None = None

    # Agent
    agent_step_budget: int = 25
    escalation_confidence_threshold: float = 0.6

    # API
    cors_origins: list[str] = ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
