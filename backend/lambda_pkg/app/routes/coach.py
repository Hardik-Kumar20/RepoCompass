


from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services.coach_service import generate_implementation_guide

router = APIRouter(
    prefix="/api/coach",
    tags=["Implementation Coach"]
)


class CoachRequest(BaseModel):
    developer_profile: dict
    issue: dict


@router.post("/generate")
async def generate_coach_guide(request: CoachRequest):
    """
    Generate a personalized implementation guide
    for a selected GitHub issue.
    """

    if not request.issue.get("repository"):
        raise HTTPException(
            status_code=400,
            detail="Repository information is required."
        )

    if not request.issue.get("title"):
        raise HTTPException(
            status_code=400,
            detail="Issue title is required."
        )

    result = await generate_implementation_guide(
        developer_profile=request.developer_profile,
        issue=request.issue
    )

    if result.get("status") == "error":
        raise HTTPException(
            status_code=500,
            detail=result.get("message", "Coach generation failed.")
        )

    return result
