# - Searches GitHub for up to five skills.
# - Looks for open issues without an assignee.
# - Excludes pull requests returned by GitHub's issue search.
# - Removes duplicate issues found through multiple skills.
# - Prioritizes issues labelled good first issue and help wanted.
# - Returns the best 20 results according to a transparent initial score.



import asyncio
import httpx

from datetime import datetime, timedelta, timezone

from fastapi import HTTPException

from app.config.settings import settings

from app.services.availability_service import check_multiple_issues

from app.services.llm_service import estimate_issue_difficulty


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

    return unique_skills[:3]


async def search_issues_for_skill(
    client: httpx.AsyncClient,
    skill: str,
):
    """Search GitHub for fresh, open, unassigned, low-comment issues with no linked PR."""
    since_date = (datetime.now(timezone.utc) - timedelta(days=14)).strftime("%Y-%m-%d")
    query = (
        f'is:issue is:open no:assignee -linked:pr '
        f'comments:<=2 created:>={since_date} "{skill}"'
    )

    response = await client.get(
        f"{GITHUB_API}/search/issues",
        headers=get_github_headers(),
        params={
            "q": query,
            "sort": "created",
            "order": "desc",
            "per_page": 10,
        },
    )

    if response.status_code == 403:
        raise HTTPException(
            status_code=429,
            detail="GitHub API rate limit reached. Please try again later.",
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail={
                "message": "GitHub issue search failed",
                "github_status": response.status_code,
                "github_error": response.text[:500],
            },
        )

    return response.json().get("items", [])





def is_relevant_issue(issue: dict)-> bool:
    """Filter out automated dashboards and bot-generated dependency update issues."""

    title = (issue.get("title") or "").lower()
    author = (issue.get("user") or {}).get("login", "").lower()


    labels ={
        label.get("name", "").lower()
        for label in issue.get("labels", [])
    }

    # Known automated bot accounts
    bot_keywords = [
        "dependabot",
        "renovate",
        "mend",
        "greenkeeper",
    ]

    if any(bot in author for bot in bot_keywords):
        return False
    
    # Automated dasboard issues
    dashboard_keywords = [
        "dependency dashboard",
        "renovate dashboard",
    ]

    if any(keyword in title for keyword in dashboard_keywords):
        return False
    
      # Dependency update issues created by automation
    if (
        "dependencies" in labels
        and any(word in title for word in ["update", "bump", "upgrade"])
    ):
        return False

    return True




def calculate_issue_score(
    issue: dict,
    matched_skills: list[str]
) -> int:

    score = 0

    title = (issue.get("title") or "").lower()
    body = (issue.get("body") or "").lower()

    labels = {
        label["name"].lower()
        for label in issue.get("labels", [])
    }

    # 1. Skill relevance (30 points)
    if matched_skills:
        score += min(len(matched_skills) * 10, 30)

    # 2. Beginner-friendly labels (20 points)
    if "good first issue" in labels:
        score += 20

    elif "beginner" in labels or "easy" in labels:
        score += 15

    # 3. Description quality (15 points)
    if len(body) >= 300:
        score += 15
    elif len(body) >= 100:
        score += 10
    elif len(body) >= 30:
        score += 5

    # 4. Repository activity (15 points)
    # Recent updates suggest the issue is being maintained.
    from datetime import datetime, timezone

    updated_at = issue.get("updated_at")

    if updated_at:
        updated = datetime.fromisoformat(
            updated_at.replace("Z", "+00:00")
        )

        days_old = (
            datetime.now(timezone.utc) - updated
        ).days

        if days_old <= 30:
            score += 15
        elif days_old <= 90:
            score += 10
        elif days_old <= 180:
            score += 5

    # 5. Help wanted (10 points)
    if "help wanted" in labels:
        score += 10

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




async def add_difficulty_estimates(issues: list[dict]) -> list[dict]:
    """Estimate difficulty only for likely_available issues to conserve Groq TPM."""
    semaphore = asyncio.Semaphore(1)

    async def estimate_one(issue: dict):
        status = (issue.get("availability") or {}).get("status")
        if status != "likely_available":
            issue["difficulty_analysis"] = {
                "difficulty": "unknown",
                "confidence": 0.0,
                "reasoning": f"Skipped difficulty estimate because issue is {status or 'unknown'}.",
                "required_knowledge": [],
                "estimated_effort": "Unknown",
                "implementation_risks": [],
            }
            return issue

        async with semaphore:
            issue["difficulty_analysis"] = await estimate_issue_difficulty(issue)
        return issue

    return await asyncio.gather(*[estimate_one(issue) for issue in issues])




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

            if not is_relevant_issue(issue):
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
        key=lambda issue: (issue["recommendation_score"], issue["created_at"]),
        reverse=True,
    )


    # Verify only the top 10 candidates.
    shortlisted_issues = formatted_issues[:5]

    checked_issues = await check_multiple_issues(
        shortlisted_issues
    )

        # Only keep issues we can actually recommend to newcomers.
    available_issues = [
        issue
        for issue in checked_issues
        if (issue.get("availability") or {}).get("status") == "likely_available"
    ]

    analyzed_issues = await add_difficulty_estimates(available_issues)

    return {
        "searched_skills": skills,
        "total_issues": len(formatted_issues),
        "checked_issues": len(checked_issues),
        "filtered_out_count": len(checked_issues) - len(available_issues),
        "issues": analyzed_issues,
    }
