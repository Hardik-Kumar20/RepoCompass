

import json
import logging
from pathlib import Path

from groq import AsyncGroq

from app.config.settings import settings

logger = logging.getLogger(__name__)



async def generate_contribution_ladder(
        developer_profile: dict,
        issues: list[dict],
) -> dict:
    """
    Generate a personalized open-source contribution ladder.
    Only confirmed available issues are eligible.
    """

    # 1. Filter issues by availability.
    eligible_issues = [
        issue
        for issue in issues
        if issue.get("availability", {}).get("status")
        == "likely_available"
    ]

    if not eligible_issues:
        return {
            "status": "insufficient_issues",
            "ladder_title": None,
            "overall_goal": None,
            "stages": [],
            "mentor_note": (
                "No confirmed available issues were found. "
                "Try discovering more issues."
            ),
        }

    # 2. Load the contribution ladder prompt.
    prompt_path = (
        Path(__file__).resolve().parent.parent
        / "prompts"
        / "contribution_ladder.txt"
    )

    system_prompt = prompt_path.read_text(encoding="utf-8")

    # 3. Prepare issue data for Groq.
    issue_data = []

    for issue in eligible_issues:
        difficulty = issue.get("difficulty_analysis", {})

        issue_data.append({
            "id": issue.get("id"),
            "title": issue.get("title"),
            "repository": issue.get("repository"),
            "url": issue.get("url"),
            "body": (issue.get("body") or "")[:2000],
            "matched_skills": issue.get("matched_skills", []),
            "availability": issue.get("availability", {}).get("status"),
            "difficulty": difficulty.get("difficulty", "unknown"),
            "required_knowledge": difficulty.get(
                "required_knowledge", []
            ),
            "estimated_effort": difficulty.get(
                "estimated_effort", "Unknown"
            ),
        })

    # 4. Prepare developer information.
    user_data = {
        "developer": developer_profile,
        "available_issues": issue_data,
    }

    client = AsyncGroq(
        api_key=settings.groq_api_key,
        timeout=30.0,
    )

    try:
        response = await client.chat.completions.create(
            model=settings.groq_model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": json.dumps(user_data),
                },
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
        )

        result = json.loads(
            response.choices[0].message.content
        )

        # 5. Validate the AI response.
        valid_ids = {
            issue["id"] for issue in eligible_issues
        }

        stages = result.get("stages", [])

        if not isinstance(stages, list):
            raise ValueError("Invalid ladder stages.")

       
        validated_stages = []
        used_issue_ids = set()

        difficulty_order = {
            "beginner": 1,
            "intermediate": 2,
            "advanced": 3,
        }

        previous_level = 0

        for stage in stages[:5]:
            if not isinstance(stage, dict):
                continue

            issue_id = stage.get("issue_id")
            level = stage.get("level")

            if issue_id not in valid_ids:
                continue

            if issue_id in used_issue_ids:
                continue

            if level not in difficulty_order:
                continue

            current_level = difficulty_order[level]

            # Enforce increasing difficulty.
            if current_level < previous_level:
                continue

            validated_stages.append(stage)
            used_issue_ids.add(issue_id)
            previous_level = current_level


        # Don't return a fabricated or incomplete ladder.
        if len(validated_stages) < 3:
            return {
                "status": "insufficient_issues",
                "ladder_title": result.get("ladder_title"),
                "overall_goal": result.get("overall_goal"),
                "stages": validated_stages,
                "mentor_note": (
                    "Not enough valid stages could be generated. "
                    "Try discovering more available issues."
                ),
            }

        return {
            "status": "success",
            "ladder_title": result.get("ladder_title"),
            "overall_goal": result.get("overall_goal"),
            "stages": validated_stages,
            "mentor_note": result.get("mentor_note", ""),
        }

    except Exception:
        logger.exception("Contribution ladder generation failed.")

        return {
            "status": "error",
            "ladder_title": None,
            "overall_goal": None,
            "stages": [],
            "mentor_note": "Could not generate the contribution ladder.",
        }

    finally:
        await client.close()
