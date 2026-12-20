import asyncio
import re

import httpx

from app.config.settings import settings
from app.services.llm_service import analyze_claim_intent

GITHUB_API = "https://api.github.com"


def get_headers():
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2026-03-10",
    }

    if settings.github_token:
        headers["Authorization"] = f"Bearer {settings.github_token}"

    return headers


async def check_issue_availability(
    client: httpx.AsyncClient,
    repository: str,
    issue_number: int,
):
    owner, repo = repository.split("/", 1)
    issue_url = f"{GITHUB_API}/repos/{owner}/{repo}/issues/{issue_number}"

    result = {
        "status": "likely_available",
        "reasons": [],
        "checked": True,
    }

    try:
        issue_response = await client.get(issue_url, headers=get_headers())

        if issue_response.status_code != 200:
            result["status"] = "unknown"
            result["reasons"].append("Could not verify the issue status.")
            return result

        issue = issue_response.json()

        if issue.get("state") != "open":
            result["status"] = "unavailable"
            result["reasons"].append("Issue is closed.")
            return result

        if issue.get("assignees"):
            result["status"] = "unavailable"
            result["reasons"].append("Issue already has an assignee.")
            return result

        # Check repository status.
        repo_response = await client.get(
            f"{GITHUB_API}/repos/{owner}/{repo}",
            headers=get_headers(),
        )

        if repo_response.status_code == 200:
            if repo_response.json().get("archived"):
                result["status"] = "unavailable"
                result["reasons"].append("Repository is archived.")
                return result

        # Check competing open PRs BEFORE spending Groq tokens on comments.
        pr_response = await client.get(
            f"{GITHUB_API}/repos/{owner}/{repo}/pulls",
            headers=get_headers(),
            params={"state": "open", "per_page": 100},
        )

        if pr_response.status_code == 200:
            pull_requests = pr_response.json()

            issue_reference_pattern = re.compile(
                rf"(?<![\w/])(?:{re.escape(owner)}/{re.escape(repo)})?#"
                rf"{issue_number}(?!\d)"
                rf"|https?://github\.com/"
                rf"{re.escape(owner)}/{re.escape(repo)}"
                rf"/issues/{issue_number}(?!\d)",
                re.IGNORECASE,
            )
            closing_pattern = re.compile(
                r"\b(?:close[sd]?|fix(?:es|ed)?|resolve[sd]?)\b",
                re.IGNORECASE,
            )

            for pr in pull_requests:
                pr_text = f"{pr.get('title', '')}\n{pr.get('body') or ''}"
                if (
                    issue_reference_pattern.search(pr_text)
                    and closing_pattern.search(pr.get("body") or "")
                ):
                    result["status"] = "unavailable"
                    result["reasons"].append(
                        "An open pull request explicitly references "
                        "this issue with a closing keyword."
                    )
                    return result
        else:
            result["status"] = "unknown"
            result["reasons"].append("Could not verify competing pull requests.")

        # Skip comment fetch and Groq call when the issue has zero comments.
        if issue.get("comments", 0) == 0:
            result["reasons"].append("No comments or competing PR detected.")
            return result

        comments_response = await client.get(
            f"{issue_url}/comments",
            headers=get_headers(),
            params={"per_page": 8, "sort": "created", "direction": "desc"},
        )

        if comments_response.status_code == 200:
            comments = comments_response.json()
            ai_result = await analyze_claim_intent(comments)
            claim_status = ai_result["claim_status"]

            if claim_status == "claimed":
                result["status"] = "potentially_claimed"
                result["reasons"].append(
                    f"AI detected that someone may have claimed this issue. {ai_result['summary']}"
                )
            elif claim_status == "uncertain":
                result["status"] = "potentially_claimed"
                result["reasons"].append(
                    "AI found ambiguous comments that may indicate someone intends "
                    f"to work on this issue. {ai_result['summary']}"
                )
            elif claim_status == "not_claimed":
                if result["status"] != "unknown":
                    result["status"] = "likely_available"
                result["reasons"].append(
                    "AI did not detect anyone expressing an intention to work on this issue."
                )
            else:
                result["status"] = "unknown"
                result["reasons"].append(
                    f"AI could not verify whether someone has claimed this issue. {ai_result['summary']}"
                )
        else:
            result["status"] = "unknown"
            result["reasons"].append("Could not retrieve issue comments from GitHub.")

        if not result["reasons"]:
            result["reasons"].append("No assignment, claim, or competing PR was detected.")

        return result

    except httpx.RequestError:
        result["status"] = "unknown"
        result["reasons"].append("Could not connect to GitHub to verify availability.")
        return result


async def check_multiple_issues(issues: list) -> list:
    semaphore = asyncio.Semaphore(4)

    async with httpx.AsyncClient(timeout=15.0) as client:

        async def limited_check(issue):
            async with semaphore:
                availability = await check_issue_availability(
                    client,
                    issue["repository"],
                    issue["number"],
                )
                return {**issue, "availability": availability}

        return await asyncio.gather(*[limited_check(issue) for issue in issues])
