# API Architecture

## Overview

The backend API is built with FastAPI and follows a modular, service-oriented architecture.

## Architecture Layers

### 1. API Layer (`app/api/v1/endpoints/`)
- Handles HTTP requests and responses
- Input validation with Pydantic schemas
- Authentication and authorization
- Routes organized by feature domain

### 2. Service Layer (`app/services/`)
- Business logic implementation
- Integration with external APIs (Claude, Azure, etc.)
- Complex data processing
- Reusable across multiple endpoints

### 3. Data Layer (`app/models/`, `app/core/database.py`)
- Database models (SQLAlchemy for PostgreSQL)
- Database connections and session management
- Query optimization
- Data persistence

## Key Services

### Claude Service (`claude_service.py`)
**Purpose**: AI-powered content generation and analysis

**Methods**:
- `generate_learning_plan()`: Creates personalized learning paths
- `analyze_writing()`: Provides corrections and suggestions
- `generate_conversation_practice()`: Creates realistic dialogues

**Usage**:
```python
claude_service = ClaudeService()
plan = await claude_service.generate_learning_plan(
    user_level="intermediate",
    target_language="Spanish",
    native_language="English",
    learning_goals=["conversation", "travel"],
    available_time=30
)
```

### Azure Speech Service (`azure_speech_service.py`)
**Purpose**: Speech recognition and pronunciation assessment

**Methods**:
- `recognize_speech()`: Converts speech to text
- `assess_pronunciation()`: Provides detailed pronunciation feedback
- `analyze_tone()`: Detects tones in tonal languages

**Features**:
- Phoneme-level accuracy scoring
- Word-by-word pronunciation analysis
- Pitch analysis for tone detection
- Support for 100+ languages

**Usage**:
```python
speech_service = AzureSpeechService()
result = await speech_service.assess_pronunciation(
    audio_data=audio_bytes,
    reference_text="Hello, how are you?",
    language="en-US"
)
```

### Tone Detection

For tonal languages (Mandarin, Vietnamese, Thai, Cantonese), the system:
1. Extracts pitch contours using librosa
2. Analyzes pitch patterns (rising, falling, flat, dipping)
3. Maps patterns to language-specific tones
4. Compares with expected tones
5. Provides accuracy score and feedback

## Database Design

### PostgreSQL (Relational Data)
- User accounts and authentication
- Learning plans and progress
- Speech analysis results
- Writing submissions
- Achievements and gamification data

**Key Tables**:
- `users`: User accounts and profiles
- `learning_plans`: AI-generated learning plans
- `user_progress`: Lesson completion tracking
- `speech_analyses`: Speech practice results
- `writing_submissions`: Writing practice and feedback
- `challenges`: Multiplayer challenges
- `user_achievements`: Unlocked achievements

### MongoDB (Flexible Content)
- Language content (phrases, vocabulary)
- Lesson materials
- Cultural notes
- Community content
- Unstructured data

### Redis (Caching & Real-time)
- Session management
- Leaderboard rankings
- Rate limiting
- Cached API responses
- Real-time challenge updates

## API Endpoints

### Authentication (`/api/v1/auth/`)
- `POST /register`: User registration
- `POST /login`: User login
- `POST /refresh`: Token refresh
- `POST /logout`: User logout

### Speech Recognition (`/api/v1/speech/`)
- `POST /analyze`: General speech analysis
- `POST /tone-detect`: Tone detection for tonal languages
- `POST /pronunciation`: Detailed pronunciation feedback
- `POST /calibrate`: Voice profile calibration

### Learning Plans (`/api/v1/learning-plans/`)
- `POST /generate`: Generate AI learning plan
- `GET /`: Get user's learning plans
- `GET /progress`: Track learning progress

### Writing Practice (`/api/v1/writing/`)
- `POST /submit`: Submit writing for feedback
- `GET /feedback/{id}`: Get AI-generated feedback

### Gamification (`/api/v1/gamification/`)
- `GET /leaderboard`: View rankings
- `GET /achievements`: User achievements
- `GET /stats`: User statistics

