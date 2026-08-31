# API Endpoints Testing Guide

## 🚀 Base URL
**Local Development:** `http://localhost:8000`

**API Documentation:** `http://localhost:8000/docs` (Interactive Swagger UI)

**API v1 Prefix:** `/api/v1`

---

## 📋 Available Endpoints

### 🔐 Authentication (`/api/v1/auth`)

#### Register User
```bash
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePass123!",
  "native_language": "en",
  "target_languages": ["zh-CN", "es-ES"]
}

Response: 200 OK
{
  "id": "uuid",
  "email": "user@example.com",
  "native_language": "en",
  "target_languages": ["zh-CN", "es-ES"]
}
```

#### Login
```bash
POST /api/v1/auth/login
Content-Type: application/x-www-form-urlencoded

username=user@example.com&password=SecurePass123!

Response: 200 OK
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

---

### 🎵 Tone Detection (`/api/v1/tone`)

#### Detect Tones
```bash
POST /api/v1/tone/detect
Authorization: Bearer {access_token}
Content-Type: multipart/form-data

audio_file: [audio file]
language: zh-CN
reference_text: 你好
expected_tones: 214,214

Response: 200 OK
{
  "success": true,
  "tone_system_type": "lexical",
  "scope": "syllable",
  "recognized_text": "你好",
  "reference_text": "你好",
  "tone_analysis": {
    "syllable_1": {
      "expected_tone": "214",
      "detected_tone": "35",
      "accuracy": 0.75,
      "feedback": "Tone sandhi applied correctly"
    }
  },
  "overall_accuracy": 85
}
```

#### Get Tone System Info
```bash
GET /api/v1/tone/system-info/zh-CN
Authorization: Bearer {access_token}

Response: 200 OK
{
  "language": "Chinese (Mandarin)",
  "type": "lexical",
  "description": "Third tone sandhi: becomes rising before another third tone...",
  "complexity": {
    "number_of_tones": 5,
    "scope": "syllable",
    "has_contours": true,
    "tone_sandhi": "complex"
  },
  "patterns": ["high-level (55)", "rising (35)", ...]
}
```

#### Get Supported Tonal Languages
```bash
GET /api/v1/tone/supported-languages
Authorization: Bearer {access_token}

Response: 200 OK
{
  "lexical_tonal_languages": [
    {
      "code": "zh-CN",
      "name": "Chinese (Mandarin)",
      "support_level": "full",
      "number_of_tones": 5,
      "has_sandhi": true
    },
    ...
  ],
  "pitch_accent_languages": [...]
}
```

#### Compare with Native Speaker
```bash
POST /api/v1/tone/compare-native
Authorization: Bearer {access_token}
Content-Type: multipart/form-data

learner_audio: [learner audio file]
native_audio: [native audio file]
language: th-TH
reference_text: สวัสดี

Response: 200 OK
{
  "learner_analysis": {...},
  "native_analysis": {...},
  "comparison": "Detailed comparison text..."
}
```

---

### ✍️ Writing Analysis (`/api/v1/writing`)

#### Analyze Writing
```bash
POST /api/v1/writing/analyze
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "text": "我很喜欢学习中文。",
  "language": "zh-CN",
  "focus": "grammar"
}

Response: 200 OK
{
  "submission_id": "uuid",
  "analysis": {
    "grammar_errors": [],
    "vocabulary_suggestions": [...],
    "style_improvements": [...],
    "overall_score": 95
  }
}
```

#### Get Writing Suggestions
```bash
POST /api/v1/writing/suggestions
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "text": "Your text here",
  "language": "es-ES",
  "focus": "vocabulary"
}
```

#### Compare Translation
```bash
POST /api/v1/writing/compare-translation
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "learner_translation": "I am happy",
  "reference_translation": "I'm happy",
  "source_language": "es-ES",
  "target_language": "en-US"
}
```

#### Get Writing History
```bash
GET /api/v1/writing/history?limit=10&language=zh-CN
Authorization: Bearer {access_token}
```

#### Get Writing Stats
```bash
GET /api/v1/writing/stats?language=zh-CN
Authorization: Bearer {access_token}
```

---

### 📚 Learning Plans (`/api/v1/learning-plans`)

#### Generate Learning Plan
```bash
POST /api/v1/learning-plans/generate
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "language": "zh-CN",
  "target_level": "B1",
  "time_commitment": 10,
  "focus_areas": ["speaking", "listening"],
  "current_level": "A2"
}

