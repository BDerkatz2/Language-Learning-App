"""
Admin panel schemas
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


# User Management Schemas

class UserListItem(BaseModel):
    id: str
    email: str
    username: Optional[str] = None
    is_active: bool
    is_verified: bool
    role: str = "user"
    created_at: datetime
    last_login: Optional[datetime] = None
    total_sessions: int = 0
    subscription_tier: Optional[str] = None

    class Config:
        from_attributes = True


class UserStatistics(BaseModel):
    user_id: str
    total_sessions: int
    total_practice_time_minutes: int
    languages_studying: List[str]
    current_streak_days: int
    longest_streak_days: int
    total_points: int
    achievements_count: int
    pronunciation_avg_score: float
    tone_accuracy_avg_score: float
    writing_exercises_completed: int
    lessons_completed: int


class UserManagementUpdate(BaseModel):
    is_active: Optional[bool] = None
    is_verified: Optional[bool] = None
    role: Optional[str] = None
    subscription_tier: Optional[str] = None
    notes: Optional[str] = None


# Analytics Schemas

class PlatformStatistics(BaseModel):
    total_users: int
    active_users_today: int
    active_users_week: int
    active_users_month: int
    new_users_today: int
    new_users_week: int
    new_users_month: int
    total_sessions: int
    avg_session_duration_minutes: float
    total_practice_time_hours: float
    most_popular_languages: List[Dict[str, Any]]
    subscription_breakdown: Dict[str, int]


class ToneDetectionMetrics(BaseModel):
    total_tone_analyses: int
    avg_accuracy_overall: float
    accuracy_by_language: Dict[str, float]
    accuracy_by_tone: Dict[str, float]
    common_errors: List[Dict[str, Any]]
    improvement_trends: List[Dict[str, Any]]
    recent_analyses: int  # Last 24 hours


class SpeechAnalysisMetrics(BaseModel):
    total_analyses: int
    avg_pronunciation_score: float
    avg_accuracy_score: float
    avg_fluency_score: float
    most_practiced_words: List[Dict[str, Any]]
    common_pronunciation_errors: List[Dict[str, Any]]
    user_improvement_rate: float


class SystemHealth(BaseModel):
    status: str  # "healthy", "degraded", "down"
    uptime_seconds: int
    cpu_usage_percent: float
    memory_usage_percent: float
    disk_usage_percent: float
    api_response_time_ms: float
    database_connections: int
    error_rate_1h: float
    active_websockets: int
    last_backup: Optional[datetime] = None


# Content Management Schemas

class ContentItem(BaseModel):
    id: str
    type: str  # "lesson", "challenge", "audio", "phrase"
    title: str
    language: str
    difficulty: str
    status: str  # "draft", "published", "archived"
    created_by: str
    created_at: datetime
    updated_at: datetime
    views_count: int = 0
    completion_rate: float = 0.0


class ContentUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[Dict[str, Any]] = None
    difficulty: Optional[str] = None
    status: Optional[str] = None
    tags: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None


class BulkContentAction(BaseModel):
    action: str  # "publish", "archive", "delete"
    content_ids: List[str]
    reason: Optional[str] = None


# Feature Flags Schemas

class FeatureFlag(BaseModel):
    id: str
    name: str
    key: str
    description: Optional[str] = None
    enabled: bool
    rollout_percentage: int = 100  # 0-100
    target_users: Optional[List[str]] = None
    target_groups: Optional[List[str]] = None
    created_at: datetime
    updated_at: datetime
    created_by: str

    class Config:
        from_attributes = True


class FeatureFlagCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    key: str = Field(..., min_length=1, max_length=50, pattern="^[a-z0-9_]+$")
    description: Optional[str] = None
    enabled: bool = False
    rollout_percentage: int = Field(100, ge=0, le=100)
    target_users: Optional[List[str]] = None
    target_groups: Optional[List[str]] = None


class FeatureFlagUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    enabled: Optional[bool] = None
    rollout_percentage: Optional[int] = Field(None, ge=0, le=100)
    target_users: Optional[List[str]] = None
    target_groups: Optional[List[str]] = None


# Activity Log Schemas

class ActivityLog(BaseModel):
    id: str
    timestamp: datetime
    user_id: Optional[str] = None
    action: str
    resource_type: str
    resource_id: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


class ActivityLogFilter(BaseModel):
    user_id: Optional[str] = None
    action: Optional[str] = None
    resource_type: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    limit: int = Field(100, ge=1, le=1000)
    offset: int = Field(0, ge=0)


# Dashboard Schemas

class AdminDashboard(BaseModel):
    platform_stats: PlatformStatistics
    system_health: SystemHealth
    tone_metrics: ToneDetectionMetrics
    recent_activity: List[ActivityLog]
    active_feature_flags: List[FeatureFlag]
    pending_moderation: int
    error_alerts: List[Dict[str, Any]]


# Reports Schemas

class ReportRequest(BaseModel):
    report_type: str  # "user_activity", "tone_accuracy", "revenue", "engagement"
    start_date: datetime
    end_date: datetime
    filters: Optional[Dict[str, Any]] = None
    format: str = "json"  # "json", "csv", "pdf"


class ReportResponse(BaseModel):
    report_id: str
    report_type: str
    generated_at: datetime
    data: Dict[str, Any]
    download_url: Optional[str] = None
