# This service will:
# 1. Extract the repository owner and name.
# 2. Fetch its documentation.
# 3. Prepare the repository context.
# 4. Send the developer profile, issue and documentation to Groq.
# 5. Return structured JSON.



import json
import logging
from pathlib import Path

from groq import AsyncGroq

from app.config.settings import settings
from app.services.repository_context_service import (
    fetch_repository_documentation,
    prepare_repository_context,
    fetch_repository_file_tree,
    extract_verified_commands,
)

logger = logging.getLogger(__name__)


# validation to coach_service.py


def validate_coach_guide(guide: dict) -> bool:
    """
    Validate the structure of the generated coaching guide.
    """

    required_fields = [
        "issue_understanding",
        "contribution_prerequisites",
        "repository_setup",
        "local_development_setup",
        "files_to_investigate",
        "implementation_plan",
        "testing_strategy",
        "pull_request_guidance",
        "potential_risks",
        "verification_notes",
        "first_action"
    ]

    if not isinstance(guide, dict):
        return False

    # Check required fields
    for field in required_fields:
        if field not in guide:
            logger.warning("Coach response missing field: %s", field)
            return False

    # Check nested issue understanding
    understanding = guide["issue_understanding"]

    if not isinstance(understanding, dict):
        return False

    if not all(
        key in understanding
        for key in ["problem", "expected_outcome"]
    ):
        return False

    # Check list fields
    list_fields = [
        "contribution_prerequisites",
        "repository_setup",
        "local_development_setup",
        "files_to_investigate",
        "implementation_plan",
        "testing_strategy",
        "pull_request_guidance",
        "potential_risks",
        "verification_notes"
    ]

    for field in list_fields:
        if not isinstance(guide[field], list):
            return False

    # Check first action
    if not isinstance(guide["first_action"], str):
        return False

    return True



async def generate_implementation_guide(
    developer_profile: dict,
    issue: dict
) -> dict:
    """
    Generate a personalized contribution guide using
    GitHub issue information and repository documentation.
    """

    client = None

    try:
        # 1. Extract repository information
        repository = issue.get("repository", "")

        if not isinstance(repository, str) or "/" not in repository:
            return {
                "status": "error",
                "message": "Invalid repository information.",
                "guide": None
            }

        owner, repo = repository.split("/", 1)

        if not owner or not repo:
            return {
                "status": "error",
                "message": "Invalid repository owner or name.",
                "guide": None
            }

        # 2. Fetch repository documentation
        documents = await fetch_repository_documentation(
            owner,
            repo
        )

                # Fetch actual repository file paths
        repository_tree = await fetch_repository_file_tree(
            owner,
            repo
        )

        # Extract commands from actual configuration
        verified_commands = extract_verified_commands(documents)

        # 3. Prepare context for Groq
        repository_context = prepare_repository_context(documents)

        # 4. Load coaching prompt
        prompt_path = (
            Path(__file__).resolve().parent.parent
            / "prompts"
            / "coach_issue.txt"
        )

        system_prompt = prompt_path.read_text(encoding="utf-8")

        # 5. Prepare user information
        user_data = {
            "developer_profile": developer_profile,

            "selected_issue": {
                "id": issue.get("id"),
                "title": issue.get("title"),
                "repository": repository,
                "url": issue.get("url"),
                "body": (issue.get("body") or "")[:2000],
                "labels": issue.get("labels", []),
                "comments": (issue.get("comments") or [])[:5]
            },

            "repository_documentation": repository_context,

            "repository_file_tree": {
                "default_branch": repository_tree.get("default_branch"),
                "paths": repository_tree.get("paths", [])[:150],
                "truncated": repository_tree.get("truncated", False)
            },

            "verified_commands": verified_commands
        }

        #checking how much context we're sending to Groq
        logger.info(
            "Coach prompt size: %s characters",
            len(system_prompt)
        )

        logger.info(
            "Coach user context size: %s characters",
            len(json.dumps(user_data))
        )
        

        # 6. Call Groq
        client = AsyncGroq(
            api_key=settings.groq_api_key,
            timeout=45.0
        )

        response = await client.chat.completions.create(
            model=settings.groq_model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": json.dumps(user_data)
                }
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
            max_completion_tokens=1500
        )

        # 7. Parse AI response
        content = response.choices[0].message.content

        if not content:
            raise ValueError("Groq returned an empty response.")

        guide = json.loads(content)

        if not validate_coach_guide(guide):
            raise ValueError("Groq returned an invalid coaching guide.")

        if not isinstance(guide, dict):
            raise ValueError("Invalid coaching response format.")

        return {
            "status": "success",
            "repository": repository,
            "documentation_files": repository_context[
                "available_files"
            ],
            "guide": guide
        }

    except Exception:
        logger.exception("Implementation coach generation failed.")

        return {
            "status": "error",
            "message": "Could not generate the implementation guide.",
            "guide": None
        }

    finally:
        if client:
            await client.close()