Response: 200 OK
{
  "plan_id": "uuid",
  "language": "zh-CN",
  "target_level": "B1",
  "estimated_duration_weeks": 24,
  "modules": [...]
}
```

#### Get Learning Plans
```bash
GET /api/v1/learning-plans/?language=zh-CN&active_only=true
Authorization: Bearer {access_token}
```

#### Get Specific Plan
```bash
GET /api/v1/learning-plans/{plan_id}
Authorization: Bearer {access_token}
```

#### Update Progress
```bash
POST /api/v1/learning-plans/{plan_id}/progress
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "lesson_id": "lesson-uuid",
  "completed": true,
  "score": 0.85,
  "time_spent": 45
}
```

#### Get Next Lesson
```bash
GET /api/v1/learning-plans/{plan_id}/next-lesson
Authorization: Bearer {access_token}
```

#### Adjust Difficulty
```bash
POST /api/v1/learning-plans/{plan_id}/adjust-difficulty?direction=easier
Authorization: Bearer {access_token}
```

#### Get Progress Overview
```bash
GET /api/v1/learning-plans/progress/overview?language=zh-CN
Authorization: Bearer {access_token}
```

---

### 🎮 Gamification (`/api/v1/gamification`)

#### Award XP
```bash
POST /api/v1/gamification/xp/award
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "activity": "lesson_completed",
  "metadata": {"lesson_id": "xyz"}
}

Response: 200 OK
{
  "xp_awarded": 50,
  "new_total_xp": 1050,
  "level": 11,
  "level_up": false
}
```

#### Get User Stats
```bash
GET /api/v1/gamification/stats
Authorization: Bearer {access_token}

Response: 200 OK
{
  "level": 11,
  "total_xp": 1050,
  "xp_for_next_level": 1200,
  "current_streak": 7,
  "achievements_unlocked": 5,
  "leaderboard_rank": 42
}
```

#### Get Achievements
```bash
GET /api/v1/gamification/achievements?unlocked_only=false
Authorization: Bearer {access_token}
```

#### Get Streak
```bash
GET /api/v1/gamification/streak
Authorization: Bearer {access_token}

Response: 200 OK
{
  "current_streak": 7,
  "longest_streak": 14,
  "status": "active",
  "next_milestone": 14
}
```

#### Get Leaderboard
```bash
GET /api/v1/gamification/leaderboard?scope=global&timeframe=weekly&limit=50
Authorization: Bearer {access_token}

Response: 200 OK
{
  "leaderboard": [
    {
      "rank": 1,
      "user_id": "uuid",
      "username": "User123",
      "xp": 5000,
      "level": 50
    },
    ...
  ]
}
```

#### Get Level Info
```bash
GET /api/v1/gamification/level-info
Authorization: Bearer {access_token}
```

#### Record Daily Login
```bash
POST /api/v1/gamification/daily-login
Authorization: Bearer {access_token}

Response: 200 OK
{
  "xp_awarded": 10,
  "new_total_xp": 1060,
  "level": 11,
  "streak_days": 8,
  "level_up": false
}
```

---

### 📖 Content Generation (`/api/v1/content`)

#### Generate Lesson
```bash
POST /api/v1/content/generate-lesson
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "language": "zh-CN",
  "level": "A2",
  "topic": "family",
  "focus": "grammar"
}

Response: 200 OK
{
  "lesson_id": "uuid",
  "title": "Family Members in Chinese",
  "content": {...},
  "exercises": [...]
}
```

#### Get Lesson
```bash
GET /api/v1/content/lesson/{lesson_id}
Authorization: Bearer {access_token}
```

#### Search Lessons
```bash
GET /api/v1/content/lessons/search?language=zh-CN&level=A2&topic=family&limit=20
Authorization: Bearer {access_token}
```

#### Generate Vocabulary
```bash
POST /api/v1/content/vocabulary/generate
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "language": "zh-CN",
  "topic": "food",
  "level": "A1",
  "count": 20
}
```

#### Generate Exercises
```bash
POST /api/v1/content/exercises/generate
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "language": "zh-CN",
  "lesson_id": "lesson-uuid",
  "exercise_type": "multiple_choice"
}
```

#### Get Daily Challenge
```bash
GET /api/v1/content/daily-challenge?language=zh-CN
Authorization: Bearer {access_token}
```

#### Get Available Languages
```bash
GET /api/v1/content/languages
Authorization: Bearer {access_token}

