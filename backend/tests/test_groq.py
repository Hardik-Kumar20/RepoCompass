import asyncio

from app.services.llm_service import analyze_claim_intent


async def main():

    comments = [
        {
            "user": {"login": "developer123"},
            "created_at": "2026-12-19T10:00:00Z",
            "body": "I'll take this issue. I have started working on the implementation."
        },
        {
            "user": {"login": "developer456"},
            "created_at": "2026-12-19T10:05:00Z",
            "body": "can someone explain how this bug occurs?"
        }
    ]

    result = await analyze_claim_intent(comments)

    print("\nGroq Analysis Result:")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())