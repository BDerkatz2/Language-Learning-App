"""Spaced Repetition System (SRS) for optimal learning retention"""
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from app.models.spaced_repetition import ReviewItem, ReviewResult


class SpacedRepetitionService:
    """
    Implements SM-2 (SuperMemo 2) algorithm for spaced repetition
    """

    # SM-2 intervals (in days)
    INITIAL_INTERVAL = 1
    SECOND_INTERVAL = 6

    # Ease factor bounds
    MIN_EASE_FACTOR = 1.3
    DEFAULT_EASE_FACTOR = 2.5

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_due_items(
        self,
        user_id: str,
        language: Optional[str] = None,
        limit: int = 20
    ) -> List[ReviewItem]:
        """Get items due for review"""

        query = select(ReviewItem).where(
            and_(
                ReviewItem.user_id == user_id,
                ReviewItem.next_review <= datetime.utcnow()
            )
        )

        if language:
            query = query.where(ReviewItem.language == language)

        query = query.order_by(ReviewItem.next_review.asc()).limit(limit)

        result = await self.db.execute(query)
        return result.scalars().all()

    async def record_review(
        self,
        item_id: str,
        user_id: str,
        quality: int,  # 0-5 scale
        time_spent_seconds: int
    ) -> ReviewItem:
        """
        Record a review and update the item's schedule

        Quality scale:
        5 - Perfect response
        4 - Correct after hesitation
        3 - Correct with difficulty
        2 - Incorrect but remembered
        1 - Incorrect, barely remembered
        0 - Complete blackout
        """

        # Get item
        result = await self.db.execute(
            select(ReviewItem).where(
                and_(
                    ReviewItem.id == item_id,
                    ReviewItem.user_id == user_id
                )
            )
        )
        item = result.scalar_one_or_none()

        if not item:
            raise ValueError("Review item not found")

        # Update statistics
        item.review_count += 1
        item.last_review = datetime.utcnow()

        # Calculate new interval using SM-2 algorithm
        if quality >= 3:
            # Correct response
            item.consecutive_correct += 1
            item.consecutive_incorrect = 0

            if item.consecutive_correct == 1:
                item.interval = self.INITIAL_INTERVAL
            elif item.consecutive_correct == 2:
                item.interval = self.SECOND_INTERVAL
            else:
                item.interval = int(item.interval * item.ease_factor)

            # Update ease factor
            item.ease_factor = item.ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
            item.ease_factor = max(self.MIN_EASE_FACTOR, item.ease_factor)

        else:
            # Incorrect response - reset
            item.consecutive_incorrect += 1
            item.consecutive_correct = 0
            item.interval = self.INITIAL_INTERVAL
            item.ease_factor = max(self.MIN_EASE_FACTOR, item.ease_factor - 0.2)

        # Set next review date
        item.next_review = datetime.utcnow() + timedelta(days=item.interval)

        # Record result
        review_result = ReviewResult(
            review_item_id=item_id,
            user_id=user_id,
            quality=quality,
            time_spent_seconds=time_spent_seconds,
            reviewed_at=datetime.utcnow(),
            interval_after=item.interval,
            ease_factor_after=item.ease_factor
        )
        self.db.add(review_result)

        await self.db.commit()
        await self.db.refresh(item)

        return item

    async def add_item(
        self,
        user_id: str,
        language: str,
        item_type: str,  # "word", "phrase", "tone", "grammar"
        content: str,
        translation: str,
        context: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> ReviewItem:
        """Add a new item to the spaced repetition system"""

        item = ReviewItem(
            user_id=user_id,
            language=language,
            item_type=item_type,
            content=content,
            translation=translation,
            context=context,
            item_metadata=metadata or {},
            ease_factor=self.DEFAULT_EASE_FACTOR,
            interval=self.INITIAL_INTERVAL,
            next_review=datetime.utcnow() + timedelta(days=self.INITIAL_INTERVAL),
            consecutive_correct=0,
            consecutive_incorrect=0,
            review_count=0
        )

        self.db.add(item)
        await self.db.commit()
        await self.db.refresh(item)

        return item

    async def get_review_stats(self, user_id: str, language: Optional[str] = None) -> Dict:
        """Get user's review statistics"""

        query = select(ReviewItem).where(ReviewItem.user_id == user_id)
        if language:
            query = query.where(ReviewItem.language == language)

        result = await self.db.execute(query)
        items = result.scalars().all()

        now = datetime.utcnow()

        return {
            "total_items": len(items),
            "due_now": len([i for i in items if i.next_review <= now]),
            "due_today": len([i for i in items if i.next_review.date() == now.date()]),
            "mastered": len([i for i in items if i.consecutive_correct >= 5]),
            "learning": len([i for i in items if 0 < i.consecutive_correct < 5]),
            "new": len([i for i in items if i.review_count == 0]),
            "average_ease_factor": sum(i.ease_factor for i in items) / len(items) if items else 0,
            "retention_rate": self._calculate_retention_rate(items)
        }

    def _calculate_retention_rate(self, items: List[ReviewItem]) -> float:
        """Calculate overall retention rate"""
        if not items:
            return 0.0

        total_reviews = sum(i.review_count for i in items)
        if total_reviews == 0:
            return 0.0

        # Estimate successful reviews (quality >= 3)
        # This is approximate - would need ReviewResult table for exact calculation
        successful = sum(
            i.review_count * (i.consecutive_correct / max(i.review_count, 1))
            for i in items
        )

        return successful / total_reviews if total_reviews > 0 else 0.0

    async def optimize_schedule(self, user_id: str, daily_review_target: int = 20) -> Dict:
        """
        Optimize review schedule to maintain target daily reviews
        Adjusts intervals to spread out reviews evenly
        """

        result = await self.db.execute(
            select(ReviewItem).where(ReviewItem.user_id == user_id)
        )
        items = result.scalars().all()

        # Calculate reviews per day for next 30 days
        daily_counts = {}
        for i in range(30):
            date = (datetime.utcnow() + timedelta(days=i)).date()
            daily_counts[date] = 0

        for item in items:
            if item.next_review.date() in daily_counts:
                daily_counts[item.next_review.date()] += 1

        # Identify overloaded days
        overloaded_days = [
            date for date, count in daily_counts.items()
            if count > daily_review_target * 1.5
        ]

        # Shift items from overloaded days
        adjustments_made = 0
        for item in items:
            if item.next_review.date() in overloaded_days:
                # Find a lighter day nearby
                for offset in range(-3, 4):
                    if offset == 0:
                        continue
                    new_date = item.next_review.date() + timedelta(days=offset)
                    if new_date in daily_counts and daily_counts[new_date] < daily_review_target:
                        item.next_review = datetime.combine(
                            new_date,
                            item.next_review.time()
                        )
                        daily_counts[item.next_review.date()] -= 1
                        daily_counts[new_date] += 1
                        adjustments_made += 1
                        break

        if adjustments_made > 0:
            await self.db.commit()

        return {
            "adjustments_made": adjustments_made,
            "overloaded_days": len(overloaded_days),
            "daily_distribution": daily_counts
        }

    async def get_upcoming_reviews(
        self,
        user_id: str,
        days: int = 7
    ) -> Dict[str, int]:
        """Get count of reviews for upcoming days"""

        result = await self.db.execute(
            select(ReviewItem).where(
                and_(
                    ReviewItem.user_id == user_id,
                    ReviewItem.next_review <= datetime.utcnow() + timedelta(days=days)
                )
            )
        )
        items = result.scalars().all()

        daily_counts = {}
        for i in range(days + 1):
            date = (datetime.utcnow() + timedelta(days=i)).date()
            daily_counts[date.isoformat()] = 0

        for item in items:
            date_key = item.next_review.date().isoformat()
            if date_key in daily_counts:
                daily_counts[date_key] += 1

        return daily_counts
