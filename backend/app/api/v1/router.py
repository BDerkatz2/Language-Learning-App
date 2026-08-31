from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth,
    users,
    learning_plans,
    lessons,
    speech,
    tone,
    tone_visualization,
    writing,
    gamification,
    challenges,
    social,
    content,
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(learning_plans.router, prefix="/learning-plans", tags=["Learning Plans"])
api_router.include_router(lessons.router, prefix="/lessons", tags=["Lessons"])
api_router.include_router(speech.router, prefix="/speech", tags=["Speech Recognition"])
api_router.include_router(tone.router, prefix="/tone", tags=["Tone Detection"])
api_router.include_router(tone_visualization.router, prefix="/tone", tags=["Tone Visualization"])
api_router.include_router(writing.router, prefix="/writing", tags=["Writing Practice"])
api_router.include_router(gamification.router, prefix="/gamification", tags=["Gamification"])
api_router.include_router(challenges.router, prefix="/challenges", tags=["Challenges"])
api_router.include_router(social.router, prefix="/social", tags=["Social"])
api_router.include_router(content.router, prefix="/content", tags=["Content"])
