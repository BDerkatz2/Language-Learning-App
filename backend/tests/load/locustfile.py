"""Load testing with Locust"""
from locust import HttpUser, task, between
import random


class LanguageLearningUser(HttpUser):
    """Simulate language learning app user behavior"""

    wait_time = between(1, 5)

    def on_start(self):
        """Login and setup"""
        # Login
        response = self.client.post("/api/v1/auth/login", json={
            "email": f"user{random.randint(1, 1000)}@test.com",
            "password": "testpass123"
        })

        if response.status_code == 200:
            self.token = response.json().get("access_token")
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            self.headers = {}

    @task(5)
    def get_daily_challenge(self):
        """Get today's challenge (most common action)"""
        languages = ["zh-CN", "ja-JP", "ko-KR", "vi-VN"]
        lang = random.choice(languages)

        self.client.get(
            f"/api/v1/content-gen/challenge/today?language={lang}",
            headers=self.headers,
            name="/challenge/today"
        )

    @task(3)
    def get_due_reviews(self):
        """Get items due for review"""
        self.client.get(
            "/api/v1/content-gen/srs/due?limit=20",
            headers=self.headers,
            name="/srs/due"
        )

    @task(2)
    def record_review(self):
        """Record a review (simulate user answering)"""
        self.client.post(
            "/api/v1/content-gen/srs/review",
            headers=self.headers,
            json={
                "item_id": "test-item-id",
                "quality": random.randint(3, 5),
                "time_spent_seconds": random.randint(5, 30)
            },
            name="/srs/review"
        )

    @task(2)
    def get_analytics_overview(self):
        """Get user analytics"""
        self.client.get(
            "/api/v1/analytics/overview",
            headers=self.headers,
            name="/analytics/overview"
        )

    @task(1)
    def generate_lesson(self):
        """Generate personalized lesson"""
        languages = ["zh-CN", "ja-JP", "ko-KR"]
        topics = ["Greetings", "Food", "Travel", "Business"]

        self.client.post(
            "/api/v1/content-gen/lesson/generate",
            headers=self.headers,
            json={
                "language": random.choice(languages),
                "topic": random.choice(topics),
                "focus_skills": ["tone", "pronunciation"]
            },
            name="/lesson/generate"
        )

    @task(1)
    def get_srs_stats(self):
        """Get SRS statistics"""
        self.client.get(
            "/api/v1/content-gen/srs/stats",
            headers=self.headers,
            name="/srs/stats"
        )

    @task(1)
    def speech_recognize(self):
        """Speech recognition endpoint"""
        self.client.post(
            "/api/v1/speech/recognize",
            headers=self.headers,
            files={"audio": ("audio.wav", b"fake_audio_data")},
            data={"language": "zh-CN"},
            name="/speech/recognize"
        )


class StressTestUser(HttpUser):
    """Heavy load stress testing"""

    wait_time = between(0.1, 0.5)

    @task
    def rapid_fire_requests(self):
        """Rapid sequential requests"""
        endpoints = [
            "/api/v1/analytics/overview",
            "/api/v1/content-gen/srs/due",
            "/api/v1/content-gen/srs/stats",
        ]

        for endpoint in endpoints:
            self.client.get(endpoint, headers={"Authorization": "Bearer test"})
