"""
Application configuration management using Pydantic Settings.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    DATABASE_URL: str

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # API Keys
    GEMINI_API_KEY: str
    GEMINI_API_KEY_2: str | None = None
    GEMINI_API_KEY_3: str | None = None
    GROQ_API_KEY: str
    YOUTUBE_API_KEY: str

    # JWT
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 525600  # 365 days (1 year)

    # Environment
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # AI Models
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    GEMINI_MODEL: str = "gemini-2.0-flash"
    GEMINI_MODEL_FALLBACK: str = "gemini-1.5-flash"
    GROQ_MODEL: str = "openai/gpt-oss-120b"

    # ChromaDB
    CHROMA_PERSIST_DIR: str = "./chroma_db"

    # Rate Limits
    GEMINI_RPM: int = 15
    GROQ_RPM: int = 30
    YOUTUBE_DAILY_QUOTA: int = 10000

    # CORS
    ALLOWED_ORIGINS: list = ["http://localhost:5173", "http://localhost:5174", "http://localhost:3000"]

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Export settings instance
settings = get_settings()
