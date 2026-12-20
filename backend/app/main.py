
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import settings


from app.routes.profile import router as profile_router
from app.routes.issues import router as issues_router
from app.routes.ladder import router as ladder_router
from app.routes.coach import router as coach_router
from app.routes.codebase import router as codebase_router

app = FastAPI(
    title="RepoCompass",
    description="Your AI-powered Open Source Contribution Coach",
    version="1.0.0"
)

origins = [
    origin.strip()
    for origin in settings.allowed_origins.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.rstrip("/") for origin in origins],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(profile_router)
app.include_router(issues_router)
app.include_router(ladder_router)
app.include_router(coach_router)
app.include_router(codebase_router)

@app.get("/")
async def root():
    return {
        "message": "Welcome to RepoCompass",
        "status": "running"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
