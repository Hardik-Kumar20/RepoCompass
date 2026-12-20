# - LadderRequest defines the JSON input expected by the endpoint.
# - developer_profile carries the developer's skills, experience and goal.
# - issues carries the discovered and analyzed GitHub issues.
# - generate_contribution_ladder() sends the data to existing Groq service.



from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.services.ladder_service import generate_contribution_ladder


router = APIRouter(
    prefix="/api/ladder",
    tags=["Contribution Ladder"]
)



class LadderRequest(BaseModel):
    developer_profile: dict
    issues: list[dict] = Field(default_factory=list)



@router.post("/generate")
async def create_ladder(request: LadderRequest):
    """
    Generate a personalized open-source contribution ladder.
    Only confirmed available issues are eligible.
    """
    result = await generate_contribution_ladder(
        developer_profile=request.developer_profile,
        issues=request.issues
    )


    return result