Response: 200 OK
{
  "languages": [
    {
      "code": "zh-CN",
      "name": "Chinese (Mandarin)",
      "speech_recognition": "full",
      "tone_detection": "full",
      "tts_voices": ["zh-CN-XiaoxiaoNeural", ...]
    },
    ...
  ],
  "total": 35
}
```

#### Get Topics
```bash
GET /api/v1/content/topics?language=zh-CN
Authorization: Bearer {access_token}
```

---

## 🧪 Testing with cURL

### 1. Register and Login
```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test123!","native_language":"en","target_languages":["zh-CN"]}'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=Test123!"

# Save the access_token from response
```

### 2. Test Tone Detection
```bash
# Get supported languages
curl -X GET http://localhost:8000/api/v1/tone/supported-languages \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# Get tone system info
curl -X GET http://localhost:8000/api/v1/tone/system-info/zh-CN \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# Detect tones (with audio file)
curl -X POST http://localhost:8000/api/v1/tone/detect \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -F "audio_file=@path/to/audio.wav" \
  -F "language=zh-CN" \
  -F "reference_text=你好"
```

### 3. Test Writing Analysis
```bash
curl -X POST http://localhost:8000/api/v1/writing/analyze \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"text":"我很喜欢学习中文。","language":"zh-CN"}'
```

### 4. Test Gamification
```bash
# Get stats
curl -X GET http://localhost:8000/api/v1/gamification/stats \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# Daily login
curl -X POST http://localhost:8000/api/v1/gamification/daily-login \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# Get leaderboard
curl -X GET http://localhost:8000/api/v1/gamification/leaderboard?scope=global \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 5. Test Content Generation
```bash
# Get languages
curl -X GET http://localhost:8000/api/v1/content/languages \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# Generate lesson
curl -X POST http://localhost:8000/api/v1/content/generate-lesson \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"language":"zh-CN","level":"A2","topic":"family"}'
```

---

## 🐍 Testing with Python

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# 1. Register and Login
response = requests.post(f"{BASE_URL}/auth/register", json={
    "email": "test@example.com",
    "password": "Test123!",
    "native_language": "en",
    "target_languages": ["zh-CN"]
})
print(response.json())

response = requests.post(f"{BASE_URL}/auth/login", data={
    "username": "test@example.com",
    "password": "Test123!"
})
token = response.json()["access_token"]

# 2. Headers with auth
headers = {"Authorization": f"Bearer {token}"}

# 3. Get supported tonal languages
response = requests.get(f"{BASE_URL}/tone/supported-languages", headers=headers)
print(response.json())

# 4. Get tone system info
response = requests.get(f"{BASE_URL}/tone/system-info/zh-CN", headers=headers)
print(response.json())

# 5. Get gamification stats
response = requests.get(f"{BASE_URL}/gamification/stats", headers=headers)
print(response.json())

# 6. Generate vocabulary
response = requests.post(f"{BASE_URL}/content/vocabulary/generate", 
    headers=headers,
    json={
        "language": "zh-CN",
        "topic": "food",
        "level": "A1",
        "count": 10
    }
)
print(response.json())
```

---

## 📊 Endpoint Summary

| Category | Endpoints | Status |
|----------|-----------|--------|
| **Authentication** | 3 endpoints | ✅ Working |
| **Tone Detection** | 5 endpoints | ✅ Implemented |
| **Writing** | 5 endpoints | ✅ Implemented |
| **Learning Plans** | 7 endpoints | ✅ Implemented |
| **Gamification** | 7 endpoints | ✅ Implemented |
| **Content** | 8 endpoints | ✅ Implemented |
| **Speech** | 4 endpoints | ✅ Working |
| **Total** | **39 endpoints** | ✅ Ready |

---

## 🔗 Quick Links

- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

---

## 📝 Notes

1. All endpoints except `/auth/register` and `/auth/login` require authentication
2. Use Bearer token in Authorization header
3. Tokens expire after 30 minutes (access) / 7 days (refresh)
4. Audio files should be in WAV, MP3, or OGG format
5. Rate limiting may apply in production
6. File size limits: 10MB for audio files

---

**Last Updated**: January 6, 2026  
**API Version**: v1  
**Total Endpoints**: 39
