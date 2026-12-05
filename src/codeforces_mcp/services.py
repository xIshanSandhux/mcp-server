"""Application workflows built on top of the Codeforces client."""

from collections.abc import Sequence
from typing import Any

from .codeforces_client import CodeforcesClient


MAX_PROBLEM_SEARCH_LIMIT = 100


async def search_problems(
    client: CodeforcesClient,
    *,
    min_rating: int | None = None,
    max_rating: int | None = None,
    tags: Sequence[str] | None = None,
    limit: int = 10,
) -> list[dict[str, Any]]:
    """Find a bounded set of problems matching rating and tag filters.

    Tag filtering is delegated to Codeforces' problemset API. Rating filtering
    happens here because the API method does not provide rating range filters.
    Problems without a rating are excluded when either rating bound is set.
    """
    if min_rating is not None and max_rating is not None and min_rating > max_rating:
        raise ValueError("min_rating must be less than or equal to max_rating.")
    if not isinstance(limit, int) or isinstance(limit, bool):
        raise ValueError("limit must be an integer.")
    if not 1 <= limit <= MAX_PROBLEM_SEARCH_LIMIT:
        raise ValueError(f"limit must be between 1 and {MAX_PROBLEM_SEARCH_LIMIT}.")

    normalized_tags = _normalize_tags(tags)
    problems = await client.get_problems(tags=normalized_tags)
    has_rating_filter = min_rating is not None or max_rating is not None

    matches: list[dict[str, Any]] = []
    for problem in problems:
        if not isinstance(problem, dict):
            continue

        rating = problem.get("rating")
        if has_rating_filter and (
            not isinstance(rating, int) or isinstance(rating, bool)
        ):
            continue
        if min_rating is not None and rating < min_rating:
            continue
        if max_rating is not None and rating > max_rating:
            continue

        matches.append(problem)
        if len(matches) == limit:
            break

    return matches


def _normalize_tags(tags: Sequence[str] | None) -> tuple[str, ...] | None:
    if tags is None:
        return None
    if isinstance(tags, str):
        raise ValueError("tags must be a sequence of tag names, not a string.")

    normalized: list[str] = []
    seen: set[str] = set()
    for tag in tags:
        if not isinstance(tag, str):
            raise ValueError("each tag must be a string.")
        clean_tag = tag.strip()
        if not clean_tag:
            raise ValueError("tag names cannot be empty.")
        if clean_tag not in seen:
            normalized.append(clean_tag)
            seen.add(clean_tag)

    return tuple(normalized) or None
