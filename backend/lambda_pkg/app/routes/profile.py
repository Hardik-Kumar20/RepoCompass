# created our first actual product endpoint

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.services.github_service import (
    get_github_profile,
    get_user_repositories,
)

from app.services.skill_service import infer_skills

router = APIRouter(
    prefix="/api/profile",
    tags=["Profile"]
)

class ProfileRequest(BaseModel):
    manual_skills: list[str] = Field(default_factory=list)


@router.post("/{username}")
async def get_profile(username: str, request: ProfileRequest):
    profile = await get_github_profile(username)
    repositories = await get_user_repositories(username)

    skills = infer_skills(
        repositories,
        request.manual_skills
    )

    return {
        "profile": profile,
        "repositories": repositories,
        "repository_count": len(repositories),
        "skills": skills
    }
