import asyncio
import base64
import re
from urllib.parse import urlparse

import httpx
from fastapi import APIRouter, HTTPException, Query

from app.config.settings import settings
from app.utils.cache import get_cached, set_cached

router = APIRouter(prefix="/api/codebase", tags=["codebase"])

GITHUB_API = "https://api.github.com"
MAX_FILES = 250
CACHE_TTL_SECONDS = 3600


def _get_headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if settings.github_token:
        headers["Authorization"] = f"Bearer {settings.github_token}"
    return headers


def _parse_github_repo_url(url: str) -> tuple[str, str]:
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"} or parsed.netloc.lower() != "github.com":
        raise HTTPException(
            status_code=400,
            detail="Enter a valid GitHub repository URL like https://github.com/owner/repository.",
        )

    parts = [p for p in parsed.path.split("/") if p]
    if len(parts) < 2:
        raise HTTPException(
            status_code=400,
            detail="URL must include both owner and repository name.",
        )

    owner = parts[0]
    repo = re.sub(r"\.git$", "", parts[1], flags=re.IGNORECASE)
    return owner, repo


async def _fetch_readme(
    client: httpx.AsyncClient,
    owner: str,
    repo: str,
) -> str:
    response = await client.get(
        f"{GITHUB_API}/repos/{owner}/{repo}/readme",
        headers=_get_headers(),
    )
    if response.status_code != 200:
        return ""

    data = response.json()
    if data.get("encoding") != "base64" or not data.get("content"):
        return ""

    return base64.b64decode(data["content"]).decode("utf-8", errors="replace")


async def _fetch_file_tree(
    client: httpx.AsyncClient,
    owner: str,
    repo: str,
    default_branch: str,
) -> tuple[list[str], bool]:
    response = await client.get(
        f"{GITHUB_API}/repos/{owner}/{repo}/git/trees/{default_branch}",
        headers=_get_headers(),
        params={"recursive": "1"},
    )
    if response.status_code != 200:
        return [], False

    data = response.json()
    tree = data.get("tree", [])
    github_truncated = bool(data.get("truncated", False))

    paths = [
        item["path"]
        for item in tree
        if item.get("type") == "blob" and item.get("path")
    ]

    capped = len(paths) > MAX_FILES
    return paths[:MAX_FILES], (github_truncated or capped)


@router.get("")
async def get_codebase_guide(url: str = Query(..., description="Public GitHub repository URL")):
    owner, repo = _parse_github_repo_url(url)
    cache_key = f"codebase:{owner.lower()}:{repo.lower()}"

    cached = get_cached(cache_key)
    if cached is not None:
        return cached

    try:
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            repo_response = await client.get(
                f"{GITHUB_API}/repos/{owner}/{repo}",
                headers=_get_headers(),
            )

            if repo_response.status_code == 404:
                raise HTTPException(
                    status_code=404,
                    detail=f"Repository '{owner}/{repo}' was not found or is private.",
                )
            if repo_response.status_code in {403, 429}:
                raise HTTPException(
                    status_code=429,
                    detail="GitHub API rate limit reached. Check that GITHUB_TOKEN is set in backend/.env.",
                )
            if repo_response.status_code != 200:
                raise HTTPException(
                    status_code=502,
                    detail=f"GitHub returned status {repo_response.status_code} for {owner}/{repo}.",
                )

            repo_data = repo_response.json()
            canonical_name = repo_data.get("full_name", f"{owner}/{repo}")
            owner, repo = canonical_name.split("/", 1)

            default_branch = repo_data.get("default_branch", "main")

            readme, (files, truncated) = await asyncio.gather(
                _fetch_readme(client, owner, repo),
                _fetch_file_tree(client, owner, repo, default_branch),
            )

    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Could not connect to GitHub: {exc}",
        ) from exc

    result = {
        "name": repo_data.get("full_name", f"{owner}/{repo}"),
        "description": repo_data.get("description") or "",
        "url": repo_data.get("html_url", f"https://github.com/{owner}/{repo}"),
        "language": repo_data.get("language") or "Not specified",
        "stars": repo_data.get("stargazers_count", 0),
        "readme": readme,
        "files": files,
        "truncated": truncated,
    }

    set_cached(cache_key, result, ttl_seconds=CACHE_TTL_SECONDS)
    return result
