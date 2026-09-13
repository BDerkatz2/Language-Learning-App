"""Analytics service for tracking learning progress and statistics"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, case, cast, Float, desc
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging

from app.models.user import (
    User, UserProgress, LearningPlan, SpeechAnalysis,
    WritingSubmission, UserAchievement, Challenge
)
from app.models.gamification import GamificationStats, XpTransaction
from app.models.preferences import VocabularyItem, VocabularyReview
from app.core.cache import CacheService, CacheKeys, CacheTTL

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Service for comprehensive learning analytics"""

    def __init__(self, db: AsyncSession, cache_service: Optional[CacheService] = None):
        self.db = db
        self.cache = cache_service

    async def get_user_overview(self, user_id: str) -> Dict:
        """Get comprehensive user analytics overview"""
        # Try cache first
        if self.cache:
            cache_key = f"{CacheKeys.USER_PROGRESS}:overview:{user_id}"
            cached = await self.cache.get(cache_key)
            if cached:
                return cached

        try:
            # Get basic stats
            lessons_completed = await self._get_lessons_completed(user_id)
            total_study_time = await self._get_total_study_time(user_id)
            avg_score = await self._get_average_score(user_id)
            current_streak = await self._get_current_streak(user_id)

            # Get activity stats
            today_time = await self._get_study_time_for_period(user_id, days=1)
            week_time = await self._get_study_time_for_period(user_id, days=7)
            month_time = await self._get_study_time_for_period(user_id, days=30)

            # Get XP and level
            result = await self.db.execute(
                select(GamificationStats).where(GamificationStats.user_id == user_id)
            )
            gamification = result.scalar_one_or_none()

            total_xp = gamification.total_xp if gamification else 0
            current_level = self._calculate_level(total_xp)
            xp_to_next_level = self._xp_for_next_level(current_level) - total_xp

            # Get achievements count
            result = await self.db.execute(
                select(func.count(UserAchievement.id)).where(
                    UserAchievement.user_id == user_id
                )
            )
            achievements_count = result.scalar() or 0

            overview = {
                "user_id": user_id,
                "summary": {
                    "lessons_completed": lessons_completed,
                    "total_study_time_minutes": total_study_time,
                    "average_score": round(avg_score, 1) if avg_score else 0,
                    "current_streak_days": current_streak,
                    "total_xp": total_xp,
                    "current_level": current_level,
                    "xp_to_next_level": xp_to_next_level,
                    "achievements_unlocked": achievements_count
                },
                "recent_activity": {
                    "today_minutes": today_time,
                    "this_week_minutes": week_time,
                    "this_month_minutes": month_time
                },
                "timestamp": datetime.utcnow().isoformat()
            }

            # Cache result
            if self.cache:
                await self.cache.set(cache_key, overview, CacheTTL.MEDIUM)

            return overview

        except Exception as e:
            logger.error(f"Error getting user overview: {str(e)}")
            raise

    async def get_progress_by_language(self, user_id: str) -> Dict:
        """Get progress breakdown by language"""
        try:
            # Get all learning plans with progress
            result = await self.db.execute(
                select(
                    LearningPlan.language,
                    func.count(UserProgress.id).label('lessons_completed'),
                    func.avg(UserProgress.score).label('avg_score'),
                    func.sum(UserProgress.time_spent).label('total_time')
                )
                .outerjoin(UserProgress, UserProgress.user_id == user_id)
                .where(LearningPlan.user_id == user_id)
                .group_by(LearningPlan.language)
            )

            languages = []
            for row in result:
                languages.append({
                    "language": row.language,
                    "lessons_completed": row.lessons_completed or 0,
                    "average_score": round(float(row.avg_score or 0), 1),
                    "total_study_time_minutes": row.total_time or 0
                })

            return {
                "languages": languages,
                "total_languages": len(languages)
            }

        except Exception as e:
            logger.error(f"Error getting language progress: {str(e)}")
            raise

    async def get_activity_history(
        self,
        user_id: str,
        days: int = 30
    ) -> Dict:
        """Get daily activity history for the past N days"""
        try:
            start_date = datetime.utcnow() - timedelta(days=days)

            # Get activity by day
            result = await self.db.execute(
                select(
                    func.date(UserProgress.created_at).label('date'),
                    func.count(UserProgress.id).label('lessons'),
                    func.sum(UserProgress.time_spent).label('minutes')
                )
                .where(
                    and_(
                        UserProgress.user_id == user_id,
                        UserProgress.created_at >= start_date
                    )
                )
                .group_by(func.date(UserProgress.created_at))
                .order_by(func.date(UserProgress.created_at))
            )

            activity = []
            for row in result:
                activity.append({
                    "date": row.date.isoformat(),
                    "lessons_completed": row.lessons,
                    "study_time_minutes": row.minutes or 0
                })

            return {
                "period_days": days,
                "activity": activity,
                "total_days_active": len(activity)
            }

        except Exception as e:
            logger.error(f"Error getting activity history: {str(e)}")
            raise

    async def get_skill_breakdown(self, user_id: str) -> Dict:
        """Get performance breakdown by skill type"""
        try:
            # Get speech practice stats
            speech_result = await self.db.execute(
                select(
                    func.count(SpeechAnalysis.id).label('total'),
                    func.avg(
                        case(
                            (SpeechAnalysis.overall_score.isnot(None),
                             cast(SpeechAnalysis.overall_score, Float)),
                            else_=None
                        )
                    ).label('avg_score')
                )
                .where(SpeechAnalysis.user_id == user_id)
            )
            speech = speech_result.first()

            # Get writing practice stats
            writing_result = await self.db.execute(
                select(
                    func.count(WritingSubmission.id).label('total'),
                    func.avg(
                        case(
                            (WritingSubmission.grammar_score.isnot(None),
                             cast(WritingSubmission.grammar_score, Float)),
                            else_=None
                        )
                    ).label('avg_score')
                )
                .where(WritingSubmission.user_id == user_id)
            )
            writing = writing_result.first()

            # Get vocabulary stats
            vocab_result = await self.db.execute(
                select(
                    func.count(VocabularyItem.id).label('total'),
                    func.avg(VocabularyItem.mastery_level).label('avg_mastery')
                )
                .where(VocabularyItem.user_id == user_id)
            )
            vocab = vocab_result.first()

            return {
                "speaking": {
                    "total_sessions": speech.total or 0,
                    "average_score": round(float(speech.avg_score or 0), 1)
                },
                "writing": {
                    "total_submissions": writing.total or 0,
                    "average_score": round(float(writing.avg_score or 0), 1)
                },
                "vocabulary": {
                    "total_words": vocab.total or 0,
                    "average_mastery": round(float(vocab.avg_mastery or 0), 2)
                }
            }

        except Exception as e:
            logger.error(f"Error getting skill breakdown: {str(e)}")
            raise

    async def get_achievement_progress(self, user_id: str) -> Dict:
        """Get achievement progress and unlocked achievements"""
        try:
            # Get unlocked achievements
            result = await self.db.execute(
                select(UserAchievement)
                .where(UserAchievement.user_id == user_id)
                .order_by(desc(UserAchievement.unlocked_at))
            )
            unlocked = result.scalars().all()

            achievements_list = [
                {
                    "id": a.achievement_id,
                    "name": a.name,
                    "description": a.description,
                    "unlocked_at": a.unlocked_at.isoformat()
                }
                for a in unlocked
            ]

            # Get stats for near achievements
            lessons_completed = await self._get_lessons_completed(user_id)
            streak = await self._get_current_streak(user_id)

            # Define achievement milestones
            milestones = {
                "first_lesson": {"threshold": 1, "current": lessons_completed},
                "ten_lessons": {"threshold": 10, "current": lessons_completed},
                "fifty_lessons": {"threshold": 50, "current": lessons_completed},
                "hundred_lessons": {"threshold": 100, "current": lessons_completed},
                "week_streak": {"threshold": 7, "current": streak},
                "month_streak": {"threshold": 30, "current": streak}
            }

            return {
                "unlocked": achievements_list,
                "total_unlocked": len(achievements_list),
                "milestones": milestones
            }

        except Exception as e:
            logger.error(f"Error getting achievement progress: {str(e)}")
            raise

    async def get_comparative_stats(self, user_id: str, language: str) -> Dict:
        """Get user's performance compared to others"""
        try:
            # Get user's stats
            result = await self.db.execute(
                select(GamificationStats).where(GamificationStats.user_id == user_id)
            )
            user_stats = result.scalar_one_or_none()

            if not user_stats:
                return {
                    "user_rank": None,
                    "percentile": None,
                    "comparison": "No data available"
                }

            # Get total users for this language
            result = await self.db.execute(
                select(func.count(func.distinct(LearningPlan.user_id)))
                .where(LearningPlan.language == language)
            )
            total_users = result.scalar() or 1

            # Get users with higher XP
            result = await self.db.execute(
                select(func.count(GamificationStats.user_id))
                .where(GamificationStats.total_xp > user_stats.total_xp)
            )
            users_ahead = result.scalar() or 0

            user_rank = users_ahead + 1
            percentile = round(((total_users - users_ahead) / total_users) * 100, 1)

            return {
                "user_rank": user_rank,
                "total_users": total_users,
                "percentile": percentile,
                "user_xp": user_stats.total_xp,
                "comparison": f"Top {100 - percentile}% of learners"
            }

        except Exception as e:
            logger.error(f"Error getting comparative stats: {str(e)}")
            raise

    async def get_study_patterns(self, user_id: str) -> Dict:
        """Analyze study patterns and habits"""
        try:
            # Get activity by day of week
            result = await self.db.execute(
                select(
                    func.extract('dow', UserProgress.created_at).label('day_of_week'),
                    func.count(UserProgress.id).label('sessions'),
                    func.sum(UserProgress.time_spent).label('minutes')
                )
                .where(UserProgress.user_id == user_id)
                .group_by(func.extract('dow', UserProgress.created_at))
            )

            day_names = ['Sunday', 'Monday', 'Tuesday', 'Wednesday',
                        'Thursday', 'Friday', 'Saturday']
            by_day = {}
            for row in result:
                day_index = int(row.day_of_week)
                by_day[day_names[day_index]] = {
                    "sessions": row.sessions,
                    "minutes": row.minutes or 0
                }

            # Get activity by hour of day
            result = await self.db.execute(
                select(
                    func.extract('hour', UserProgress.created_at).label('hour'),
                    func.count(UserProgress.id).label('sessions')
                )
                .where(UserProgress.user_id == user_id)
                .group_by(func.extract('hour', UserProgress.created_at))
            )

            by_hour = {int(row.hour): row.sessions for row in result}

            # Determine peak time
            if by_hour:
                peak_hour = max(by_hour, key=by_hour.get)
                peak_label = self._hour_to_label(peak_hour)
            else:
                peak_label = "Not enough data"

            # Calculate average session length
            result = await self.db.execute(
                select(func.avg(UserProgress.time_spent))
                .where(
                    and_(
                        UserProgress.user_id == user_id,
                        UserProgress.time_spent.isnot(None)
                    )
                )
            )
            avg_session_length = result.scalar() or 0

            return {
                "by_day_of_week": by_day,
                "peak_study_time": peak_label,
                "average_session_minutes": round(avg_session_length, 1),
                "most_active_day": max(by_day, key=lambda k: by_day[k]['sessions']) if by_day else None
            }

        except Exception as e:
            logger.error(f"Error getting study patterns: {str(e)}")
            raise

    # Private helper methods

    async def _get_lessons_completed(self, user_id: str) -> int:
        """Get total lessons completed"""
        result = await self.db.execute(
            select(func.count(UserProgress.id)).where(
                and_(
                    UserProgress.user_id == user_id,
                    UserProgress.completed == True
                )
            )
        )
        return result.scalar() or 0

    async def _get_total_study_time(self, user_id: str) -> int:
        """Get total study time in minutes"""
        result = await self.db.execute(
            select(func.sum(UserProgress.time_spent)).where(
                UserProgress.user_id == user_id
            )
        )
        return result.scalar() or 0

    async def _get_average_score(self, user_id: str) -> float:
        """Get average score across all completed lessons"""
        result = await self.db.execute(
            select(func.avg(UserProgress.score)).where(
                and_(
                    UserProgress.user_id == user_id,
                    UserProgress.score.isnot(None)
                )
            )
        )
        return result.scalar() or 0.0

    async def _get_current_streak(self, user_id: str) -> int:
        """Calculate current learning streak in days"""
        today = datetime.utcnow().date()
        result = await self.db.execute(
            select(func.date(UserProgress.created_at))
            .where(UserProgress.user_id == user_id)
            .distinct()
            .order_by(desc(func.date(UserProgress.created_at)))
        )

        activity_dates = [row[0] for row in result.all()]

        if not activity_dates:
            return 0

        current_streak = 0
        check_date = today

        for activity_date in activity_dates:
            if activity_date == check_date or activity_date == check_date - timedelta(days=1):
                current_streak += 1
                check_date = activity_date - timedelta(days=1)
            else:
                break

        return current_streak

    async def _get_study_time_for_period(self, user_id: str, days: int) -> int:
        """Get study time for the last N days"""
        start_date = datetime.utcnow() - timedelta(days=days)
        result = await self.db.execute(
            select(func.sum(UserProgress.time_spent)).where(
                and_(
                    UserProgress.user_id == user_id,
                    UserProgress.created_at >= start_date
                )
            )
        )
        return result.scalar() or 0

    def _calculate_level(self, total_xp: int) -> int:
        """Calculate level based on total XP (100 XP per level)"""
        return (total_xp // 100) + 1

    def _xp_for_next_level(self, current_level: int) -> int:
        """Calculate XP required for next level"""
        return current_level * 100

    def _hour_to_label(self, hour: int) -> str:
        """Convert hour to readable label"""
        if 5 <= hour < 12:
            return f"Morning ({hour}:00)"
        elif 12 <= hour < 17:
            return f"Afternoon ({hour}:00)"
        elif 17 <= hour < 21:
            return f"Evening ({hour}:00)"
        else:
            return f"Night ({hour}:00)"
