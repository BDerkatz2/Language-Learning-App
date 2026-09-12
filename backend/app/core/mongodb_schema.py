"""
MongoDB Schema and Initialization
Collections for language-specific content and AI personalization
"""

from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import IndexModel, ASCENDING, DESCENDING, TEXT
from datetime import datetime
from typing import Dict, List
import asyncio


# MongoDB Collection Names
LANGUAGE_CONTENT_LIBRARY = "language_content_library"
USER_LEARNING_CONTEXT = "user_learning_context"
AI_GENERATED_LESSONS = "ai_generated_lessons"
TONE_PRACTICE_SESSIONS = "tone_practice_sessions"
CONVERSATION_TRANSCRIPTS = "conversation_transcripts"


async def init_mongodb_schema(mongo_db):
    """
    Initialize MongoDB collections with proper indexes
    Call this during application startup
    """

    # ===== LANGUAGE CONTENT LIBRARY =====
    # Stores exercises, dialogues, grammar rules per language
    await mongo_db[LANGUAGE_CONTENT_LIBRARY].create_indexes([
        IndexModel([("language_code", ASCENDING), ("content_type", ASCENDING)]),
        IndexModel([("language_code", ASCENDING), ("level", ASCENDING)]),
        IndexModel([("language_code", ASCENDING), ("topic", ASCENDING)]),
        IndexModel([("content_type", ASCENDING), ("level", ASCENDING)]),
        IndexModel([("quality_score", DESCENDING)]),
        IndexModel([("usage_count", DESCENDING)]),
        IndexModel([("ai_generated", ASCENDING)]),
        IndexModel([("tags", ASCENDING)]),  # For searching by tags
        IndexModel([("title", TEXT), ("content.dialogue", TEXT), ("content.vocabulary", TEXT)]),  # Full-text search
    ])

    # ===== USER LEARNING CONTEXT =====
    # Rich learner profiles for AI personalization
    await mongo_db[USER_LEARNING_CONTEXT].create_indexes([
        IndexModel([("user_id", ASCENDING), ("language_code", ASCENDING)], unique=True),
        IndexModel([("user_id", ASCENDING)]),
        IndexModel([("language_code", ASCENDING)]),
        IndexModel([("updated_at", DESCENDING)]),
        IndexModel([("learner_profile.learning_goals", ASCENDING)]),
    ])

    # ===== AI GENERATED LESSONS =====
    # Claude-generated personalized content
    await mongo_db[AI_GENERATED_LESSONS].create_indexes([
        IndexModel([("user_id", ASCENDING), ("language_code", ASCENDING)]),
        IndexModel([("user_id", ASCENDING), ("generated_at", DESCENDING)]),
        IndexModel([("language_code", ASCENDING), ("generated_at", DESCENDING)]),
        IndexModel([("completion_data.completed", ASCENDING)]),
        IndexModel([("completion_data.score", DESCENDING)]),
        IndexModel([("personalization_factors.addresses_weaknesses", ASCENDING)]),
        IndexModel([("lesson_plan.duration_minutes", ASCENDING)]),
    ])

    # ===== TONE PRACTICE SESSIONS =====
    # For tonal languages - audio recordings and analysis
    await mongo_db[TONE_PRACTICE_SESSIONS].create_indexes([
        IndexModel([("user_id", ASCENDING), ("language_code", ASCENDING)]),
        IndexModel([("language_code", ASCENDING), ("created_at", DESCENDING)]),
        IndexModel([("tone_accuracy_scores.overall", DESCENDING)]),
        IndexModel([("practice_type", ASCENDING)]),
        IndexModel([("created_at", DESCENDING)]),
    ])

    # ===== CONVERSATION TRANSCRIPTS =====
    # Full AI conversation logs with context
    await mongo_db[CONVERSATION_TRANSCRIPTS].create_indexes([
        IndexModel([("session_id", ASCENDING)]),
        IndexModel([("user_id", ASCENDING), ("language_code", ASCENDING)]),
        IndexModel([("user_id", ASCENDING), ("created_at", DESCENDING)]),
        IndexModel([("language_code", ASCENDING), ("created_at", DESCENDING)]),
        IndexModel([("conversation_metadata.topics_covered", ASCENDING)]),
        IndexModel([("created_at", DESCENDING)]),
    ])

    print("✅ MongoDB schema initialized with all indexes")


