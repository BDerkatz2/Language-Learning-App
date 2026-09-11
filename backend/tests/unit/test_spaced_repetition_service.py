"""Unit tests for SpacedRepetitionService"""
import pytest
from datetime import datetime, timedelta
from app.services.spaced_repetition_service import SpacedRepetitionService
from app.models.spaced_repetition import ReviewItem, ReviewResult


@pytest.mark.asyncio
class TestSpacedRepetitionService:
    """Test suite for SRS service"""

    async def test_metadata_survives_database_reload(self, db_session, test_user):
        service = SpacedRepetitionService(db_session)
        item = await service.add_item(
            test_user.id, "zh-CN", "word", "hello", "hello",
            metadata={"tone": 3, "source": "lesson"},
        )
        await db_session.refresh(item)
        assert item.item_metadata == {"tone": 3, "source": "lesson"}

    async def test_add_item(self, db_session, test_user):
        """Test adding a new review item"""
        service = SpacedRepetitionService(db_session)

        item = await service.add_item(
            user_id=test_user.id,
            language="zh-CN",
            item_type="word",
            content="你好",
            translation="Hello",
            context="Greeting phrase"
        )

        assert item.id is not None
        assert item.content == "你好"
        assert item.translation == "Hello"
        assert item.ease_factor == 2.5
        assert item.interval == 1
        assert item.review_count == 0

    async def test_record_review_correct(self, db_session, test_review_item):
        """Test recording a correct review (quality >= 3)"""
        service = SpacedRepetitionService(db_session)

        item = await service.record_review(
            item_id=test_review_item.id,
            user_id=test_review_item.user_id,
            quality=4,
            time_spent_seconds=10
        )

        assert item.review_count == 1
        assert item.consecutive_correct == 1
        assert item.consecutive_incorrect == 0
        assert item.interval == 1  # First correct

    async def test_record_review_incorrect(self, db_session, test_review_item):
        """Test recording an incorrect review (quality < 3)"""
        service = SpacedRepetitionService(db_session)

        item = await service.record_review(
            item_id=test_review_item.id,
            user_id=test_review_item.user_id,
            quality=1,
            time_spent_seconds=15
        )

        assert item.review_count == 1
        assert item.consecutive_correct == 0
        assert item.consecutive_incorrect == 1
        assert item.interval == 1  # Reset

    async def test_sm2_algorithm_progression(self, db_session, test_review_item):
        """Test SM-2 algorithm interval progression"""
        service = SpacedRepetitionService(db_session)

        # First review (quality 4)
        item = await service.record_review(
            test_review_item.id, test_review_item.user_id, 4, 10
        )
        assert item.interval == 1

        # Second review (quality 4)
        item = await service.record_review(
            test_review_item.id, test_review_item.user_id, 4, 8
        )
        assert item.interval == 6

        # Third review (quality 5)
        item = await service.record_review(
            test_review_item.id, test_review_item.user_id, 5, 5
        )
        assert item.interval == int(6 * item.ease_factor)
        assert item.ease_factor > 2.5  # Should increase with quality 5

    async def test_get_due_items(self, db_session, test_user):
        """Test retrieving due review items"""
        service = SpacedRepetitionService(db_session)

        # New items are scheduled tomorrow; explicitly make this one overdue.
        due_item = await service.add_item(
            test_user.id, "zh-CN", "word", "早上", "morning", None
        )

        due_item.next_review = datetime.utcnow() - timedelta(minutes=1)
        future_item = await service.add_item(
            test_user.id, "zh-CN", "word", "晚上", "evening", None
        )
        future_item.next_review = datetime.utcnow() + timedelta(days=5)
        await db_session.commit()

        # Get due items
        due_items = await service.get_due_items(test_user.id, limit=10)

        assert len(due_items) == 1
        assert due_items[0].content == "早上"

    async def test_optimize_schedule(self, db_session, test_user):
        """Test schedule optimization"""
        service = SpacedRepetitionService(db_session)

        # Create many items with same review date (overload)
        tomorrow = datetime.utcnow() + timedelta(days=1)
        for i in range(50):
            item = await service.add_item(
                test_user.id, "zh-CN", "word", f"word{i}", f"translation{i}", None
            )
            item.next_review = tomorrow

        await db_session.commit()

        # Optimize
        result = await service.optimize_schedule(
            user_id=test_user.id,
            daily_review_target=20
        )

        assert result["adjustments_made"] > 0
        assert result["overloaded_days"] > 0

    async def test_review_stats(self, db_session, test_user, test_review_item):
        """Test getting review statistics"""
        service = SpacedRepetitionService(db_session)

        # Record some reviews
        await service.record_review(test_review_item.id, test_user.id, 5, 10)
        await service.record_review(test_review_item.id, test_user.id, 4, 8)

        stats = await service.get_review_stats(test_user.id)

        assert stats["total_items"] >= 1
        assert stats["average_ease_factor"] > 0
        assert "retention_rate" in stats
