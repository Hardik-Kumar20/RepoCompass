# What have we implemented?
# - Checks whether the issue is open.
# - Checks assignees.
# - Checks whether the repository is archived.
# - Searches recent comments for claim-related language.
# - Looks for open pull requests referencing the issue.
# - Limits concurrent checks to five to reduce API pressure.


import asyncio
import httpx
import re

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
        issue_response = await client.get(
            issue_url,
            headers=get_headers(),
        )

        if issue_response.status_code != 200:
            result["status"] = "unknown"
            result["reasons"].append(
                "Could not verify the issue status."
            )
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
            repo_data = repo_response.json()

            if repo_data.get("archived"):
                result["status"] = "unavailable"
                result["reasons"].append(
                    "Repository is archived."
                )
                return result

        # Check recent comments for claims.
        comments_url = f"{issue_url}/comments"

        comments_response = await client.get(
            comments_url,
            headers=get_headers(),
            params={"per_page": 30, "sort": "created", "direction": "desc"},
        )

        if comments_response.status_code == 200:
            comments = comments_response.json()

            #Groq interpretation of comments to detect claim intent
            ai_result = await analyze_claim_intent(comments)

            claim_status = ai_result["claim_status"]

            if claim_status == "claimed":
                result["status"] = "potentially_claimed"

                result["reasons"].append("AI detected that someone may have claimed this issue." + ai_result["summary"])

            elif claim_status == "uncertain":
                result["status"] = "potentially_claimed"
                
                result["reasons"].append("AI found ambiguous comments that may indicate "
                    "someone intends to work on this issue." + ai_result["summary"])
                
            elif claim_status == "not_claimed":

                result["status"] = "likely_available"

                result["reasons"].append(
                    "AI did not detect anyone expressing an intention "
                    "to work on this issue."
                )
                
            elif claim_status == "unknown":
                result["status"] = "unknown"

                result["reasons"].append("AI could not verify whether someone has claimed this issue.")

            else:
                result["status"] = "unknown"

                result["reasons"].append("Could not retrieve issue comments from GitHub.")





        # Search for open PRs mentioning the issue.
        pr_response = await client.get(
            f"{GITHUB_API}/repos/{owner}/{repo}/pulls",
            headers=get_headers(),
            params={"state": "open", "per_page": 100},
        )

        if pr_response.status_code == 200:
            pull_requests = pr_response.json()

            #check if any PR references the issue number in its title or body
            # refernces such as #123 or owner/repo/123
            #and GITHUB issue URLs ending in /issues/12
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
                pr_text = (
                    f"{pr.get('title', '')}\n"
                    f"{pr.get('body') or ''}"
                ).lower()

                references_issue = bool(
                    issue_reference_pattern.search(pr_text)
                )

                has_closing_keyword = bool(
                    closing_pattern.search(pr.get("body") or "")
                )

                if references_issue and has_closing_keyword:

                    result["status"] = "unavailable"

                    result["reasons"].append(
                        "An open pull request explicitly references "
                        "this issue with a closing keyword."
                    )

                    break

        else:
            result["status"] = "unknown"

            result["reasons"].append(
                "Could not verify competing pull requests."
            )


                

        if not result["reasons"]:
            result["reasons"].append(
                "No assignment, claim, or competing PR was detected."
            )

        return result

    except httpx.RequestError:
        result["status"] = "unknown"
        result["reasons"].append(
            "Could not connect to GitHub to verify availability."
        )
        return result


async def check_multiple_issues(issues: list) -> list:
    semaphore = asyncio.Semaphore(5)

    async with httpx.AsyncClient(timeout=20.0) as client:

        async def limited_check(issue):
            async with semaphore:
                availability = await check_issue_availability(
                    client,
                    issue["repository"],
                    issue["number"],
                )

                return {
                    **issue,
                    "availability": availability,
                }

        return await asyncio.gather(
            *[
                limited_check(issue)
                for issue in issues
            ]
        )

    