# ===== SCHEMA EXAMPLES / DOCUMENT TEMPLATES =====

def get_language_content_template() -> Dict:
    """Template for language content documents"""
    return {
        "language_code": "cmn",  # ISO 639-3 code
        "language_name": "Mandarin Chinese",
        "content_type": "dialogue",  # dialogue, grammar, vocabulary, exercise, story
        "level": "A2",  # CEFR level
        "topic": "ordering_food",
        "title": "At a Chinese Restaurant",

        "content": {
            "dialogue": [
                {
                    "speaker": "waiter",
                    "text": "欢迎光临！请问几位？",
                    "pinyin": "Huānyíng guānglín! Qǐngwèn jǐ wèi?",
                    "translation": "Welcome! How many people?",
                    "audio_url": "https://..."
                }
            ],
            "vocabulary": [
                {
                    "word": "欢迎",
                    "pinyin": "huānyíng",
                    "translation": "welcome",
                    "tone_pattern": [1, 2],  # For tonal languages
                    "audio_url": "https://..."
                }
            ],
            "grammar_points": [
                {
                    "title": "Measure words with 几",
                    "explanation": "...",
                    "examples": [...]
                }
            ],
            "cultural_notes": "In China, waiters typically ask about the number of guests..."
        },

        # For tonal languages
        "tone_data": {
            "tone_pairs": [
                {"character": "请", "pinyin": "qǐng", "tone": 3},
                {"character": "问", "pinyin": "wèn", "tone": 4}
            ],
            "minimal_pairs": [
                {"pair": ["妈 (mā)", "马 (mǎ)"], "tones": [1, 3], "audio_urls": [...]}
            ],
            "practice_sentences": [...]
        },

        "tags": ["restaurant", "food", "service", "formal"],
        "difficulty_score": 2.5,  # 1-5 scale
        "estimated_time_minutes": 15,

        "ai_generated": False,
        "quality_score": 4.5,  # Based on user feedback
        "usage_count": 1250,

        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }


def get_user_learning_context_template() -> Dict:
    """Template for user learning context (AI personalization)"""
    return {
        "user_id": "uuid-here",
        "language_code": "cmn",

        "learner_profile": {
            "native_language": "en",
            "learning_goals": ["travel", "business", "cultural_appreciation"],
            "interests": ["food", "technology", "history"],
            "learning_pace": "moderate",  # slow, moderate, fast
            "preferred_practice_time": "evening",
            "weekly_study_hours_goal": 5,

            # Detailed weaknesses for AI to address
            "pronunciation_issues": [
                {
                    "phoneme": "zh",
                    "accuracy": 0.65,
                    "last_practiced": datetime.utcnow(),
                    "improvement_rate": 0.05  # weekly improvement
                },
                {
                    "tone": "3rd_tone",
                    "accuracy": 0.72,
                    "common_mistakes": ["confusing_with_2nd_tone"]
                }
            ],

            "grammar_weaknesses": [
                {
                    "topic": "measure_words",
                    "mastery": 0.45,
                    "examples_needed": True,
                    "last_practiced": datetime.utcnow()
                },
                {
                    "topic": "aspect_markers",
                    "mastery": 0.60,
                    "confusion_areas": ["了 vs 过"]
                }
            ],

            "vocabulary_gaps": {
                "business_terms": 0.30,
                "food_vocabulary": 0.75,
                "technology_terms": 0.50
            },

            # Learning style preferences (for AI to adapt)
            "learning_style_preferences": {
                "visual": 0.8,
                "auditory": 0.9,
                "reading": 0.6,
                "writing": 0.5,
                "interactive": 0.9
            },

            "preferred_correction_style": "gentle",  # direct, gentle, suggestive
            "explanation_depth": "detailed",  # brief, moderate, detailed
            "cultural_context_interest": "high"  # low, medium, high
        },

        # Recent learning context (for AI continuity)
        "recent_lessons": [
            {
                "lesson_id": "...",
                "topic": "ordering_food",
                "completed_at": datetime.utcnow(),
                "score": 0.85
            }
        ],

        "current_topics": ["restaurant_conversation", "food_preferences"],
        "next_recommended_focus": ["making_reservations", "dietary_restrictions"],

        # AI conversation memory (key phrases user learned)
        "learned_phrases": [
            {
                "phrase": "我想预订一个桌子",
                "translation": "I want to reserve a table",
                "learned_at": datetime.utcnow(),
                "confidence": 0.8
            }
        ],

        # Feedback loop for AI improvement
        "ai_interaction_feedback": {
            "avg_satisfaction": 4.3,
            "most_helpful_features": ["pronunciation_correction", "grammar_explanations"],
            "improvement_areas": ["more_examples_needed"]
        },

        "updated_at": datetime.utcnow()
    }


