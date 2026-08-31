"""Gamification service - handle XP, achievements, streaks, and leaderboards"""

from typing import Optional, Dict, List
from datetime import datetime, timedelta
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_

from app.models.user import User, UserProgress, UserAchievement

logger = logging.getLogger(__name__)


class GamificationService:
    def __init__(self, db: AsyncSession):
        self.db = db
        
        # XP rewards configuration
        self.xp_rewards = {
            "lesson_completed": 50,
            "perfect_score": 100,
            "daily_goal": 25,
            "weekly_streak": 150,
            "pronunciation_good": 30,
            "writing_submitted": 40,
            "friend_challenge_won": 75
        }
        
        # Achievement definitions
        self.achievements = {
            "first_lesson": {
                "name": "Getting Started",
                "description": "Complete your first lesson",
                "xp_reward": 100,
                "icon": "🎯"
            },
            "week_streak": {
                "name": "Week Warrior",
                "description": "Maintain a 7-day streak",
                "xp_reward": 200,
                "icon": "🔥"
            },
            "hundred_lessons": {
                "name": "Centennial",
                "description": "Complete 100 lessons",
                "xp_reward": 500,
                "icon": "💯"
            },
            "perfect_pronunciation": {
                "name": "Native Speaker",
                "description": "Get 10 perfect pronunciation scores",
                "xp_reward": 300,
                "icon": "🎤"
            },
            "social_butterfly": {
                "name": "Social Butterfly",
                "description": "Complete 5 challenges with friends",
                "xp_reward": 250,
                "icon": "🦋"
            }
        }

    async def award_xp(
        self,
        user_id: str,
        action: str,
        amount: Optional[int] = None
    ) -> Dict:
        """Award XP to a user for an action"""
        try:
            result = await self.db.execute(
                select(User).where(User.id == user_id)
            )
            user = result.scalar_one_or_none()
            
            if not user:
                return {
                    "success": False,
                    "error": "User not found"
                }
            
            # Get XP amount
            xp_amount = amount or self.xp_rewards.get(action, 0)
            
            # Award XP (assuming we add xp field to User model)
            # For now, we'll return the amount that should be awarded
            
            # Check for level up
            old_level = self._calculate_level(0)  # Would use user.total_xp
            new_xp = 0 + xp_amount  # Would be user.total_xp + xp_amount
            new_level = self._calculate_level(new_xp)
            
            level_up = new_level > old_level
            
            return {
                "success": True,
                "xp_awarded": xp_amount,
                "action": action,
                "total_xp": new_xp,
                "level": new_level,
                "level_up": level_up
            }
            
        except Exception as e:
            logger.error(f"Error awarding XP: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    def _calculate_level(self, total_xp: int) -> int:
        """Calculate level based on total XP"""
        # Using a simple formula: level = floor(sqrt(xp / 100))
        import math
        return int(math.sqrt(total_xp / 100)) + 1

    async def check_achievements(
        self,
        user_id: str
    ) -> Dict:
        """Check and award any new achievements"""
        try:
            # Get user's completed lessons count
            result = await self.db.execute(
                select(func.count(UserProgress.id)).where(
                    and_(
                        UserProgress.user_id == user_id,
                        UserProgress.completed == True
                    )
                )
            )
            lessons_completed = result.scalar() or 0
            
            # Get user's existing achievements
            result = await self.db.execute(
                select(UserAchievement).where(
                    UserAchievement.user_id == user_id
                )
            )
            existing_achievements = {a.achievement_id for a in result.scalars().all()}
            
            new_achievements = []
            
            # Check for first lesson
            if lessons_completed >= 1 and "first_lesson" not in existing_achievements:
                new_achievements.append("first_lesson")
            
            # Check for 100 lessons
            if lessons_completed >= 100 and "hundred_lessons" not in existing_achievements:
                new_achievements.append("hundred_lessons")
            
            # Award new achievements
            for achievement_id in new_achievements:
                achievement = UserAchievement(
                    user_id=user_id,
                    achievement_id=achievement_id,
                    name=self.achievements[achievement_id]["name"],
                    description=self.achievements[achievement_id]["description"]
                )
                self.db.add(achievement)
            
            if new_achievements:
                await self.db.commit()
            
            return {
                "success": True,
                "new_achievements": [
                    {
                        "id": aid,
                        **self.achievements[aid]
                    }
                    for aid in new_achievements
                ],
                "count": len(new_achievements)
            }
            
        except Exception as e:
            logger.error(f"Error checking achievements: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def calculate_streak(
        self,
        user_id: str
    ) -> Dict:
        """Calculate user's current streak"""
        try:
            # Get user's recent activity (from UserProgress)
            today = datetime.utcnow().date()
            result = await self.db.execute(
                select(func.date(UserProgress.created_at)).where(
                    UserProgress.user_id == user_id
                ).distinct().order_by(func.date(UserProgress.created_at).desc())
            )
            
            activity_dates = [row[0] for row in result.all()]
            
            if not activity_dates:
                return {
                    "success": True,
                    "current_streak": 0,
                    "longest_streak": 0
                }
            
            # Calculate current streak
            current_streak = 0
            check_date = today
            
            for activity_date in activity_dates:
                if activity_date == check_date or activity_date == check_date - timedelta(days=1):
                    current_streak += 1
                    check_date = activity_date - timedelta(days=1)
                else:
                    break
            
            # Calculate longest streak (simplified version)
            longest_streak = current_streak  # Would need more complex logic for actual longest
            
            return {
                "success": True,
                "current_streak": current_streak,
                "longest_streak": longest_streak,
                "last_activity": activity_dates[0].isoformat() if activity_dates else None
            }
            
        except Exception as e:
            logger.error(f"Error calculating streak: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def get_leaderboard(
        self,
        language: Optional[str] = None,
        timeframe: str = "all_time",
        limit: int = 100
    ) -> Dict:
        """Get leaderboard rankings"""
        try:
            # This is a simplified version - would need to track XP in User model
            query = select(User).where(User.is_active == True)
            
            # Would add filtering and ordering by XP
            # query = query.order_by(User.total_xp.desc()).limit(limit)
            
            result = await self.db.execute(query.limit(limit))
            users = result.scalars().all()
            
            leaderboard = [
                {
                    "rank": idx + 1,
                    "user_id": user.id,
                    "name": user.full_name or "Anonymous",
                    "total_xp": 0,  # Would be user.total_xp
                    "level": 1  # Would be calculated from XP
                }
                for idx, user in enumerate(users)
            ]
            
            return {
                "success": True,
                "leaderboard": leaderboard,
                "timeframe": timeframe,
                "language": language
            }
            
        except Exception as e:
            logger.error(f"Error getting leaderboard: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def get_user_stats(
        self,
        user_id: str
    ) -> Dict:
        """Get comprehensive user statistics"""
        try:
            # Get lessons completed
            result = await self.db.execute(
                select(func.count(UserProgress.id)).where(
                    and_(
                        UserProgress.user_id == user_id,
                        UserProgress.completed == True
                    )
                )
            )
            lessons_completed = result.scalar() or 0
            
            # Get average score
            result = await self.db.execute(
                select(func.avg(UserProgress.score)).where(
                    and_(
                        UserProgress.user_id == user_id,
                        UserProgress.score.isnot(None)
                    )
                )
            )
            avg_score = result.scalar() or 0
            
            # Get total study time
            result = await self.db.execute(
                select(func.sum(UserProgress.time_spent)).where(
                    UserProgress.user_id == user_id
                )
            )
            total_time = result.scalar() or 0
            
            # Get streak info
            streak_info = await self.calculate_streak(user_id)
            
            # Get achievements count
            result = await self.db.execute(
                select(func.count(UserAchievement.id)).where(
                    UserAchievement.user_id == user_id
                )
            )
            achievements_count = result.scalar() or 0
            
            return {
                "success": True,
                "stats": {
                    "lessons_completed": lessons_completed,
                    "average_score": round(avg_score, 2),
                    "total_study_time_minutes": total_time // 60 if total_time else 0,
                    "current_streak": streak_info.get("current_streak", 0),
                    "longest_streak": streak_info.get("longest_streak", 0),
                    "achievements_unlocked": achievements_count,
                    "total_xp": 0,  # Would be from user.total_xp
                    "level": 1  # Would be calculated
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting user stats: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
