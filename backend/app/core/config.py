from typing import List, Optional
import logging
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

logger = logging.getLogger(__name__)
load_dotenv()

# Required for full ChatGenius functionality. Missing values must not crash
# process startup on Render — the app should boot and report degraded health.
REQUIRED_SETTINGS = (
    "SUPABASE_URL",
    "SUPABASE_KEY",
    "SUPABASE_SERVICE_KEY",
    "SUPABASE_JWT_SECRET",
    "OPENAI_API_KEY",
    "SECRET_KEY",
)


class Settings(BaseSettings):
    """Application settings.

    All integration credentials default to empty strings so importing the app
    (and starting uvicorn) never raises ValidationError when env vars are
    missing or temporarily unavailable. Callers should check
    ``missing_required_settings`` / ``is_configured`` and degrade gracefully.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="allow",  # Allow extra fields for testing configuration
    )

    # Supabase Configuration
    SUPABASE_URL: str = ""
    SUPABASE_KEY: str = ""
    SUPABASE_SERVICE_KEY: str = ""
    SUPABASE_JWT_SECRET: str = ""

    # OpenAI Configuration
    OPENAI_API_KEY: str = ""

    # JWT Configuration
    SECRET_KEY: str = ""
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 43200  # 30 days

    # Environment
    ENVIRONMENT: str = "development"

    @property
    def missing_required_settings(self) -> List[str]:
        """Names of required settings that are unset or blank."""
        missing: List[str] = []
        for name in REQUIRED_SETTINGS:
            value = getattr(self, name, None)
            if value is None or (isinstance(value, str) and not value.strip()):
                missing.append(name)
        return missing

    @property
    def is_configured(self) -> bool:
        """True when all credentials needed for full functionality are present."""
        return not self.missing_required_settings


def _load_settings() -> Settings:
    settings = Settings()
    missing = settings.missing_required_settings
    if missing:
        logger.error(
            "Startup configuration incomplete — missing required env vars: %s. "
            "The API will start in degraded mode; configure these in the Render "
            "(or local) environment for full functionality.",
            ", ".join(missing),
        )
    else:
        logger.info("Settings initialized")
        logger.info("Environment: %s", settings.ENVIRONMENT)
    return settings


settings = _load_settings()