### Challenges (`/api/v1/challenges/`)
- `POST /create`: Create challenge
- `GET /`: List challenges
- `POST /{id}/join`: Join challenge
- `GET /{id}`: Challenge details

## Error Handling

All endpoints follow consistent error response format:

```json
{
  "detail": "Error message",
  "error_code": "SPECIFIC_ERROR_CODE",
  "status_code": 400
}
```

Common status codes:
- `200`: Success
- `400`: Bad request (validation error)
- `401`: Unauthorized (auth required)
- `403`: Forbidden (insufficient permissions)
- `404`: Not found
- `429`: Rate limit exceeded
- `500`: Internal server error

## Authentication Flow

1. User registers/logs in via Firebase Auth (mobile)
2. Mobile app receives Firebase ID token
3. Backend verifies Firebase token
4. Backend issues JWT access & refresh tokens
5. Mobile app uses JWT for API requests
6. Token refresh when access token expires

## Rate Limiting

Implemented using Redis:
- 100 requests per minute per user (general)
- 20 speech analysis requests per hour
- 10 learning plan generations per day

## Data Flow Example: Speech Analysis

1. **Mobile**: Record audio → Upload to `/api/v1/speech/analyze`
2. **Backend**: Receive audio file
3. **Validation**: Check file type, size, user quota
4. **Azure**: Send to Azure Speech Services
5. **Processing**: Analyze results, calculate scores
6. **Storage**: Save to PostgreSQL, upload audio to Azure Blob
7. **Claude**: Generate detailed feedback
8. **Response**: Return analysis to mobile app
9. **Analytics**: Log event to Amplitude

## Performance Optimization

### Caching Strategy
- Redis cache for frequently accessed data
- Cache learning plans (24 hours)
- Cache leaderboards (5 minutes)
- Cache language content (1 week)

### Database Optimization
- Indexed columns for common queries
- Async database operations
- Connection pooling
- Query optimization with SQLAlchemy

### API Optimization
- Async/await throughout
- Background tasks for non-blocking operations
- Response compression
- CDN for static content

## Security Measures

1. **Authentication**: JWT tokens with expiration
2. **Authorization**: Role-based access control
3. **Input Validation**: Pydantic schemas
4. **SQL Injection**: SQLAlchemy ORM
5. **Rate Limiting**: Redis-based throttling
6. **CORS**: Configured allowed origins
7. **HTTPS**: Required in production
8. **API Keys**: Environment variables only

## Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=app

# Specific test file
pytest tests/test_speech_service.py
```

## Monitoring

- **Logging**: Structured JSON logs
- **Metrics**: API response times, error rates
- **Alerts**: Critical errors, rate limit exceeded
- **Analytics**: Amplitude for user events

## Scaling Considerations

### Horizontal Scaling
- Stateless API design
- Load balancer (Azure Load Balancer)
- Multiple backend instances
- Shared Redis/PostgreSQL/MongoDB

### Vertical Scaling
- Increase instance size for CPU-intensive tasks
- Separate workers for speech processing
- Database read replicas

### Microservices (Future)
- Speech service as separate microservice
- AI service as separate microservice
- Content management service
- API gateway pattern

## Deployment

### Docker Deployment
```bash
docker build -t language-learning-api .
docker run -p 8000:8000 --env-file .env language-learning-api
```

### Azure App Service
1. Push Docker image to Azure Container Registry
2. Create App Service with container
3. Configure environment variables
4. Enable continuous deployment

## Environment Variables

Critical variables required:
- `ANTHROPIC_API_KEY`
- `AZURE_SPEECH_KEY`
- `AZURE_SPEECH_REGION`
- `DATABASE_URL`
- `MONGODB_URL`
- `REDIS_HOST`
- `SECRET_KEY`

## Future Enhancements

1. **WebSocket Support**: Real-time multiplayer features
2. **GraphQL API**: More flexible querying
3. **gRPC**: High-performance inter-service communication
4. **Event-Driven**: Message queue for async processing
5. **ML Models**: Custom speech recognition models
6. **CDN Integration**: Edge caching for global performance
