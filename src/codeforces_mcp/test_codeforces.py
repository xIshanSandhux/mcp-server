"""Run a sample live request to the Codeforces problemset API."""

import asyncio
import sys
from pathlib import Path

if __package__ in (None, ""):
    # Support running this file directly from the repository root.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from codeforces_mcp.codeforces_client import CodeforcesClient
from codeforces_mcp.config import load_settings


async def main() -> None:
    client = CodeforcesClient(load_settings())
    try:
        problems = await client.get_problems(tags=["graphs"])
        print(f"Received {len(problems)} graph problems.")

        for problem in problems[:5]:
            print(problem)
            print("--------------")
            # print(
            #     problem["name"],
            #     "| rating:", problem.get("rating", "unrated"),
            #     "| tags:", ", ".join(problem.get("tags", [])),
            # )
    finally:
        await client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
