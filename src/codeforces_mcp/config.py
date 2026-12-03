"""Application settings and environment variable loading."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Runtime settings used by application integrations."""

    codeforces_api_url: str
    codeforces_timeout_seconds: float
    codeforces_api_key: str | None
    codeforces_secret: str | None


def load_settings() -> Settings:
    """Load settings from the environment, applying local defaults."""
    api_url = os.getenv(
        "CODEFORCES_API_URL",
        "https://codeforces.com/api",
    ).rstrip("/")

    raw_timeout = os.getenv("CODEFORCES_TIMEOUT_SECONDS", "10")
    try:
        timeout_seconds = float(raw_timeout)
    except ValueError as exc:
        raise ValueError(
            "CODEFORCES_TIMEOUT_SECONDS must be a number."
        ) from exc

    if timeout_seconds <= 0:
        raise ValueError("CODEFORCES_TIMEOUT_SECONDS must be greater than zero.")

    return Settings(
        codeforces_api_url=api_url,
        codeforces_timeout_seconds=timeout_seconds,
        codeforces_api_key=os.getenv("CODEFORCES_API_KEY"),
        codeforces_secret=os.getenv("CODEFORCES_SECRET"),
    )
