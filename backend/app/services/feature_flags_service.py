"""
Feature flags system for A/B testing and gradual rollouts
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, String, Boolean, Integer, DateTime, JSON
from sqlalchemy.orm import Session

from app.core.database import Base


class FeatureFlagModel(Base):
    """Feature flag model for database"""
    __tablename__ = "feature_flags"

    id = Column(String, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    key = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(String(500))
    enabled = Column(Boolean, default=False, nullable=False)
    rollout_percentage = Column(Integer, default=100)  # 0-100
    target_users = Column(JSON)  # List of user IDs
    target_groups = Column(JSON)  # List of user groups/segments
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String, nullable=False)


class FeatureFlagService:
    """
    Service for managing and checking feature flags
    """

    def __init__(self, db: Session):
        self.db = db
        self._cache = {}  # Simple in-memory cache
        self._cache_timestamp = None
        self._cache_ttl_seconds = 60  # Refresh every 60 seconds

    def is_enabled(
        self,
        flag_key: str,
        user_id: Optional[str] = None,
        user_group: Optional[str] = None,
        default: bool = False
    ) -> bool:
        """
        Check if a feature flag is enabled for a user

        Args:
            flag_key: Feature flag key
            user_id: User ID to check
            user_group: User group/segment
            default: Default value if flag not found

        Returns:
            True if feature is enabled, False otherwise
        """
        flag = self._get_flag(flag_key)

        if not flag:
            return default

        if not flag.enabled:
            return False

        # Check target users
        if flag.target_users and user_id:
            return user_id in flag.target_users

        # Check target groups
        if flag.target_groups and user_group:
            return user_group in flag.target_groups

        # Check rollout percentage
        if flag.rollout_percentage < 100:
            if not user_id:
                return False
            # Deterministic hash-based rollout
            user_hash = hash(f"{flag_key}:{user_id}") % 100
            return user_hash < flag.rollout_percentage

        return True

    def get_enabled_flags(self, user_id: Optional[str] = None) -> List[str]:
        """
        Get list of all enabled feature flags for a user

        Returns:
            List of enabled feature flag keys
        """
        self._refresh_cache_if_needed()

        enabled_flags = []
        for flag_key, flag in self._cache.items():
            if self.is_enabled(flag_key, user_id=user_id):
                enabled_flags.append(flag_key)

        return enabled_flags

    def _get_flag(self, flag_key: str) -> Optional[FeatureFlagModel]:
        """Get feature flag from cache or database"""
        self._refresh_cache_if_needed()
        return self._cache.get(flag_key)

    def _refresh_cache_if_needed(self):
        """Refresh cache if TTL expired"""
        now = datetime.utcnow()

        if (self._cache_timestamp is None or
            (now - self._cache_timestamp).total_seconds() > self._cache_ttl_seconds):
            self._refresh_cache()

    def _refresh_cache(self):
        """Refresh feature flags cache from database"""
        flags = self.db.query(FeatureFlagModel).all()
        self._cache = {flag.key: flag for flag in flags}
        self._cache_timestamp = datetime.utcnow()

    def create_flag(
        self,
        name: str,
        key: str,
        created_by: str,
        description: Optional[str] = None,
        enabled: bool = False,
        rollout_percentage: int = 100
    ) -> FeatureFlagModel:
        """Create a new feature flag"""
        flag = FeatureFlagModel(
            id=f"flag_{datetime.utcnow().timestamp()}",
            name=name,
            key=key,
            description=description,
            enabled=enabled,
            rollout_percentage=rollout_percentage,
            created_by=created_by
        )

        self.db.add(flag)
        self.db.commit()
        self.db.refresh(flag)

        # Invalidate cache
        self._cache_timestamp = None

        return flag

    def update_flag(
        self,
        flag_key: str,
        enabled: Optional[bool] = None,
        rollout_percentage: Optional[int] = None,
        target_users: Optional[List[str]] = None,
        target_groups: Optional[List[str]] = None
    ) -> Optional[FeatureFlagModel]:
        """Update feature flag settings"""
        flag = self.db.query(FeatureFlagModel).filter(
            FeatureFlagModel.key == flag_key
        ).first()

        if not flag:
            return None

        if enabled is not None:
            flag.enabled = enabled
        if rollout_percentage is not None:
            flag.rollout_percentage = rollout_percentage
        if target_users is not None:
            flag.target_users = target_users
        if target_groups is not None:
            flag.target_groups = target_groups

        flag.updated_at = datetime.utcnow()

        self.db.commit()
        self.db.refresh(flag)

        # Invalidate cache
        self._cache_timestamp = None

        return flag

    def delete_flag(self, flag_key: str) -> bool:
        """Delete a feature flag"""
        flag = self.db.query(FeatureFlagModel).filter(
            FeatureFlagModel.key == flag_key
        ).first()

        if not flag:
            return False

        self.db.delete(flag)
        self.db.commit()

        # Invalidate cache
        self._cache_timestamp = None

        return True


# Predefined feature flags (can be seeded in database)
class FeatureFlags:
    """Feature flag constants"""

    # Core features
    TONE_DETECTION = "tone_detection"
    SPEECH_ANALYSIS = "speech_analysis"
    WRITING_PRACTICE = "writing_practice"
    GAMIFICATION = "gamification"

    # New features (rollout)
    AI_TUTOR = "ai_tutor"
    VOICE_CHAT = "voice_chat"
    SOCIAL_FEATURES = "social_features"
    OFFLINE_MODE = "offline_mode"

    # Experiments
    NEW_ONBOARDING_FLOW = "new_onboarding_flow"
    PREMIUM_PAYWALL_V2 = "premium_paywall_v2"
    DARK_MODE = "dark_mode"

    # Admin/debug
    DETAILED_LOGGING = "detailed_logging"
    BETA_FEATURES = "beta_features"


def get_feature_flag_service(db: Session) -> FeatureFlagService:
    """Dependency for getting feature flag service"""
    return FeatureFlagService(db)
