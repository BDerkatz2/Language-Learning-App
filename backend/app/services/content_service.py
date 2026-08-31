"""Content service - manage lessons, vocabulary, and learning materials"""

from typing import Optional, Dict, List
import logging
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.services.claude_service import ClaudeService
from app.core.database import get_mongo_db

logger = logging.getLogger(__name__)


class ContentService:
    def __init__(self, mongo_db: AsyncIOMotorDatabase = None):
        self.db = mongo_db or get_mongo_db()
        self.claude_service = ClaudeService()

    async def generate_lesson(
        self,
        language: str,
        level: str,
        topic: str,
        lesson_type: str = "comprehensive"
    ) -> Dict:
        """Generate a new lesson using Claude"""
        try:
            lesson_types = {
                "vocabulary": "Focus on vocabulary acquisition with context and examples",
                "grammar": "Focus on grammar rules with clear explanations and exercises",
                "conversation": "Focus on practical conversation skills and dialogues",
                "comprehensive": "Balanced lesson covering vocabulary, grammar, and usage"
            }
            
            prompt = f"""Create a {level} level {language} lesson on the topic: {topic}

{lesson_types.get(lesson_type, lesson_types['comprehensive'])}

Structure the lesson with:
1. Learning objectives (2-3 clear goals)
2. Key vocabulary (10-15 words with translations and example sentences)
3. Grammar points (if applicable, with clear explanations)
4. Example dialogues or texts (realistic and practical)
5. Practice exercises (5-10 questions of varying difficulty)
6. Cultural notes (relevant cultural context)
7. Tips for native-like usage

Make the content engaging and practical for real-world use.
Use colloquial language where appropriate.

Format as JSON with this structure:
{{
    "title": "lesson title",
    "level": "{level}",
    "topic": "{topic}",
    "estimated_time": "minutes",
    "objectives": [],
    "vocabulary": [],
    "grammar": [],
    "content": [],
    "exercises": [],
    "cultural_notes": [],
    "tips": []
}}"""

            response = await self.claude_service.generate_response(
                prompt=prompt,
                system_prompt="You are an expert language teacher creating engaging lessons.",
                max_tokens=4096
            )
            
            # Save lesson to MongoDB
            lesson_doc = {
                "language": language,
                "level": level,
                "topic": topic,
                "lesson_type": lesson_type,
                "content": response,
                "created_at": "now",
                "status": "active"
            }
            
            result = await self.db.lessons.insert_one(lesson_doc)
            lesson_id = str(result.inserted_id)
            
            return {
                "success": True,
                "lesson_id": lesson_id,
                "lesson": response
            }
            
        except Exception as e:
            logger.error(f"Error generating lesson: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def get_lesson(
        self,
        lesson_id: str
    ) -> Dict:
        """Get a specific lesson by ID"""
        try:
            from bson import ObjectId
            
            lesson = await self.db.lessons.find_one({"_id": ObjectId(lesson_id)})
            
            if not lesson:
                return {
                    "success": False,
                    "error": "Lesson not found"
                }
            
            lesson["_id"] = str(lesson["_id"])
            
            return {
                "success": True,
                "lesson": lesson
            }
            
        except Exception as e:
            logger.error(f"Error getting lesson: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def search_lessons(
        self,
        language: Optional[str] = None,
        level: Optional[str] = None,
        topic: Optional[str] = None,
        limit: int = 20
    ) -> Dict:
        """Search for lessons with filters"""
        try:
            query = {}
            
            if language:
                query["language"] = language
            if level:
                query["level"] = level
            if topic:
                query["topic"] = {"$regex": topic, "$options": "i"}
            
            cursor = self.db.lessons.find(query).limit(limit)
            lessons = await cursor.to_list(length=limit)
            
            # Convert ObjectId to string
            for lesson in lessons:
                lesson["_id"] = str(lesson["_id"])
            
            return {
                "success": True,
                "lessons": lessons,
                "count": len(lessons)
            }
            
        except Exception as e:
            logger.error(f"Error searching lessons: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def generate_vocabulary_set(
        self,
        language: str,
        topic: str,
        count: int = 20
    ) -> Dict:
        """Generate a vocabulary set for a specific topic"""
        try:
            prompt = f"""Create a vocabulary set for {language} on the topic: {topic}

Generate {count} essential words/phrases with:
1. The word/phrase in {language}
2. Pronunciation guide (if applicable)
3. English translation
4. Part of speech
5. Example sentence in {language}
6. Example sentence translation
7. Common collocations or related phrases
8. Usage notes (formal/informal, when to use)

Focus on practical, frequently-used vocabulary.

Format as JSON array."""

            response = await self.claude_service.generate_response(
                prompt=prompt,
                system_prompt="You are a vocabulary expert creating practical word lists.",
                max_tokens=3000
            )
            
            # Save to MongoDB
            vocab_doc = {
                "language": language,
                "topic": topic,
                "count": count,
                "vocabulary": response,
                "created_at": "now"
            }
            
            result = await self.db.vocabulary_sets.insert_one(vocab_doc)
            
            return {
                "success": True,
                "set_id": str(result.inserted_id),
                "vocabulary": response
            }
            
        except Exception as e:
            logger.error(f"Error generating vocabulary set: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def generate_practice_exercises(
        self,
        language: str,
        level: str,
        focus: str,
        count: int = 10
    ) -> Dict:
        """Generate practice exercises"""
        try:
            exercise_types = {
                "multiple_choice": "Multiple choice questions",
                "fill_blank": "Fill in the blank exercises",
                "translation": "Translation exercises",
                "matching": "Matching exercises",
                "listening": "Listening comprehension questions",
                "writing": "Writing prompts"
            }
            
            prompt = f"""Create {count} {level} level {language} practice exercises.
Focus area: {focus}
Type: {exercise_types.get(focus, 'Mixed exercises')}

For each exercise provide:
1. Question/prompt
2. Options (if applicable)
3. Correct answer
4. Explanation
5. Difficulty level (easy/medium/hard)

Make exercises practical and relevant to real-world usage.

Format as JSON array."""

            response = await self.claude_service.generate_response(
                prompt=prompt,
                system_prompt="You are creating engaging language practice exercises.",
                max_tokens=2048
            )
            
            return {
                "success": True,
                "exercises": response,
                "count": count,
                "focus": focus
            }
            
        except Exception as e:
            logger.error(f"Error generating exercises: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def get_daily_challenge(
        self,
        language: str,
        level: str
    ) -> Dict:
        """Get or generate a daily challenge"""
        try:
            from datetime import datetime
            today = datetime.utcnow().date().isoformat()
            
            # Check if challenge exists for today
            challenge = await self.db.daily_challenges.find_one({
                "language": language,
                "level": level,
                "date": today
            })
            
            if challenge:
                challenge["_id"] = str(challenge["_id"])
                return {
                    "success": True,
                    "challenge": challenge
                }
            
            # Generate new challenge
            prompt = f"""Create a fun daily challenge for {level} level {language} learners.

The challenge should be:
1. Completable in 5-10 minutes
2. Engaging and practical
3. Include a mix of skills (vocabulary, grammar, comprehension)
4. Have clear success criteria

Include:
- Challenge title and description
- Tasks to complete (3-5 tasks)
- Bonus objectives
- XP rewards
- Tips for success

Format as JSON."""

            response = await self.claude_service.generate_response(
                prompt=prompt,
                system_prompt="You are creating an engaging daily language challenge."
            )
            
            # Save challenge
            challenge_doc = {
                "language": language,
                "level": level,
                "date": today,
                "content": response,
                "created_at": "now"
            }
            
            result = await self.db.daily_challenges.insert_one(challenge_doc)
            challenge_doc["_id"] = str(result.inserted_id)
            
            return {
                "success": True,
                "challenge": challenge_doc
            }
            
        except Exception as e:
            logger.error(f"Error getting daily challenge: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
