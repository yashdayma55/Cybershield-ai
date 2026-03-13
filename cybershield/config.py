"""Configuration and environment for CyberShield AI."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env from project root
load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def get_env(key: str, default: str | None = None) -> str | None:
    """Get environment variable with optional default."""
    return os.getenv(key, default)


class Settings:
    """Application settings from environment."""

    # LLM: OpenAI (preferred) or ASI:One
    OPENAI_API_KEY: str = get_env("OPENAI_API_KEY") or ""
    OPENAI_MODEL: str = get_env("OPENAI_MODEL") or "gpt-4o-mini"

    ASI_API_KEY: str = get_env("ASI_API_KEY") or ""
    ASI_BASE_URL: str = get_env("ASI_BASE_URL") or "https://api.asi1.ai/v1"
    ASI_MODEL: str = get_env("ASI_MODEL") or "asi1-mini"

    # Agent identity (uAgents)
    AGENT_SEED_PHRASE: str = get_env("AGENT_SEED_PHRASE") or ""
    ILABS_AGENTVERSE_API_KEY: str = get_env("ILABS_AGENTVERSE_API_KEY") or ""

    # Pipeline paths (use ./data locally, /data in Docker)
    DATA_DIR: Path = Path(get_env("DATA_DIR") or "data")
    INPUT_DIR: Path = DATA_DIR / "input"
    OUTPUT_DIR: Path = DATA_DIR / "output"

    # Rate limiting (RPM / TPM)
    RATE_LIMIT_RPM: int = int(get_env("RATE_LIMIT_RPM") or "100")
    RATE_LIMIT_TPM: int = int(get_env("RATE_LIMIT_TPM") or "200000")

    def validate(self) -> None:
        """Ensure required settings are present for LLM usage."""
        if not self.OPENAI_API_KEY and not self.ASI_API_KEY:
            raise ValueError(
                "Either OPENAI_API_KEY or ASI_API_KEY is required. Set one in .env - see .env.example"
            )

    @property
    def llm_provider(self) -> str:
        """Which LLM provider to use: 'openai' or 'asi'."""
        return "openai" if self.OPENAI_API_KEY else "asi"


settings = Settings()
