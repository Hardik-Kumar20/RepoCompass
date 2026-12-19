# - Searches GitHub for up to five skills.
# - Looks for open issues without an assignee.
# - Excludes pull requests returned by GitHub's issue search.
# - Removes duplicate issues found through multiple skills.
# - Prioritizes issues labelled good first issue and help wanted.
# - Returns the best 20 results according to a transparent initial score.



import asyncio
import httpx

from fastapi import HTTPException

from app.config.settings import settings

from app.services.availability_service import check_multiple_issues


GITHUB_API = "https://api.github.com"


def get_github_headers():
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2026-03-10",
    }

    if settings.github_token:
        headers["Authorization"] = f"Bearer {settings.github_token}"

    return headers


def collect_skills(skill_data: dict) -> list[str]:
    """Combine the developer's skill categories without duplicates."""

    skills = (
        skill_data.get("languages", [])
        + skill_data.get("github_detected_technologies", [])
        + skill_data.get("self_reported_skills", [])
    )


    # Remove the duplicate while maintaining the original order
    unique_skills = []
    seen = set()

    for skill in skills:
        normalized = skill.strip().lower()

        if normalized and normalized not in seen:
            seen.add(normalized)
            unique_skills.append(skill.strip())

    return unique_skills[:5]


async def search_issues_for_skill(
        client: httpx.AsyncClient,
        skill: str,
):
    """Search GitHub for open, unassigned issues matching one skill."""

    query = f'is:issue is:open no:assignee "{skill}"'

    response = await client.get(
        f"{GITHUB_API}/search/issues",
        headers=get_github_headers(),
        params={
            "q": query,
            "sort": "updated",
            "order": "desc",
            "per_page": 10,
        },
    )

    if response.status_code == 403:
        raise HTTPException(
            status_code=429,
            detail="GitHub API rate limit reached. Please try again later."
        )
    
    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail={
                "message": "GitHub issue search failed",
                "github_status": response.status_code,
                "github_error": response.text[:500]
            }
    )
    
    return response.json().get("items", [])




def calculate_issue_score(issue: dict, matched_skills: list[str]) -> int:
    """A simple, heuristic scoring function for GitHub issues based on matched skills."""

    score = 30

    labels =[
        label["name"].lower()
        for label in issue.get("labels", [])
    ]

    if "good first issue" in labels:
        score += 30

    if "help wanted" in labels:
        score += 20

    if matched_skills:
        score += 20

    return min(score, 100)


def format_issue(issue: dict, matched_skills: list[str]) -> dict:
    repository_url = issue.get("repository_url", "")
    repository_name = "/".join(repository_url.rstrip("/").split("/")[-2:])

    labels = [
        label["name"]
        for label in issue.get("labels", [])
    ]

    score = calculate_issue_score(issue, matched_skills)

    return {
        "id": issue["id"],
        "number": issue["number"],
        "title": issue["title"],
        "repository": repository_name,
        "url": issue["html_url"],
        "body": (issue.get("body") or "")[:1500],
        "labels": labels,
        "comments": issue.get("comments", 0),
        "created_at": issue["created_at"],
        "updated_at": issue["updated_at"],
        "matched_skills": matched_skills,
        "recommendation_score": score,
    }



async def discover_issues(skill_data: dict) -> dict:
    skills = collect_skills(skill_data)

    if not skills:
        raise HTTPException(
            status_code=400,
            detail="No skills provided. Add GitHub or manual skills first."
        )

    async with httpx.AsyncClient(timeout=20.0) as client:
        results = await asyncio.gather(
            *[
                search_issues_for_skill(client, skill)
                for skill in skills
            ]
        )

    # Combine results and remove duplicate issues.
    issue_matches = {}

    for skill, issues in zip(skills, results):
        for issue in issues:

            # GitHub's issue search also returns pull requests.
            if "pull_request" in issue:
                continue

            issue_id = issue["id"]

            if issue_id not in issue_matches:
                issue_matches[issue_id] = {
                    "issue": issue,
                    "matched_skills": [],
                }

            issue_matches[issue_id]["matched_skills"].append(skill)

    formatted_issues = [
        format_issue(
            item["issue"],
            item["matched_skills"]
        )
        for item in issue_matches.values()
    ]

    formatted_issues.sort(
        key=lambda issue: issue["recommendation_score"],
        reverse=True
    )

    # Verify only the top 10 candidates.
    shortlisted_issues = formatted_issues[:10]

    checked_issues = await check_multiple_issues(
        shortlisted_issues
    )

    return {
        "searched_skills": skills,
        "total_issues": len(formatted_issues),
        "checked_issues": len(checked_issues),
        "issues": checked_issues,
    }
