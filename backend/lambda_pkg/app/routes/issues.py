

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.services.issue_service import discover_issues


router = APIRouter(
    prefix="/api/issues",
    tags=["Issue Discovery"]
)

class IssueDiscoveryRequest(BaseModel):
    languages: list[str] = Field(default_factory=list)
    github_detected_technologies: list[str] = Field(default_factory=list)
    self_reported_skills: list[str] = Field(default_factory=list)


@router.post("/discover")
async def discover(
    request: IssueDiscoveryRequest
):
    skill_data = request.model_dump()

    return await discover_issues(skill_data)