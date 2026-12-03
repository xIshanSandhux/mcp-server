"""Async client for the public Codeforces API."""

from collections.abc import Sequence
from typing import Any

import httpx

from .config import Settings


class CodeforcesAPIError(RuntimeError):
    """Raised when Codeforces returns an API-level failure."""


class CodeforcesClient:
    """Fetch and decode data from the Codeforces API."""

    def __init__(self, settings: Settings) -> None:
        self._api_url = settings.codeforces_api_url.rstrip("/")
        self._http = httpx.AsyncClient(
            timeout=settings.codeforces_timeout_seconds,
        )

    async def aclose(self) -> None:
        """Close the underlying HTTP connection pool."""
        await self._http.aclose()

    async def get_problems(
        self,
        tags: Sequence[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Fetch problems, optionally restricted to Codeforces tags."""
        params: dict[str, str] = {}
        if tags:
            params["tags"] = ";".join(tags)

        result = await self._get("problemset.problems", params)
        problems = result.get("problems")
        if not isinstance(problems, list):
            raise CodeforcesAPIError(
                "Codeforces returned a problemset response without a problems list."
            )
        return problems

    async def _get(
        self,
        method: str,
        params: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Call an API method and unwrap Codeforces' response envelope."""
        response = await self._http.get(
            f"{self._api_url}/{method}",
            params=params,
        )
        response.raise_for_status()

        try:
            payload = response.json()
        except ValueError as exc:
            raise CodeforcesAPIError(
                "Codeforces returned a response that was not valid JSON."
            ) from exc

        if not isinstance(payload, dict):
            raise CodeforcesAPIError("Codeforces returned an unexpected response.")
        if payload.get("status") != "OK":
            message = payload.get("comment", "Unknown Codeforces API error.")
            raise CodeforcesAPIError(str(message))

        result = payload.get("result")
        if not isinstance(result, dict):
            raise CodeforcesAPIError("Codeforces returned an unexpected result.")
        return result
