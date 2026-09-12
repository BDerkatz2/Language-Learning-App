"""Integration tests for content generation endpoints"""
import pytest
from unittest.mock import Mock
from httpx import AsyncClient


@pytest.fixture(autouse=True)
def mock_content_provider(monkeypatch):
    """Exercise API/database integration without making paid provider calls."""
    client = Mock()
    client.messages.create.return_value.content = [Mock(
        text='{"title":"Practice","description":"Test content","exercises":[],"vocabulary":[]}'
    )]
    monkeypatch.setattr(
        "app.services.content_generation_service.Anthropic", lambda **kwargs: client
    )
    return client


@pytest.mark.asyncio
class TestContentGenerationEndpoints:
    """Integration tests for /content-gen endpoints"""

    async def test_generate_daily_challenge(self, async_client: AsyncClient, auth_headers):
        """Test POST /content-gen/challenge/daily"""
        response = await async_client.post(
            "/api/v1/content-gen/challenge/daily",
            headers=auth_headers,
            json={"language": "zh-CN", "difficulty": "intermediate"}
        )

        assert response.status_code == 200
        data = response.json()
        assert "challenge_id" in data
        assert "data" in data

    async def test_get_today_challenge(self, async_client: AsyncClient, auth_headers, mock_content_provider):
        """Test GET /content-gen/challenge/today"""
        response = await async_client.get(
            "/api/v1/content-gen/challenge/today?language=zh-CN",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "challenge_id" in data
        assert "data" in data

        again = await async_client.get(
            "/api/v1/content-gen/challenge/today?language=zh-CN",
            headers=auth_headers,
        )
        assert again.status_code == 200
        assert again.json()["challenge_id"] == data["challenge_id"]
        mock_content_provider.messages.create.assert_called_once()

    async def test_generate_lesson(self, async_client: AsyncClient, auth_headers):
        """Test POST /content-gen/lesson/generate"""
        response = await async_client.post(
            "/api/v1/content-gen/lesson/generate",
            headers=auth_headers,
            json={
                "language": "zh-CN",
                "topic": "Greetings",
                "focus_skills": ["tone", "pronunciation"]
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert "lesson_id" in data

    async def test_get_due_reviews(self, async_client: AsyncClient, auth_headers):
        """Test GET /content-gen/srs/due"""
        response = await async_client.get(
            "/api/v1/content-gen/srs/due?limit=10",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "count" in data

    async def test_record_review(self, async_client: AsyncClient, auth_headers, test_review_item):
        """Test POST /content-gen/srs/review"""
        response = await async_client.post(
            "/api/v1/content-gen/srs/review",
            headers=auth_headers,
            json={
                "item_id": test_review_item.id,
                "quality": 4,
                "time_spent_seconds": 10
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert "next_review" in data
        assert "interval_days" in data

    async def test_add_review_item(self, async_client: AsyncClient, auth_headers):
        """Test POST /content-gen/srs/add"""
        response = await async_client.post(
            "/api/v1/content-gen/srs/add",
            headers=auth_headers,
            json={
                "language": "zh-CN",
                "item_type": "word",
                "content": "谢谢",
                "translation": "Thank you"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert "item_id" in data

    async def test_get_srs_stats(self, async_client: AsyncClient, auth_headers):
        """Test GET /content-gen/srs/stats"""
        response = await async_client.get(
            "/api/v1/content-gen/srs/stats",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "total_items" in data
        assert "retention_rate" in data

    async def test_unauthorized_access(self, async_client: AsyncClient):
        """Test endpoints require authentication"""
        response = await async_client.get(
            "/api/v1/content-gen/srs/due"
        )

        assert response.status_code == 401