def get_ai_generated_lesson_template() -> Dict:
    """Template for AI-generated personalized lessons"""
    return {
        "user_id": "uuid-here",
        "language_code": "cmn",
        "generated_at": datetime.utcnow(),
        "generation_trigger": "daily_lesson",  # daily_lesson, weakness_focused, user_request

        "lesson_plan": {
            "title": "Ordering at a Chinese Restaurant",
            "description": "Practice ordering food with focus on measure words",
            "duration_minutes": 20,
            "difficulty": "A2+",

            "exercises": [
                {
                    "exercise_id": "ex1",
                    "type": "dialogue_practice",
                    "instructions": "Complete the dialogue with the waiter",
                    "content": {
                        "scenario": "You're at a Chinese restaurant...",
                        "dialogue_template": [...],
                        "expected_responses": [...]
                    },
                    "ai_prompts": {
                        "system": "Act as a Chinese restaurant waiter...",
                        "context": "User struggles with measure words"
                    }
                },
                {
                    "exercise_id": "ex2",
                    "type": "tone_drill",
                    "focus_tones": [2, 3],
                    "sentences": [
                        {
                            "text": "请给我一杯茶",
                            "pinyin": "Qǐng gěi wǒ yì bēi chá",
                            "focus_words": ["请", "茶"]
                        }
                    ]
                },
                {
                    "exercise_id": "ex3",
                    "type": "vocabulary_quiz",
                    "words": [...],
                    "quiz_format": "multiple_choice"
                }
            ],

            "grammar_focus": ["measure_words", "polite_requests"],
            "vocabulary_focus": ["food_items", "restaurant_phrases"]
        },

        "personalization_factors": {
            "addresses_weaknesses": ["measure_words"],
            "matches_interests": ["food"],
            "difficulty_level": "A2+",
            "targets_pronunciation": ["3rd_tone"],
            "reinforces_recent_learning": True
        },

        "completion_data": {
            "completed": False,
            "started_at": None,
            "completed_at": None,
            "score": None,
            "time_spent_seconds": None,
            "exercise_scores": {},
            "user_feedback": None
        },

        "ai_model_used": "claude-sonnet-4",
        "tokens_used": 2500
    }


