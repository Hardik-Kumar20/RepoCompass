# What have we implemented?
# - Checks whether the issue is open.
# - Checks assignees.
# - Checks whether the repository is archived.
# - Searches recent comments for claim-related language.
# - Looks for open pull requests referencing the issue.
# - Limits concurrent checks to five to reduce API pressure.


import asyncio
import httpx

from app.config.settings import settings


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

            claim_keywords = [
                "i'll work on this",
                "i will work on this",
                "i'd like to work on this",
                "i would like to work on this",
                "i am working on this",
                "i'm working on this",
                "i'll take this",
                "assign this to me",
                "can i work on this",
            ]

            for comment in comments:
                comment_text = (
                    comment.get("body") or ""
                ).lower()

                if any(
                    keyword in comment_text
                    for keyword in claim_keywords
                ):
                    result["status"] = "potentially_claimed"
                    result["reasons"].append(
                        "A recent comment may indicate someone has claimed this issue."
                    )
                    break

        # Search for open PRs mentioning the issue.
        pr_response = await client.get(
            f"{GITHUB_API}/repos/{owner}/{repo}/pulls",
            headers=get_headers(),
            params={"state": "open", "per_page": 100},
        )

        if pr_response.status_code == 200:
            pull_requests = pr_response.json()

            for pr in pull_requests:
                pr_text = (
                    f"{pr.get('title', '')} "
                    f"{pr.get('body') or ''}"
                ).lower()

                references = [
                    f"#{issue_number}",
                    f"issues/{issue_number}",
                ]

                if any(ref in pr_text for ref in references):
                    result["status"] = "unavailable"
                    result["reasons"].append(
                        "An open pull request may already address this issue."
                    )
                    break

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

    


