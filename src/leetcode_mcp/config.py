"""Application configuration and environment variable loading."""
import os
from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    """Runtime settings used by application integrations."""

    codeforces_api_url: str
    codeforces_timeout_seconds: float
    codeforces_api_key: str
    codeforces_secret: str


def load_settings() -> Settings:
    """Load settings from environment variables, applying local defaults."""
    api_url=str(os.getenv("CODEFORCES_API_URL",None))
    timeout = float(os.getenv("CODEFORCES_TIMEOUT_SECONDS","10"))
    api_key = str(os.getenv("CODEFORCES_API_KEY",None))
    codeforces_secret = str(os.getenv("CODEFORCES_SECRET",None))

    return Settings(
            codeforces_api_url=api_url,
            codeforces_timeout_seconds=timeout,
            codeforces_api_key=api_key,
            codeforces_secret=codeforces_secret
            )
