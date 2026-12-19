# What this file does:
# - get_headers() prepares the headers GitHub expects and adds your token if configured.
# - get_github_profile() fetches the user's public profile.
# - get_user_repositories() fetches up to 30 recently updated repositories and excludes forks for our initial skill analysis.




import httpx

from fastapi import HTTPException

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
    


async def get_github_profile(username: str):
    url = f"{GITHUB_API}/users/{username}"

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(url, headers=get_headers())

    if response.status_code == 404:
        raise HTTPException(status_code=404, detail="GitHub user not found")

    if response.status_code == 403:
        raise HTTPException(
            status_code=429,
            detail="GitHub API rate limit reached. Please try again later."
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="Could not retrieve GitHub profile"
        )

    data = response.json()

    return {
        "username": data["login"],
        "name": data.get("name"),
        "bio": data.get("bio"),
        "avatar_url": data["avatar_url"],
        "profile_url": data["html_url"],
        "location": data.get("location"),
        "public_repos": data["public_repos"],
        "followers": data["followers"],
        "following": data["following"],
        "created_at": data["created_at"],
    }


async def get_user_repositories(username: str):
    url = f"{GITHUB_API}/users/{username}/repos"

    params = {
        "type": "owner",
        "sort": "updated",
        "per_page": 30,
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(
            url,
            headers=get_headers(),
            params=params
        )

    if response.status_code == 404:
        raise HTTPException(status_code=404, detail="GitHub user not found")

    if response.status_code == 403:
        raise HTTPException(
            status_code=429,
            detail="GitHub API rate limit reached. Please try again later."
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="Could not retrieve GitHub repositories"
        )

    repositories = response.json()

    return [
        {
            "name": repo["name"],
            "full_name": repo["full_name"],
            "description": repo.get("description"),
            "url": repo["html_url"],
            "language": repo.get("language"),
            "topics": repo.get("topics", []),
            "stars": repo["stargazers_count"],
            "forks": repo["forks_count"],
            "updated_at": repo["updated_at"],
            "is_fork": repo["fork"],
        }
        for repo in repositories
        if not repo["fork"]
    ]

