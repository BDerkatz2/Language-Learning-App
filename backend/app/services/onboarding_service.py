"""Onboarding service for user preferences"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User
from typing import List


class OnboardingService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def complete_onboarding(
        self,
        user_id: str,
        language: str,
        proficiency_level: str,
        learning_goals: List[str]
    ):
        """Save user onboarding preferences"""

        # Get user
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()

        if not user:
            raise ValueError("User not found")

        # Update user preferences
        user.preferred_language = language
        user.proficiency_level = proficiency_level
        user.learning_goals = learning_goals  # Assuming JSONB field
        user.onboarding_completed = True

        await self.db.commit()
        await self.db.refresh(user)

        return user
