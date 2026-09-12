"""Unit tests for ContentGenerationService"""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from app.services.content_generation_service import ContentGenerationService


@pytest.mark.asyncio
class TestContentGenerationService:
    """Test suite for content generation service"""

    async def test_generate_daily_challenge(self, db_session, test_user):
        """Test daily challenge generation"""
        with patch('app.services.content_generation_service.Anthropic') as mock_anthropic:
            # Mock Claude response
            mock_response = Mock()
            mock_response.content = [Mock(text='{"title": "Daily Challenge", "exercises": []}')]
            mock_anthropic.return_value.messages.create.return_value = mock_response

            service = ContentGenerationService(db_session, "test-key")

            challenge = await service.generate_daily_challenge(
                user_id=test_user.id,
                language="zh-CN",
                difficulty="intermediate"
            )

            assert challenge["title"] == "Daily Challenge"
            assert "exercises" in challenge
            assert challenge["user_id"] == test_user.id

    async def test_calculate_adaptive_difficulty(self, db_session):
        """Test adaptive difficulty calculation"""
        service = ContentGenerationService(db_session, "test-key")

        # High performance
        high_stats = {
            "recent_accuracy": 0.9,
            "completion_rate": 0.95,
            "streak": 30
        }
        assert service._calculate_adaptive_difficulty(high_stats) == "advanced"

        # Low performance
        low_stats = {
            "recent_accuracy": 0.4,
            "completion_rate": 0.5,
            "streak": 0
        }
        assert service._calculate_adaptive_difficulty(low_stats) == "novice"

    async def test_generate_personalized_lesson(self, db_session, test_user):
        """Test personalized lesson generation"""
        with patch('app.services.content_generation_service.Anthropic') as mock_anthropic:
            mock_response = Mock()
            mock_response.content = [Mock(text='{"title": "Lesson", "vocabulary": []}')]
            mock_anthropic.return_value.messages.create.return_value = mock_response

            service = ContentGenerationService(db_session, "test-key")

            lesson = await service.generate_personalized_lesson(
                user_id=test_user.id,
                language="zh-CN",
                topic="Greetings",
                focus_skills=["tone", "pronunciation"]
            )

            assert "title" in lesson
            assert lesson["user_id"] == test_user.id

    async def test_parse_challenge_response_json(self, db_session):
        """Test parsing JSON from Claude response"""
        service = ContentGenerationService(db_session, "test-key")

        response_text = '''```json
{
    "title": "Test Challenge",
    "exercises": [{"type": "tone"}]
}
```'''

        result = service._parse_challenge_response(response_text)

        assert result["title"] == "Test Challenge"
        assert len(result["exercises"]) == 1

    async def test_parse_challenge_response_invalid(self, db_session):
        """Test parsing invalid JSON"""
        service = ContentGenerationService(db_session, "test-key")

        result = service._parse_challenge_response("invalid json {")

        assert "error" in result
        assert result["error"] == "Failed to parse response"
