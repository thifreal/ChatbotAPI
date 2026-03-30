"""
Configuration for the chatbot API.
Uses environment variables with sensible defaults.
"""
import os
from functools import lru_cache
from pydantic import Field, AliasChoices
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    openai_api_key: str = Field(
        default="",
        validation_alias=AliasChoices("AZURE_OPENAI_API_KEY", "openai_api_key")
    )
    endpoint: str = Field(
        default="http://pluralsight.openai.azure.com",
        validation_alias=AliasChoices("AZURE_OPENAI_ENDPOINT", "endpoint")
    )
    api_version: str = Field(
        default="2024-06-01",
        validation_alias=AliasChoices("AZURE_OPENAI_API_VERSION", "api_version")
    )
    openai_model: str = Field(
        default="gpt-4o-mini",
        validation_alias=AliasChoices("AZURE_DEPLOYMENT", "openai_model")
    )
    temperature: float = 0.7
    max_tokens: int = 500

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True
    )


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
