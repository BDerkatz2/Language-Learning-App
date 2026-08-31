"""Learning plan service - generate personalized study plans"""

from typing import Optional, Dict, List
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.services.claude_service import ClaudeService
from app.models.user import User, LearningPlan, UserProgress

logger = logging.getLogger(__name__)


class LearningPlanService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.claude_service = ClaudeService()

    async def create_learning_plan(
        self,
        user_id: str,
        target_language: str,
        level: str,
        goals: List[str],
        available_time: int,
        interests: Optional[List[str]] = None
    ) -> Dict:
        """Generate a personalized learning plan for a user"""
        try:
            # Get user info
            result = await self.db.execute(
                select(User).where(User.id == user_id)
            )
            user = result.scalar_one_or_none()
            
            if not user:
                return {
                    "success": False,
                    "error": "User not found"
                }
            
            # Generate plan using Claude
            plan_data = await self.claude_service.generate_learning_plan(
                user_level=level,
                target_language=target_language,
                native_language=user.native_language,
                learning_goals=goals,
                available_time=available_time,
                interests=interests or []
            )
            
            # Save to database
            learning_plan = LearningPlan(
                user_id=user_id,
                language=target_language,
                level=level,
                plan_data=plan_data,
                current_week=1
            )
            
            self.db.add(learning_plan)
            await self.db.commit()
            await self.db.refresh(learning_plan)
            
            return {
                "success": True,
                "plan_id": learning_plan.id,
                "plan": plan_data
            }
            
        except Exception as e:
            logger.error(f"Error creating learning plan: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def get_user_learning_plan(
        self,
        user_id: str,
        language: Optional[str] = None
    ) -> Dict:
        """Get user's learning plan"""
        try:
            query = select(LearningPlan).where(LearningPlan.user_id == user_id)
            
            if language:
                query = query.where(LearningPlan.language == language)
            
            result = await self.db.execute(query)
            plans = result.scalars().all()
            
            return {
                "success": True,
                "plans": [
                    {
                        "id": plan.id,
                        "language": plan.language,
                        "level": plan.level,
                        "current_week": plan.current_week,
                        "plan_data": plan.plan_data,
                        "created_at": plan.created_at.isoformat()
                    }
                    for plan in plans
                ]
            }
            
        except Exception as e:
            logger.error(f"Error getting learning plan: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def update_progress(
        self,
        user_id: str,
        lesson_id: str,
        completed: bool,
        score: Optional[float] = None,
        time_spent: Optional[int] = None
    ) -> Dict:
        """Update user's progress on a lesson"""
        try:
            # Check if progress record exists
            result = await self.db.execute(
                select(UserProgress).where(
                    UserProgress.user_id == user_id,
                    UserProgress.lesson_id == lesson_id
                )
            )
            progress = result.scalar_one_or_none()
            
            if progress:
                # Update existing record
                progress.completed = completed
                if score is not None:
                    progress.score = score
                if time_spent is not None:
                    progress.time_spent = time_spent
            else:
                # Create new record
                progress = UserProgress(
                    user_id=user_id,
                    lesson_id=lesson_id,
                    completed=completed,
                    score=score,
                    time_spent=time_spent
                )
                self.db.add(progress)
            
            await self.db.commit()
            await self.db.refresh(progress)
            
            return {
                "success": True,
                "progress_id": progress.id,
                "completed": progress.completed,
                "score": progress.score
            }
            
        except Exception as e:
            logger.error(f"Error updating progress: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def get_next_lesson(
        self,
        user_id: str,
        language: str
    ) -> Dict:
        """Get the next recommended lesson for the user"""
        try:
            # Get learning plan
            result = await self.db.execute(
                select(LearningPlan).where(
                    LearningPlan.user_id == user_id,
                    LearningPlan.language == language
                )
            )
            plan = result.scalar_one_or_none()
            
            if not plan:
                return {
                    "success": False,
                    "error": "No learning plan found"
                }
            
            # Get user's completed lessons
            result = await self.db.execute(
                select(UserProgress).where(
                    UserProgress.user_id == user_id,
                    UserProgress.completed == True
                )
            )
            completed_lessons = result.scalars().all()
            completed_ids = [p.lesson_id for p in completed_lessons]
            
            # Use Claude to determine next best lesson
            prompt = f"""Based on this learning plan and completed lessons, recommend the next lesson:

Learning Plan: {plan.plan_data}
Current Week: {plan.current_week}
Completed Lessons: {completed_ids}

Provide:
1. Next lesson recommendation
2. Focus areas
3. Estimated time
4. Prerequisites (if any)

Format as JSON."""

            response = await self.claude_service.generate_response(
                prompt=prompt,
                system_prompt="You are a language learning curriculum advisor."
            )
            
            return {
                "success": True,
                "recommendation": response,
                "plan_id": plan.id
            }
            
        except Exception as e:
            logger.error(f"Error getting next lesson: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def adjust_plan_difficulty(
        self,
        plan_id: str,
        performance_data: Dict
    ) -> Dict:
        """Adjust learning plan difficulty based on performance"""
        try:
            result = await self.db.execute(
                select(LearningPlan).where(LearningPlan.id == plan_id)
            )
            plan = result.scalar_one_or_none()
            
            if not plan:
                return {
                    "success": False,
                    "error": "Learning plan not found"
                }
            
            prompt = f"""Adjust this learning plan based on performance data:

Current Plan: {plan.plan_data}
Current Level: {plan.level}
Performance Data: {performance_data}

Provide adjusted plan with:
1. Modified difficulty level
2. Updated lesson progression
3. Additional practice areas
4. Reasoning for changes

Format as JSON."""

            adjusted_plan = await self.claude_service.generate_response(
                prompt=prompt,
                system_prompt="You are an adaptive learning system designer."
            )
            
            # Update plan
            plan.plan_data = {
                **plan.plan_data,
                "adjusted_plan": adjusted_plan,
                "adjustment_date": "now"
            }
            
            await self.db.commit()
            
            return {
                "success": True,
                "adjusted_plan": adjusted_plan
            }
            
        except Exception as e:
            logger.error(f"Error adjusting plan difficulty: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
