"""
Admin panel API endpoints
"""

from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.core.database import get_db
from app.core.admin_auth import get_current_admin_user, AdminPermissions
from app.models.user import User
from app.schemas.admin import (
    UserListItem,
    UserStatistics,
    UserManagementUpdate,
    PlatformStatistics,
    ToneDetectionMetrics,
    SpeechAnalysisMetrics,
    SystemHealth,
    ContentItem,
    ContentUpdate,
    BulkContentAction,
    FeatureFlag,
    FeatureFlagCreate,
    FeatureFlagUpdate,
    ActivityLog,
    ActivityLogFilter,
    AdminDashboard,
    ReportRequest,
    ReportResponse,
)

router = APIRouter(prefix="/admin", tags=["admin"])


# ===== Dashboard =====

@router.get("/dashboard", response_model=AdminDashboard)
async def get_admin_dashboard(
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get admin dashboard overview with key metrics
    """
    # This is a placeholder - implement actual queries
    return AdminDashboard(
        platform_stats=await get_platform_statistics(db),
        system_health=await get_system_health(),
        tone_metrics=await get_tone_metrics(db),
        recent_activity=await get_recent_activity(db, limit=10),
        active_feature_flags=await get_active_feature_flags(db),
        pending_moderation=0,
        error_alerts=[]
    )


# ===== User Management =====

@router.get("/users", response_model=List[UserListItem])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = None,
    role: Optional[str] = None,
    is_active: Optional[bool] = None,
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    List all users with filtering and pagination
    """
    query = db.query(User)

    if search:
        query = query.filter(
            (User.email.ilike(f"%{search}%")) |
            (User.username.ilike(f"%{search}%"))
        )

    if role:
        query = query.filter(User.role == role)

    if is_active is not None:
        query = query.filter(User.is_active == is_active)

    users = query.offset(skip).limit(limit).all()

    # Convert to response model (simplified - add actual session counts)
    return [
        UserListItem(
            id=str(user.id),
            email=user.email,
            username=getattr(user, 'username', None),
            is_active=user.is_active,
            is_verified=getattr(user, 'is_verified', False),
            role=getattr(user, 'role', 'user'),
            created_at=user.created_at,
            last_login=getattr(user, 'last_login', None),
            total_sessions=0,  # TODO: Query from sessions table
            subscription_tier=getattr(user, 'subscription_tier', None)
        )
        for user in users
    ]


@router.get("/users/{user_id}", response_model=UserStatistics)
async def get_user_statistics(
    user_id: str,
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed statistics for a specific user
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Placeholder - implement actual statistics queries
    return UserStatistics(
        user_id=user_id,
        total_sessions=0,
        total_practice_time_minutes=0,
        languages_studying=[],
        current_streak_days=0,
        longest_streak_days=0,
        total_points=0,
        achievements_count=0,
        pronunciation_avg_score=0.0,
        tone_accuracy_avg_score=0.0,
        writing_exercises_completed=0,
        lessons_completed=0
    )


@router.patch("/users/{user_id}", response_model=UserListItem)
async def update_user(
    user_id: str,
    update: UserManagementUpdate,
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Update user details (role, status, subscription, etc.)
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Update fields
    if update.is_active is not None:
        user.is_active = update.is_active
    if update.is_verified is not None:
        setattr(user, 'is_verified', update.is_verified)
    if update.role is not None:
        setattr(user, 'role', update.role)
    if update.subscription_tier is not None:
        setattr(user, 'subscription_tier', update.subscription_tier)

    db.commit()
    db.refresh(user)

    return UserListItem(
        id=str(user.id),
        email=user.email,
        username=getattr(user, 'username', None),
        is_active=user.is_active,
        is_verified=getattr(user, 'is_verified', False),
        role=getattr(user, 'role', 'user'),
        created_at=user.created_at,
        last_login=getattr(user, 'last_login', None),
        total_sessions=0,
        subscription_tier=getattr(user, 'subscription_tier', None)
    )


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: str,
    permanent: bool = Query(False, description="Permanently delete (true) or soft delete (false)"),
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Delete or deactivate a user account
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if permanent:
        # Permanent deletion - should also delete related data
        db.delete(user)
        db.commit()
        return {"message": "User permanently deleted"}
    else:
        # Soft delete - just deactivate
        user.is_active = False
        db.commit()
        return {"message": "User deactivated"}


# ===== Platform Statistics =====

async def get_platform_statistics(db: Session) -> PlatformStatistics:
    """
    Get overall platform statistics
    """
    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = now - timedelta(days=7)
    month_start = now - timedelta(days=30)

    total_users = db.query(func.count(User.id)).scalar()

    # These would need actual session tracking tables
    active_today = 0
    active_week = 0
    active_month = 0
    new_today = db.query(func.count(User.id)).filter(User.created_at >= today_start).scalar()
    new_week = db.query(func.count(User.id)).filter(User.created_at >= week_start).scalar()
    new_month = db.query(func.count(User.id)).filter(User.created_at >= month_start).scalar()

    return PlatformStatistics(
        total_users=total_users or 0,
        active_users_today=active_today,
        active_users_week=active_week,
        active_users_month=active_month,
        new_users_today=new_today or 0,
        new_users_week=new_week or 0,
        new_users_month=new_month or 0,
        total_sessions=0,
        avg_session_duration_minutes=0.0,
        total_practice_time_hours=0.0,
        most_popular_languages=[],
        subscription_breakdown={}
    )


@router.get("/statistics/platform", response_model=PlatformStatistics)
async def get_platform_stats(
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get platform-wide statistics
    """
    return await get_platform_statistics(db)


# ===== Tone Detection Monitoring =====

async def get_tone_metrics(db: Session) -> ToneDetectionMetrics:
    """
    Get tone detection accuracy metrics
    """
    # Placeholder - implement actual queries from tone_analysis table
    return ToneDetectionMetrics(
        total_tone_analyses=0,
        avg_accuracy_overall=0.0,
        accuracy_by_language={},
        accuracy_by_tone={},
        common_errors=[],
        improvement_trends=[],
        recent_analyses=0
    )


@router.get("/analytics/tone-detection", response_model=ToneDetectionMetrics)
async def get_tone_detection_metrics(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    language: Optional[str] = None,
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get tone detection accuracy and error analysis
    """
    # TODO: Implement actual queries
    return await get_tone_metrics(db)


@router.get("/analytics/speech-analysis", response_model=SpeechAnalysisMetrics)
async def get_speech_analysis_metrics(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get speech analysis metrics and pronunciation trends
    """
    # Placeholder
    return SpeechAnalysisMetrics(
        total_analyses=0,
        avg_pronunciation_score=0.0,
        avg_accuracy_score=0.0,
        avg_fluency_score=0.0,
        most_practiced_words=[],
        common_pronunciation_errors=[],
        user_improvement_rate=0.0
    )


# ===== System Health =====

async def get_system_health() -> SystemHealth:
    """
    Get system health metrics
    """
    # Placeholder - implement actual system metrics
    return SystemHealth(
        status="healthy",
        uptime_seconds=0,
        cpu_usage_percent=0.0,
        memory_usage_percent=0.0,
        disk_usage_percent=0.0,
        api_response_time_ms=0.0,
        database_connections=0,
        error_rate_1h=0.0,
        active_websockets=0,
        last_backup=None
    )


@router.get("/system/health", response_model=SystemHealth)
async def get_system_health_status(
    admin: User = Depends(get_current_admin_user)
):
    """
    Get system health and performance metrics
    """
    return await get_system_health()


# ===== Content Management =====

@router.get("/content", response_model=List[ContentItem])
async def list_content(
    content_type: Optional[str] = None,
    language: Optional[str] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    List content items (lessons, challenges, audio, etc.)
    """
    # Placeholder - implement actual content queries
    return []


@router.patch("/content/{content_id}", response_model=ContentItem)
async def update_content(
    content_id: str,
    update: ContentUpdate,
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Update content item
    """
    # Placeholder
    raise HTTPException(status_code=404, detail="Content not found")


@router.post("/content/bulk-action")
async def bulk_content_action(
    action: BulkContentAction,
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Perform bulk action on multiple content items
    """
    # Placeholder
    return {"message": f"Action '{action.action}' applied to {len(action.content_ids)} items"}


# ===== Feature Flags =====

async def get_active_feature_flags(db: Session) -> List[FeatureFlag]:
    """
    Get active feature flags
    """
    # Placeholder - query from feature_flags table
    return []


@router.get("/feature-flags", response_model=List[FeatureFlag])
async def list_feature_flags(
    enabled: Optional[bool] = None,
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    List all feature flags
    """
    # Placeholder - implement feature flags table queries
    return []


@router.post("/feature-flags", response_model=FeatureFlag, status_code=status.HTTP_201_CREATED)
async def create_feature_flag(
    flag: FeatureFlagCreate,
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Create a new feature flag
    """
    # Placeholder - implement feature flag creation
    raise HTTPException(status_code=501, detail="Not implemented")


@router.patch("/feature-flags/{flag_id}", response_model=FeatureFlag)
async def update_feature_flag(
    flag_id: str,
    update: FeatureFlagUpdate,
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Update feature flag settings
    """
    # Placeholder
    raise HTTPException(status_code=404, detail="Feature flag not found")


@router.delete("/feature-flags/{flag_id}")
async def delete_feature_flag(
    flag_id: str,
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Delete a feature flag
    """
    # Placeholder
    return {"message": "Feature flag deleted"}


# ===== Activity Logs =====

async def get_recent_activity(db: Session, limit: int = 10) -> List[ActivityLog]:
    """
    Get recent admin activity
    """
    # Placeholder - query from activity_logs table
    return []


@router.get("/activity-logs", response_model=List[ActivityLog])
async def get_activity_logs(
    filters: ActivityLogFilter = Depends(),
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get activity logs with filtering
    """
    # Placeholder
    return []


# ===== Reports =====

@router.post("/reports/generate", response_model=ReportResponse)
async def generate_report(
    request: ReportRequest,
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Generate custom report
    """
    # Placeholder - implement report generation
    return ReportResponse(
        report_id="report_123",
        report_type=request.report_type,
        generated_at=datetime.utcnow(),
        data={},
        download_url=None
    )


@router.get("/reports/{report_id}")
async def get_report(
    report_id: str,
    admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Download generated report
    """
    # Placeholder
    raise HTTPException(status_code=404, detail="Report not found")
