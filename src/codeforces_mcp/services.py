"""Application workflows built on top of the Codeforces client."""

from typing import TypedDict

from .codeforces_client import CodeforcesClient


MAX_PROBLEM_SEARCH_LIMIT = 100


class ProblemSearchResult(TypedDict):
    """Fields returned for a problem matching a search."""

    problem_name: str
    problem_id: str
    rating: int | None


# Requirements for search_problems:
# - Accept a required tag, optional minimum and maximum ratings, and an optional limit.
# - Require a non-empty tag to search.
# - Use a default limit of 15 when the caller does not provide one.
# - Return each result's problem name, problem ID (contestId/problemIndex), and rating.
async def search_problems(
    client: CodeforcesClient,
    *,
    tag: str,
    min_rating: int | None = None,
    max_rating: int | None = None,
    limit: int = 15,
) -> list[ProblemSearchResult]:
    """Search by required tag and optional inclusive rating bounds.

    Results preserve the order returned by Codeforces. Unrated problems are
    included when no rating bound is specified and omitted otherwise.
    """
    if not isinstance(tag, str) or not tag.strip():
        raise ValueError("tag must be a non-empty Codeforces tag.")
    tag = tag.strip()

    _validate_rating("min_rating", min_rating)
    _validate_rating("max_rating", max_rating)
    if min_rating is not None and max_rating is not None and min_rating > max_rating:
        raise ValueError("min_rating must be less than or equal to max_rating.")

    if not isinstance(limit, int) or isinstance(limit, bool):
        raise ValueError("limit must be an integer.")
    if not 1 <= limit <= MAX_PROBLEM_SEARCH_LIMIT:
        raise ValueError(f"limit must be between 1 and {MAX_PROBLEM_SEARCH_LIMIT}.")

    problems = await client.get_problems(tags=[tag])
    has_rating_filter = min_rating is not None or max_rating is not None
    matches: list[ProblemSearchResult] = []

    for problem in problems:
        if not isinstance(problem, dict):
            continue

        problem_tags = problem.get("tags")
        if not isinstance(problem_tags, list) or tag not in problem_tags:
            continue

        name = problem.get("name")
        contest_id = problem.get("contestId")
        index = problem.get("index")
        if (
            not isinstance(name, str)
            or not isinstance(contest_id, int)
            or isinstance(contest_id, bool)
            or not isinstance(index, str)
        ):
            continue

        raw_rating = problem.get("rating")
        if raw_rating is not None and (
            not isinstance(raw_rating, int) or isinstance(raw_rating, bool)
        ):
            raw_rating = None
        rating: int | None = raw_rating
        if has_rating_filter and rating is None:
            continue
        if min_rating is not None and (rating is None or rating < min_rating):
            continue
        if max_rating is not None and (rating is None or rating > max_rating):
            continue

        matches.append(
            {
                "problem_name": name,
                "problem_id": f"{contest_id}/{index}",
                "rating": rating,
            }
        )
        if len(matches) == limit:
            break

    return matches


def _validate_rating(name: str, rating: int | None) -> None:
    if rating is not None and (
        not isinstance(rating, int) or isinstance(rating, bool) or rating < 0
    ):
        raise ValueError(f"{name} must be a non-negative integer or None.")
