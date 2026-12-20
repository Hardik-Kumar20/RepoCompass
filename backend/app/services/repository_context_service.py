

import re 
import json

from urllib.parse import quote

import base64
import logging
import httpx

from app.utils.cache import get_cached, set_cached

from app.services.github_service import get_headers

logger = logging.getLogger(__name__)

GITHUB_API = "https://api.github.com"

DOCUMENTATION_FILES = [
    "CONTRIBUTING.md",
    ".github/CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "README.md",
    "package.json",
    "requirements.txt",
    "pyproject.toml",
    "Makefile",
]

MAX_FILE_SIZE = 50_000
MAX_TOTAL_CONTEXT = 6_000


async def fetch_repository_file(
    owner: str,
    repo: str,
    file_path: str
) -> dict | None:
    """
    Fetch and decode one file from a public GitHub repository.
    Returns None if the file is missing or cannot be retrieved.
    """

    url = f"{GITHUB_API}/repos/{owner}/{repo}/contents/{file_path}"

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(
                url,
                headers=get_headers()
            )

        if response.status_code == 404:
            return None

        response.raise_for_status()
        data = response.json()

        if data.get("type") != "file":
            return None

        if data.get("size", 0) > MAX_FILE_SIZE:
            logger.warning("Skipping oversized file: %s", file_path)
            return None

        if data.get("encoding") != "base64":
            return None

        content = base64.b64decode(data["content"]).decode(
            "utf-8",
            errors="replace"
        )

        return {
            "name": data.get("name"),
            "path": data.get("path"),
            "content": content
        }

    except httpx.HTTPStatusError as exc:
        logger.exception(
            "GitHub returned HTTP %s for %s",
            exc.response.status_code,
            file_path
        )

    except httpx.RequestError:
        logger.exception(
            "Network error while fetching %s",
            file_path
        )

    except Exception:
        logger.exception(
            "Unexpected error fetching %s",
            file_path
        )

    return None





async def fetch_repository_file_tree(
    owner: str,
    repo: str
) -> dict:
    """
    Fetch actual repository file paths from GitHub.
    """

    cache_key = f"repo_tree:{owner.lower()}/{repo.lower()}"

    cached_tree = get_cached(cache_key)
    if cached_tree is not None:
        logger.info("Repository tree cache HIT: %s/%s", owner, repo)
        return cached_tree

    headers = get_headers()

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            repo_response = await client.get(
                f"{GITHUB_API}/repos/{owner}/{repo}",
                headers=headers
            )
            repo_response.raise_for_status()

            default_branch = repo_response.json()["default_branch"]

            tree_response = await client.get(
                f"{GITHUB_API}/repos/{owner}/{repo}/git/trees/"
                f"{quote(default_branch, safe='')}?recursive=1",
                headers=headers
            )
            tree_response.raise_for_status()

        data = tree_response.json()

        paths = [
            item["path"]
            for item in data.get("tree", [])
            if item.get("type") == "blob"
        ]

        result = {
            "default_branch": default_branch,
            "paths": paths[:5000],
            "truncated": data.get("truncated", False)
        }

        set_cached(cache_key, result, ttl_seconds=21600)
        return result

    except httpx.HTTPStatusError as exc:
        logger.exception(
            "GitHub returned HTTP %s for %s",
            exc.response.status_code,
            file_path
        )

    except httpx.RequestError:
        logger.exception(
            "Network error while fetching %s",
            file_path
        )

    except Exception:
        logger.exception(
            "Unexpected error fetching %s",
            file_path
        )

    return None


def extract_verified_commands(documents: list[dict]) -> dict:
    """
    Extract commands directly from repository configuration.
    """

    verified_commands = {}

    for document in documents:
        if document.get("path") != "package.json":
            continue

        try:
            package_data = json.loads(document["content"])
            scripts = package_data.get("scripts", {})

            if isinstance(scripts, dict):
                verified_commands["npm_scripts"] = scripts

        except (json.JSONDecodeError, TypeError):
            logger.warning("Could not parse package.json")

    return verified_commands





async def fetch_repository_documentation(
    owner: str,
    repo: str
) -> list[dict]:
    """
    Fetch repository documentation.
    Reuse cached documentation when available.
    """

    # Normalize repository identity
    owner = owner.lower()
    repo = repo.lower()

    cache_key = f"repo_docs:{owner}/{repo}"

    # 1. Check cache first
    cached_documents = get_cached(cache_key)

    if cached_documents is not None:
        logger.info("Repository documentation cache HIT: %s/%s", owner, repo)
        return cached_documents

    logger.info("Repository documentation cache MISS: %s/%s", owner, repo)

    # 2. Fetch documentation from GitHub
    documents = []

    for file_path in DOCUMENTATION_FILES:
        document = await fetch_repository_file(
            owner,
            repo,
            file_path
        )

        if document:
            documents.append(document)

    # 3. Cache successful results for 6 hours
    # Avoid caching an empty result caused by a temporary API failure.
    if documents:
        set_cached(
            cache_key,
            documents,
            ttl_seconds=21600
        )

    return documents



def prepare_repository_context(
    documents: list[dict]
) -> dict:
    """
    Organize documentation and limit the context sent to Groq.
    """

    context = []
    remaining = MAX_TOTAL_CONTEXT

    for document in documents:
        content = document.get("content", "")

        if not content or remaining <= 0:
            continue

        selected_content = content[:remaining]

        context.append({
            "file_name": document.get("name"),
            "file_path": document.get("path"),
            "content": selected_content,
            "truncated": len(selected_content) < len(content)
        })

        remaining -= len(selected_content)

    return {
        "documents": context,
        "available_files": [
            document.get("path") for document in documents
        ],
        "missing_documentation": [
            file_path
            for file_path in DOCUMENTATION_FILES
            if file_path not in [
                document.get("path") for document in documents
            ]
        ]
    }
