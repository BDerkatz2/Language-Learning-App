"""
OpenAPI documentation configuration and examples
"""

from typing import Dict, Any

# API Tags with descriptions
tags_metadata = [
    {
        "name": "health",
        "description": "Health check endpoints for monitoring service status",
    },
    {
        "name": "auth",
        "description": "Authentication and authorization endpoints for user management",
    },
    {
        "name": "speech",
        "description": "Speech recognition, pronunciation analysis, and tone detection",
    },
    {
        "name": "tone",
        "description": "Advanced tone analysis and visualization for tonal languages",
    },
    {
        "name": "writing",
        "description": "Writing practice, correction, and feedback",
    },
    {
        "name": "lessons",
        "description": "Structured language lessons and learning content",
    },
    {
        "name": "learning-plans",
        "description": "Personalized learning plans and progress tracking",
    },
    {
        "name": "gamification",
        "description": "Points, achievements, streaks, and leaderboards",
    },
    {
        "name": "challenges",
        "description": "Daily challenges and practice exercises",
    },
    {
        "name": "content",
        "description": "Learning content management",
    },
    {
        "name": "content-generation",
        "description": "AI-powered content generation using Claude",
    },
    {
        "name": "audio-library",
        "description": "Native speaker audio recordings library",
    },
    {
        "name": "analytics",
        "description": "User analytics and progress tracking",
    },
    {
        "name": "social",
        "description": "Social features, friends, and language exchange",
    },
    {
        "name": "users",
        "description": "User profile management",
    },
]

# Common response examples
responses_401_unauthorized = {
    "description": "Authentication failed",
    "content": {
        "application/json": {
            "example": {
                "detail": "Could not validate credentials"
            }
        }
    }
}

responses_403_forbidden = {
    "description": "Insufficient permissions",
    "content": {
        "application/json": {
            "example": {
                "detail": "Not enough permissions"
            }
        }
    }
}

responses_404_not_found = {
    "description": "Resource not found",
    "content": {
        "application/json": {
            "example": {
                "detail": "Resource not found"
            }
        }
    }
}

responses_422_validation_error = {
    "description": "Validation error",
    "content": {
        "application/json": {
            "example": {
                "detail": [
                    {
                        "loc": ["body", "email"],
                        "msg": "field required",
                        "type": "value_error.missing"
                    }
                ]
            }
        }
    }
}

responses_500_server_error = {
    "description": "Internal server error",
    "content": {
        "application/json": {
            "example": {
                "detail": "Internal server error"
            }
        }
    }
}

# Request/Response Examples for Auth
auth_examples = {
    "register_request": {
        "email": "user@example.com",
        "password": "SecurePassword123!",
        "full_name": "John Doe",
        "native_language": "en",
        "target_languages": ["es", "fr"]
    },
    "register_response": {
        "id": "123e4567-e89b-12d3-a456-426614174000",
        "email": "user@example.com",
        "full_name": "John Doe",
        "native_language": "en",
        "target_languages": ["es", "fr"],
        "is_active": True,
        "created_at": "2024-01-15T10:30:00Z"
    },
    "login_response": {
        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "token_type": "bearer",
        "expires_in": 1800
    }
}

# Request/Response Examples for Speech
speech_examples = {
    "analyze_response": {
        "pronunciation_score": 87.5,
        "accuracy_score": 92.0,
        "fluency_score": 85.3,
        "completeness_score": 90.0,
        "overall_score": 88.7,
        "detected_text": "Hello, how are you today?",
        "expected_text": "Hello, how are you today?",
        "word_errors": [
            {
                "word": "are",
                "error_type": "pronunciation",
                "severity": "minor",
                "suggestion": "Focus on the 'r' sound"
            }
        ],
        "feedback": {
            "strengths": ["Clear pronunciation", "Good pacing"],
            "improvements": ["Work on 'r' sounds", "Slightly louder volume"]
        },
        "audio_quality": {
            "volume_db": -18.5,
            "snr_db": 35.2,
            "clipping": False
        }
    },
    "tone_detect_response": {
        "syllables": [
            {
                "syllable": "nǐ",
                "expected_tone": 3,
                "detected_tone": 3,
                "accuracy": 95.5,
                "pitch_contour": [220, 200, 190, 195, 210],
                "feedback": "Excellent tone accuracy"
            },
            {
                "syllable": "hǎo",
                "expected_tone": 3,
                "detected_tone": 2,
                "accuracy": 72.3,
                "pitch_contour": [200, 210, 220, 225, 230],
                "feedback": "Detected rising tone instead of falling-rising"
            }
        ],
        "overall_accuracy": 83.9,
        "total_syllables": 2,
        "correct_tones": 1
    }
}

# Request/Response Examples for Writing
writing_examples = {
    "correct_request": {
        "text": "I am goes to the store yesterday.",
        "language": "en",
        "context": "casual_conversation"
    },
    "correct_response": {
        "original_text": "I am goes to the store yesterday.",
        "corrected_text": "I went to the store yesterday.",
        "corrections": [
            {
                "original": "am goes",
                "corrected": "went",
                "position": 2,
                "error_type": "grammar",
                "explanation": "Use simple past tense with 'yesterday'",
                "severity": "high"
            }
        ],
        "grammar_score": 45.0,
        "vocabulary_score": 85.0,
        "style_score": 75.0,
        "overall_score": 68.3,
        "feedback": "Pay attention to verb tenses with time expressions"
    }
}

