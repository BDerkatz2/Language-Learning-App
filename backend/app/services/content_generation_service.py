"""AI-powered content generation service for lessons and challenges"""
import asyncio
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from anthropic import Anthropic
from app.models.user import User
from app.models.lesson import Lesson, LessonDifficulty
from app.core.language_config import LanguageConfig


class ContentGenerationService:
    def __init__(self, db: AsyncSession, anthropic_api_key: str):
        self.db = db
        self.claude = Anthropic(api_key=anthropic_api_key)

    async def generate_daily_challenge(
        self,
        user_id: str,
        language: str,
        difficulty: str = "auto"
    ) -> Dict:
        """Generate personalized daily tone challenge"""

        # Get user stats for personalization
        user_stats = await self._get_user_stats(user_id, language)

        # Determine difficulty
        if difficulty == "auto":
            difficulty = self._calculate_adaptive_difficulty(user_stats)

        # Get language config
        lang_config = LanguageConfig.get_language_config(language)
        if lang_config is None:
            raise ValueError(f"Unsupported language: {language}")
        tone_system = lang_config["tone_system"]

        # Generate challenge with Claude
        prompt = self._build_challenge_prompt(
            language=language,
            difficulty=difficulty,
            tone_system=tone_system,
            user_stats=user_stats,
            weak_areas=user_stats.get("weak_tones", [])
        )

        response = self.claude.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2000,
            messages=[{
                "role": "user",
                "content": prompt
            }]
        )

        challenge_data = self._parse_challenge_response(response.content[0].text)

        # Add metadata
        challenge_data.update({
            "user_id": user_id,
            "language": language,
            "difficulty": difficulty,
            "generated_at": datetime.utcnow().isoformat(),
            "expires_at": (datetime.utcnow() + timedelta(hours=24)).isoformat(),
            "type": "daily_challenge"
        })

        return challenge_data

    async def generate_personalized_lesson(
        self,
        user_id: str,
        language: str,
        topic: Optional[str] = None,
        focus_skills: Optional[List[str]] = None
    ) -> Dict:
        """Generate adaptive lesson based on user progress"""

        # Get user's learning profile
        user_profile = await self._get_learning_profile(user_id, language)

        # Identify focus areas
        if not focus_skills:
            focus_skills = await self._identify_focus_areas(user_profile)

        # Get spaced repetition items due for review
        review_items = await self._get_due_reviews(user_id, language)

        # Build lesson prompt
        prompt = self._build_lesson_prompt(
            language=language,
            user_level=user_profile["level"],
            focus_skills=focus_skills,
            review_items=review_items,
            topic=topic,
            cultural_context=True
        )

        response = self.claude.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=4000,
            messages=[{
                "role": "user",
                "content": prompt
            }]
        )

        lesson_data = self._parse_lesson_response(response.content[0].text)

        # Integrate spaced repetition
        lesson_data["review_items"] = review_items
        lesson_data["user_id"] = user_id
        lesson_data["language"] = language
        lesson_data["generated_at"] = datetime.utcnow().isoformat()

        return lesson_data

    async def generate_practice_set(
        self,
        user_id: str,
        language: str,
        skill_type: str,  # "tone", "pronunciation", "vocabulary"
        count: int = 10
    ) -> List[Dict]:
        """Generate personalized practice exercises"""

        user_stats = await self._get_user_stats(user_id, language)

        # Get items due for review using spaced repetition
        srs_items = await self._get_srs_items(user_id, language, skill_type, count)

        if len(srs_items) < count:
            # Generate new items to fill the gap
            new_items_needed = count - len(srs_items)
            new_items = await self._generate_new_practice_items(
                language=language,
                skill_type=skill_type,
                difficulty=user_stats["current_level"],
                count=new_items_needed
            )
            srs_items.extend(new_items)

        return srs_items

    def _calculate_adaptive_difficulty(self, user_stats: Dict) -> str:
        """Calculate appropriate difficulty based on user performance"""

        accuracy = user_stats.get("recent_accuracy", 0.7)
        completion_rate = user_stats.get("completion_rate", 0.8)
        streak = user_stats.get("streak", 0)

        # Adaptive algorithm
        score = (accuracy * 0.5) + (completion_rate * 0.3) + (min(streak / 30, 1.0) * 0.2)

        if score >= 0.85:
            return "advanced"
        elif score >= 0.65:
            return "intermediate"
        elif score >= 0.45:
            return "beginner"
        else:
            return "novice"

    def _build_challenge_prompt(
        self,
        language: str,
        difficulty: str,
        tone_system: Dict,
        user_stats: Dict,
        weak_areas: List[str]
    ) -> str:
        """Build prompt for daily challenge generation"""

        return f"""Generate a daily tone challenge for {language} language learning.

Language Configuration:
- Tone System: {tone_system.type.value}
- Number of Tones: {tone_system.number_of_tones}
- Tone Patterns: {', '.join(tone_system.tone_patterns)}
- Difficulty Level: {difficulty}

User Profile:
- Recent Accuracy: {user_stats.get('recent_accuracy', 'N/A')}
- Weak Areas: {', '.join(weak_areas) if weak_areas else 'None identified'}

Challenge Requirements:
1. Create 5 tone identification exercises
2. Create 3 minimal pair discrimination exercises
3. Create 2 tone production exercises
4. Include cultural context and usage examples
5. Provide immediate feedback explanations
6. Focus on weak areas: {', '.join(weak_areas[:3]) if weak_areas else 'balanced coverage'}

Format the response as JSON with this structure:
{{
    "title": "Challenge title",
    "description": "Brief description",
    "exercises": [
        {{
            "type": "tone_identification",
            "word": "word in target language",
            "audio_text": "word for TTS generation",
            "correct_tone": "tone number/name",
            "options": ["option1", "option2", "option3", "option4"],
            "explanation": "Why this tone is correct",
            "cultural_note": "Optional cultural context"
        }}
    ],
    "learning_objectives": ["objective1", "objective2"],
    "estimated_time_minutes": 10
}}"""

    def _build_lesson_prompt(
        self,
        language: str,
        user_level: str,
        focus_skills: List[str],
        review_items: List[Dict],
        topic: Optional[str],
        cultural_context: bool
    ) -> str:
        """Build prompt for personalized lesson generation"""

        lang_config = LanguageConfig.get_language_config(language)

        if lang_config is None:
            raise ValueError(f"Unsupported language: {language}")

        topic_instruction = f"Topic: {topic}" if topic else "Choose an engaging, practical topic"
        review_instruction = ""
        if review_items:
            review_words = [item["content"] for item in review_items[:5]]
            review_instruction = f"\nIncorporate these review items: {', '.join(review_words)}"

        return f"""Generate a personalized {language} lesson.

Language: {lang_config['name']}
User Level: {user_level}
Focus Skills: {', '.join(focus_skills)}
{topic_instruction}
{review_instruction}

Lesson Requirements:
1. Include tone practice exercises
2. Add pronunciation drills
3. Provide vocabulary with tone markings
4. Include listening comprehension
5. Add speaking practice prompts
6. {'Include cultural context and real-world usage' if cultural_context else ''}

Structure the lesson with:
- Introduction and learning objectives
- Vocabulary list (10-15 words) with tones, pronunciation, examples
- Grammar point (if applicable)
- 3-5 listening exercises with audio text for TTS
- 3-5 speaking prompts
- 2-3 writing exercises
- Cultural notes and usage tips
- Practice exercises (15-20 questions)
- Summary and review

Format as JSON with clear sections for each component."""

    def _parse_challenge_response(self, response_text: str) -> Dict:
        """Parse Claude's response into structured challenge data"""
        import json

        # Extract JSON from response (Claude might wrap it in markdown)
        if "```json" in response_text:
            json_start = response_text.find("```json") + 7
            json_end = response_text.find("```", json_start)
            response_text = response_text[json_start:json_end].strip()
        elif "```" in response_text:
            json_start = response_text.find("```") + 3
            json_end = response_text.find("```", json_start)
            response_text = response_text[json_start:json_end].strip()

        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            # Fallback: return structured error
            return {
                "title": "Daily Challenge",
                "description": "Challenge generation failed",
                "exercises": [],
                "error": "Failed to parse response"
            }

    def _parse_lesson_response(self, response_text: str) -> Dict:
        """Parse Claude's response into structured lesson data"""
        import json

        # Extract JSON (same logic as challenge parsing)
        if "```json" in response_text:
            json_start = response_text.find("```json") + 7
            json_end = response_text.find("```", json_start)
            response_text = response_text[json_start:json_end].strip()
        elif "```" in response_text:
            json_start = response_text.find("```") + 3
            json_end = response_text.find("```", json_start)
            response_text = response_text[json_start:json_end].strip()

        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            return {
                "title": "Lesson",
                "content": response_text,
                "error": "Failed to parse structured response"
            }

    async def _get_user_stats(self, user_id: str, language: str) -> Dict:
        """Get user's learning statistics"""
        # TODO: Query actual user progress data
        return {
            "recent_accuracy": 0.75,
            "completion_rate": 0.85,
            "streak": 7,
            "current_level": "intermediate",
            "weak_tones": ["tone3", "tone4"],
            "lessons_completed": 45,
            "total_practice_time": 2700  # minutes
        }

    async def _get_learning_profile(self, user_id: str, language: str) -> Dict:
        """Get comprehensive learning profile"""
        return {
            "level": "intermediate",
            "strengths": ["vocabulary", "reading"],
            "weaknesses": ["tone_discrimination", "speaking"],
            "preferred_learning_style": "visual",
            "session_duration_preference": 15  # minutes
        }

    async def _identify_focus_areas(self, user_profile: Dict) -> List[str]:
        """Identify skills that need focus"""
        weaknesses = user_profile.get("weaknesses", [])
        return weaknesses[:3] if weaknesses else ["tone", "pronunciation", "vocabulary"]

    async def _get_due_reviews(self, user_id: str, language: str) -> List[Dict]:
        """Get items due for spaced repetition review"""
        # TODO: Implement actual SRS query
        return []

    async def _get_srs_items(
        self,
        user_id: str,
        language: str,
        skill_type: str,
        count: int
    ) -> List[Dict]:
        """Get spaced repetition items for practice"""
        # TODO: Implement actual SRS algorithm
        return []

    async def _generate_new_practice_items(
        self,
        language: str,
        skill_type: str,
        difficulty: str,
        count: int
    ) -> List[Dict]:
        """Generate new practice items"""

        prompt = f"""Generate {count} {skill_type} practice exercises for {language}.
Difficulty: {difficulty}

Format as JSON array of exercises with clear questions, answers, and explanations."""

        response = self.claude.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        )

        return self._parse_challenge_response(response.content[0].text).get("exercises", [])