def get_tone_practice_session_template() -> Dict:
    """Template for tone practice sessions (tonal languages)"""
    return {
        "user_id": "uuid-here",
        "language_code": "cmn",
        "practice_type": "minimal_pairs",  # minimal_pairs, sentences, conversation

        "practice_items": [
            {
                "item_id": "mp1",
                "character": "妈",
                "pinyin": "mā",
                "tone": 1,
                "translation": "mother",
                "reference_audio_url": "https://...",
                "user_recording_url": "https://...",

                "analysis": {
                    "tone_detected": 1,
                    "tone_correct": True,
                    "pitch_contour": [220, 225, 223, 220],  # Hz values
                    "pitch_stability": 0.92,
                    "duration_ms": 450,
                    "confidence": 0.88
                }
            }
        ],

        "tone_accuracy_scores": {
            "tone_1": 0.85,
            "tone_2": 0.78,
            "tone_3": 0.65,  # Identified as weak
            "tone_4": 0.82,
            "overall": 0.77
        },

        "feedback_provided": {
            "strengths": ["Consistent 1st tone", "Good 4th tone drop"],
            "areas_to_improve": ["3rd tone dipping contour"],
            "specific_tips": ["Focus on the low dip in 3rd tone..."]
        },

        "session_duration_seconds": 600,
        "items_practiced": 12,
        "items_correct": 9,

        "created_at": datetime.utcnow()
    }


def get_conversation_transcript_template() -> Dict:
    """Template for AI conversation transcripts"""
    return {
        "session_id": "session-uuid",
        "user_id": "uuid-here",
        "language_code": "cmn",

        "conversation_type": "practice",  # practice, tutoring, correction, explanation

        "messages": [
            {
                "message_id": "msg1",
                "role": "user",
                "content": {
                    "text": "我想去超市",
                    "translation": "I want to go to the supermarket",
                    "audio_url": None
                },
                "timestamp": datetime.utcnow(),
                "metadata": {
                    "input_method": "typing",  # typing, voice, selection
                    "confidence_level": "high"
                }
            },
            {
                "message_id": "msg2",
                "role": "assistant",
                "content": {
                    "text": "很好！你可以说\"我想去超市买东西\"...",
                    "translation": "Good! You can say 'I want to go to the supermarket to buy things'...",
                    "audio_url": "https://...",
                    "alternatives": [...]
                },
                "timestamp": datetime.utcnow(),
                "metadata": {
                    "correction_made": False,
                    "grammar_point_introduced": "purpose_clauses",
                    "encouragement_given": True
                }
            }
        ],

        "conversation_metadata": {
            "total_messages": 2,
            "user_messages": 1,
            "ai_messages": 1,
            "topics_covered": ["shopping", "supermarket"],
            "grammar_points_practiced": ["purpose_clauses"],
            "vocabulary_introduced": ["买东西"],
            "corrections_count": 0,
            "encouragements_count": 1
        },

        "session_summary": {
            "duration_seconds": 300,
            "user_engagement_score": 0.85,
            "learning_outcomes": ["Practiced shopping vocabulary", "Learned purpose clauses"],
            "areas_for_next_session": ["More practice with 买 usage"]
        },

        "created_at": datetime.utcnow(),
        "ended_at": datetime.utcnow()
    }


# ===== INITIALIZATION FUNCTION =====

async def initialize_mongodb_collections(db):
    """
    Complete MongoDB initialization
    Call this function when setting up the database
    """
    await init_mongodb_schema(db)

    print(f"✅ Created collection: {LANGUAGE_CONTENT_LIBRARY}")
    print(f"✅ Created collection: {USER_LEARNING_CONTEXT}")
    print(f"✅ Created collection: {AI_GENERATED_LESSONS}")
    print(f"✅ Created collection: {TONE_PRACTICE_SESSIONS}")
    print(f"✅ Created collection: {CONVERSATION_TRANSCRIPTS}")

    return True


if __name__ == "__main__":
    # Test initialization
    import os

    async def test():
        mongo_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
        client = AsyncIOMotorClient(mongo_url)
        db = client["language_learning"]

        await initialize_mongodb_collections(db)
        print("\n✅ MongoDB schema setup complete!")

        # Print example documents
        print("\n📄 Example document templates available:")
        print("  - get_language_content_template()")
        print("  - get_user_learning_context_template()")
        print("  - get_ai_generated_lesson_template()")
        print("  - get_tone_practice_session_template()")
        print("  - get_conversation_transcript_template()")

    asyncio.run(test())