# Request/Response Examples for Gamification
gamification_examples = {
    "user_points": {
        "user_id": "123e4567-e89b-12d3-a456-426614174000",
        "total_points": 1250,
        "level": 12,
        "points_to_next_level": 50,
        "current_streak": 7,
        "longest_streak": 15,
        "achievements_unlocked": 23,
        "rank": "Gold"
    },
    "leaderboard_response": {
        "period": "weekly",
        "users": [
            {
                "rank": 1,
                "user_id": "user1",
                "username": "LanguageMaster",
                "points": 2500,
                "avatar_url": "https://example.com/avatar1.jpg"
            },
            {
                "rank": 2,
                "user_id": "user2",
                "username": "PolyglotPro",
                "points": 2300,
                "avatar_url": "https://example.com/avatar2.jpg"
            }
        ]
    }
}

# Request/Response Examples for Content Generation
content_generation_examples = {
    "generate_lesson_request": {
        "language": "es",
        "level": "intermediate",
        "topic": "restaurant_conversations",
        "duration_minutes": 30
    },
    "generate_lesson_response": {
        "lesson_id": "lesson_123",
        "title": "Ordering at a Spanish Restaurant",
        "description": "Learn essential phrases for dining out",
        "level": "intermediate",
        "estimated_duration": 30,
        "sections": [
            {
                "title": "Vocabulary",
                "type": "vocabulary",
                "content": {
                    "words": [
                        {"word": "la cuenta", "translation": "the bill", "example": "¿Me trae la cuenta, por favor?"},
                        {"word": "el menú", "translation": "the menu", "example": "¿Puedo ver el menú?"}
                    ]
                }
            },
            {
                "title": "Dialogue Practice",
                "type": "dialogue",
                "content": {
                    "dialogue": [
                        {"speaker": "Customer", "text": "¿Qué me recomienda?"},
                        {"speaker": "Waiter", "text": "Le recomiendo la paella, es nuestra especialidad."}
                    ]
                }
            }
        ]
    }
}

# Error code documentation
error_codes = {
    400: {
        "description": "Bad Request - Invalid input data",
        "common_causes": [
            "Missing required fields",
            "Invalid data format",
            "Unsupported file type",
            "Invalid language code"
        ]
    },
    401: {
        "description": "Unauthorized - Authentication required or failed",
        "common_causes": [
            "Missing or invalid access token",
            "Expired token",
            "Invalid credentials"
        ]
    },
    403: {
        "description": "Forbidden - Insufficient permissions",
        "common_causes": [
            "User role does not have required permissions",
            "Resource access denied",
            "Account suspended or inactive"
        ]
    },
    404: {
        "description": "Not Found - Resource does not exist",
        "common_causes": [
            "Invalid resource ID",
            "Resource has been deleted",
            "Incorrect endpoint URL"
        ]
    },
    422: {
        "description": "Unprocessable Entity - Validation error",
        "common_causes": [
            "Invalid email format",
            "Password too weak",
            "Field constraints violated"
        ]
    },
    429: {
        "description": "Too Many Requests - Rate limit exceeded",
        "common_causes": [
            "Too many requests in short period",
            "API quota exceeded"
        ]
    },
    500: {
        "description": "Internal Server Error - Server-side error",
        "common_causes": [
            "Database connection failure",
            "External service timeout",
            "Unexpected exception"
        ]
    },
    503: {
        "description": "Service Unavailable - Service temporarily down",
        "common_causes": [
            "Maintenance mode",
            "Database migration in progress",
            "External service unavailable"
        ]
    }
}

# OpenAPI customization
openapi_custom = {
    "info": {
        "title": "Language Learning API",
        "version": "1.0.0",
        "description": """
## Overview
AI-powered language learning platform with comprehensive speech recognition,
pronunciation analysis, tone detection, writing practice, and gamification features.

## Features
- 🎤 **Speech Recognition**: Analyze pronunciation, fluency, and accuracy
- 🎵 **Tone Detection**: Advanced analysis for tonal languages (Mandarin, Vietnamese, Thai, Cantonese)
- ✍️ **Writing Practice**: Grammar correction and style improvements
- 🎮 **Gamification**: Points, achievements, streaks, and leaderboards
- 📚 **Personalized Learning**: AI-generated lessons tailored to your level
- 📊 **Progress Tracking**: Detailed analytics and improvement insights
- 🎧 **Native Audio Library**: Thousands of native speaker recordings

## Authentication
Most endpoints require authentication via JWT Bearer token.

1. Register a new account: `POST /api/v1/auth/register`
2. Login to get access token: `POST /api/v1/auth/login`
3. Include token in requests: `Authorization: Bearer <access_token>`

## Rate Limits
- Free tier: 100 requests/hour
- Premium tier: 1000 requests/hour
- Enterprise: Custom limits

## Support
- Documentation: https://docs.languagelearningapp.com
- API Status: https://status.languagelearningapp.com
- Contact: api-support@languagelearningapp.com
        """,
        "contact": {
            "name": "API Support",
            "email": "api-support@languagelearningapp.com",
            "url": "https://languagelearningapp.com/support"
        },
        "license": {
            "name": "Proprietary",
            "url": "https://languagelearningapp.com/license"
        }
    },
    "servers": [
        {
            "url": "http://localhost:8000",
            "description": "Local development server"
        },
        {
            "url": "https://api-staging.languagelearningapp.com",
            "description": "Staging environment"
        },
        {
            "url": "https://api.languagelearningapp.com",
            "description": "Production environment"
        }
    ]
}
