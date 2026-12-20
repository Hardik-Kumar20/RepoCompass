
import asyncio
from app.services.ladder_service import generate_contribution_ladder


async def main():

    developer_profile = {
        "skills": ["Python", "FastAPI", "JavaScript", "PostgreSQL"],
        "experience_level": "intermediate",
        "goal": "Become a strong backend developer and contribute to open source."
    }

    issues = [
        {
            "id": 101,
            "title": "Improve API input validation",
            "repository": "example/backend",
            "url": "https://github.com/example/backend/issues/101",
            "body": "Improve request validation and return consistent validation errors.",
            "matched_skills": ["Python", "FastAPI"],
            "availability": {"status": "likely_available"},
            "difficulty_analysis": {
                "difficulty": "beginner",
                "required_knowledge": ["Python", "FastAPI"],
                "estimated_effort": "A few hours"
            }
        },
        {
            "id": 102,
            "title": "Add pagination to API endpoints",
            "repository": "example/backend",
            "url": "https://github.com/example/backend/issues/102",
            "body": "Implement pagination and filtering for existing API endpoints.",
            "matched_skills": ["Python", "FastAPI"],
            "availability": {"status": "likely_available"},
            "difficulty_analysis": {
                "difficulty": "intermediate",
                "required_knowledge": ["FastAPI", "SQL", "API design"],
                "estimated_effort": "1-2 days"
            }
        },
        {
            "id": 103,
            "title": "Optimize PostgreSQL query performance",
            "repository": "example/backend",
            "url": "https://github.com/example/backend/issues/103",
            "body": "Investigate slow queries and improve database performance.",
            "matched_skills": ["Python", "PostgreSQL"],
            "availability": {"status": "likely_available"},
            "difficulty_analysis": {
                "difficulty": "advanced",
                "required_knowledge": ["PostgreSQL", "Query optimization"],
                "estimated_effort": "3-5 days"
            }
        }
    ]

    result = await generate_contribution_ladder(
        developer_profile,
        issues
    )

    print("\n GROQ CONTRIBUTION LADDER")
    print("=" * 50)

    import json
    print(json.dumps(result, indent=4))


if __name__ == "__main__":
    asyncio.run(main())
