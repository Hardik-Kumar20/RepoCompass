import asyncio
from app.services.llm_service import estimate_issue_difficulty


async def main():
    issue = {
        "title": "Improve authentication error handling in API",
        "body": """
        The API currently returns inconsistent errors when
        authentication tokens are invalid or expired.

        We need to improve validation, standardize error responses,
        and add appropriate tests without breaking existing clients.
        """,
        "labels": ["bug", "enhancement"],
        "repository": "example/backend",
        "comments": 8
    }

    result = await estimate_issue_difficulty(issue)

    print("\nDifficulty estimation:")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())